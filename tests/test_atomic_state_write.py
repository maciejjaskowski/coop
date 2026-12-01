"""ADR 0046: state.json writes go through a temp-file-then-os.replace swap
so a lock-free reader never observes a torn write, and a JSONDecodeError
from _load_doc_state is surfaced as a real error instead of being folded
into "doc not found".
"""

import json
import threading

import pytest

from interactive_docs import storage
from interactive_docs.models import DocState, DocTarget


def _state(version: int, big_html: str) -> DocState:
    # A large-ish payload so a non-atomic write_text() has a real window
    # where the file is shorter than either the old or the new content --
    # tiny payloads can slip through even a torn write by coincidence.
    return DocState(
        version=version,
        title="doc",
        sections=[DocTarget(id="s1", title="s1", html=big_html)],
    )


def test_concurrent_writes_never_expose_a_torn_read(data_dir):
    slug = "concurrency-doc"
    (data_dir / slug).mkdir()
    storage._write_doc_state(slug, _state(0, "seed"))

    big_a = "a" * 60_000
    big_b = "b" * 60_000
    stop = threading.Event()
    errors: list[BaseException] = []
    read_count = 0

    def writer(tag: str, text: str, iterations: int) -> None:
        for i in range(iterations):
            try:
                storage._write_doc_state(slug, _state(i, f"{tag}-{text}"))
            except BaseException as exc:  # noqa: BLE001 - captured for the assertion below
                errors.append(exc)

    def reader() -> None:
        nonlocal read_count
        while not stop.is_set():
            try:
                state = storage._load_doc_state(slug)
            except json.JSONDecodeError as exc:
                errors.append(exc)
                continue
            read_count += 1
            # A successfully-loaded state is never half of one write and
            # half of another: the whole section text is one writer's own
            # tag+payload, never a mix of "a" and "b" bytes.
            if state is not None:
                html = state.sections[0].html
                assert html is not None
                assert html == "seed" or html.startswith("writer-a-") or html.startswith("writer-b-")

    threads = [
        threading.Thread(target=writer, args=("writer-a", big_a, 12)),
        threading.Thread(target=writer, args=("writer-b", big_b, 12)),
    ]
    reader_threads = [threading.Thread(target=reader) for _ in range(2)]

    for t in reader_threads:
        t.start()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    stop.set()
    for t in reader_threads:
        t.join()

    assert errors == []
    assert read_count > 0


def test_load_doc_state_none_for_missing_doc(data_dir):
    assert storage._load_doc_state("does-not-exist") is None


def test_load_doc_state_none_for_schema_mismatch(data_dir):
    slug = "bad-schema-doc"
    (data_dir / slug).mkdir()
    (data_dir / slug / "state.json").write_text(
        json.dumps({"version": "not-an-int"}), encoding="utf-8"
    )
    assert storage._load_doc_state(slug) is None


def test_load_doc_state_raises_on_genuinely_corrupt_json(data_dir):
    slug = "corrupt-doc"
    (data_dir / slug).mkdir()
    (data_dir / slug / "state.json").write_text("{not valid json", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        storage._load_doc_state(slug)


def test_api_docs_listing_skips_one_corrupt_doc_but_lists_the_rest(client, doc, data_dir):
    corrupt_slug = "another-corrupt-doc"
    (data_dir / corrupt_slug).mkdir()
    (data_dir / corrupt_slug / "state.json").write_text("{not valid json", encoding="utf-8")

    response = client.get("/api/docs")
    assert response.status_code == 200
    slugs = [d["slug"] for d in response.json()]
    assert doc in slugs
    assert corrupt_slug not in slugs

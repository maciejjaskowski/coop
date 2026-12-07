"""ADR 0050 (history search and per-version query over the ADR 0048 snapshots,
history bounded by history.max_entries, default 200, ids address sections per ADR 0010)."""

import time

from interactive_docs.models import CommentEntry, HistoryEntry, ReplyEntry
from interactive_docs.storage import load_doc_state, write_doc_state

DEFAULT_HISTORY_LIMIT = 200
UNLIMITED = 0
ENTRIES_OVER_LIMIT_ON_DISK = 100
ENTRIES_OVER_LIMIT_UNLIMITED = 5
HISTORY_AFTER_ONE_WRITE = 1
ENV_OVERRIDE_LIMIT = 7


def _edit_html(client, slug, html, agent_id=None):
    section_id = load_doc_state(slug).sections[0].id
    return client.put("/api/section/html", json={"doc": slug, "section_id": section_id, "html": html, "agent_id": agent_id})


def test_each_version_keeps_the_author_that_wrote_it(client, doc, data_dir):
    _edit_html(client, doc, "<p>v9</p>", agent_id="alpha")
    _edit_html(client, doc, "<p>v10</p>", agent_id="beta")
    _edit_html(client, doc, "<p>v12</p>", agent_id="alpha")
    target = load_doc_state(doc).sections[0]
    assert [(entry.html, entry.author) for entry in target.history] == [
        (target.history[0].html, None),
        ("<p>v9</p>", "alpha"),
        ("<p>v10</p>", "beta"),
    ]
    assert target.history[1].ts
    assert (target.html, target.html_author) == ("<p>v12</p>", "alpha")
    assert target.html_ts


def test_rewrite_without_agent_id_has_no_author(client, doc, data_dir):
    _edit_html(client, doc, "<p>second</p>")
    _edit_html(client, doc, "<p>third</p>")
    target = load_doc_state(doc).sections[0]
    assert target.history[1].author is None and target.html_author is None


def test_search_finds_comment_not_yet_landed_in_state(client, doc, data_dir):
    section_id = load_doc_state(doc).sections[0].id
    client.post("/api/comment", json={"doc": doc, "section_id": section_id, "text": "pending zebra note"})
    matches = client.get(f"/api/history?doc={doc}&q=zebra").json()["matches"]
    assert [(m["kind"], m["section_id"]) for m in matches] == [("comment", section_id)]
    comment_id = matches[0]["id"]
    client.post("/api/comment/land", json={"doc": doc, "section_id": section_id, "comment_id": comment_id})
    assert len(client.get(f"/api/history?doc={doc}&q=zebra").json()["matches"]) == 1


def test_search_shows_script_as_text_in_one_line(client, doc, data_dir):
    _edit_html(client, doc, "<p>start</p>")
    _edit_html(client, doc, "<p>a<script>window.__pwn=1</script>end</p>")
    _edit_html(client, doc, "<p>other</p>")
    snippet = client.get(f"/api/history?doc={doc}&q=pwn").json()["matches"][0]["snippet"]
    assert "[script removed: window.__pwn=1]" in snippet
    assert "  " not in snippet


def test_history_only_grows_across_rewrites(client, doc, data_dir):
    sizes = []
    for n in range(3):
        _edit_html(client, doc, f"<p>v{n}</p>")
        sizes.append(len(load_doc_state(doc).sections[0].history))
    assert sizes == [1, 2, 3]


def test_rewrite_version_bump_stays_plus_one(client, doc, data_dir):
    start = load_doc_state(doc).version
    _edit_html(client, doc, "<p>x</p>")
    assert load_doc_state(doc).version == start + 1


def test_history_max_entries_keeps_newest(client, doc, data_dir, monkeypatch):
    from interactive_docs import storage

    monkeypatch.setattr(storage, "HISTORY", storage.HISTORY.model_copy(update={"max_entries": 2}))
    for n in range(4):
        _edit_html(client, doc, f"<p>v{n}</p>")
    assert [entry.html for entry in load_doc_state(doc).sections[0].history][-1] == "<p>v2</p>"
    assert len(load_doc_state(doc).sections[0].history) == 2


def _seed_history(doc, count):
    state = load_doc_state(doc)
    state.sections[0].html = "<p>current</p>"
    state.sections[0].history = [HistoryEntry(html=f"<p>seed {n}</p>", ts="2026-01-01T00:00:00+00:00") for n in range(count)]
    write_doc_state(doc, state)


def _history_html(doc):
    return [entry.html for entry in load_doc_state(doc).sections[0].history]


def test_default_history_limit_comes_from_config_yaml(monkeypatch):
    from interactive_docs import storage

    monkeypatch.delenv("INTERACTIVE_DOCS_HISTORY_MAX_ENTRIES", raising=False)
    config = storage.load_section(storage.CODE_DIR / "config.yaml", "history", storage.HistoryConfig)
    assert config.max_entries == DEFAULT_HISTORY_LIMIT


def test_env_override_beats_the_config_yaml_default(monkeypatch):
    from interactive_docs import storage

    monkeypatch.setenv("INTERACTIVE_DOCS_HISTORY_MAX_ENTRIES", str(ENV_OVERRIDE_LIMIT))
    config = storage.load_section(storage.CODE_DIR / "config.yaml", "history", storage.HistoryConfig)
    assert config.max_entries == ENV_OVERRIDE_LIMIT


def test_history_at_the_default_limit_drops_nothing_before_the_next_write(client, doc, data_dir):
    _seed_history(doc, DEFAULT_HISTORY_LIMIT - 1)
    _edit_html(client, doc, "<p>next</p>")
    history = _history_html(doc)
    assert len(history) == DEFAULT_HISTORY_LIMIT
    assert history[0] == "<p>seed 0</p>"
    assert history[-1] == "<p>current</p>"


def test_history_one_over_the_default_limit_drops_the_oldest_and_keeps_order(client, doc, data_dir):
    _seed_history(doc, DEFAULT_HISTORY_LIMIT)
    _edit_html(client, doc, "<p>next</p>")
    history = _history_html(doc)
    assert len(history) == DEFAULT_HISTORY_LIMIT
    assert history[0] == "<p>seed 1</p>"
    assert history[:-1] == [f"<p>seed {n}</p>" for n in range(1, DEFAULT_HISTORY_LIMIT)]
    assert history[-1] == "<p>current</p>"


def test_overlong_stored_history_is_cut_on_the_next_write_and_not_before(client, doc, data_dir):
    stored = DEFAULT_HISTORY_LIMIT + ENTRIES_OVER_LIMIT_ON_DISK
    _seed_history(doc, stored)
    client.get(f"/api/history?doc={doc}&q=seed")
    assert len(_history_html(doc)) == stored
    _edit_html(client, doc, "<p>next</p>")
    history = _history_html(doc)
    assert len(history) == DEFAULT_HISTORY_LIMIT
    assert history[0] == f"<p>seed {stored - DEFAULT_HISTORY_LIMIT + 1}</p>"
    assert history[-1] == "<p>current</p>"


def test_zero_max_entries_keeps_all_versions(client, doc, data_dir, monkeypatch):
    from interactive_docs import storage

    monkeypatch.setattr(storage, "HISTORY", storage.HISTORY.model_copy(update={"max_entries": UNLIMITED}))
    _seed_history(doc, DEFAULT_HISTORY_LIMIT + ENTRIES_OVER_LIMIT_UNLIMITED)
    _edit_html(client, doc, "<p>next</p>")
    assert len(_history_html(doc)) == DEFAULT_HISTORY_LIMIT + ENTRIES_OVER_LIMIT_UNLIMITED + HISTORY_AFTER_ONE_WRITE


def test_search_finds_word_in_history_comment_and_reply(client, doc, data_dir):
    _edit_html(client, doc, "<p>current text</p>")
    state = load_doc_state(doc)
    state.sections[0].history[0].html = "<p>an obsolete zebra stripe</p>"
    state.sections[0].comments.append(CommentEntry(id="c1", text="my giraffe remark"))
    state.sections[0].replies.append(ReplyEntry(id="r1", text="agent llama answer"))
    write_doc_state(doc, state)

    def kinds(query):
        return {m["kind"] for m in client.get(f"/api/history?doc={doc}&q={query}").json()["matches"]}

    assert kinds("zebra") == {"history"}
    assert kinds("GIRAFFE") == {"comment"}
    assert kinds("llama") == {"reply"}
    assert kinds("current") == {"section"}
    assert kinds("nonexistentword") == set()


def test_history_match_carries_index_and_snippet(client, doc, data_dir):
    _edit_html(client, doc, "<p>one</p>")
    _edit_html(client, doc, "<p>two</p>")
    match = client.get(f"/api/history?doc={doc}&q=one").json()["matches"][0]
    assert match["kind"] == "history" and match["index"] == 1
    assert "one" in match["snippet"] and "<" not in match["snippet"]


def test_per_version_query_by_section_id_and_index(client, doc, data_dir):
    _edit_html(client, doc, "<p>one</p>")
    _edit_html(client, doc, "<p>two</p>")
    section_id = load_doc_state(doc).sections[0].id
    version = client.get(f"/api/history?doc={doc}&section_id={section_id}&index=1").json()
    assert version["html"] == "<p>one</p>"
    listing = client.get(f"/api/history?doc={doc}&section_id={section_id}").json()
    assert [v["index"] for v in listing["versions"]] == [0, 1]
    assert client.get(f"/api/history?doc={doc}&section_id={section_id}&index=9").status_code == 404
    assert client.get(f"/api/history?doc={doc}&section_id=nope").status_code == 404


def test_search_thousand_entries_under_two_hundred_ms(client, doc, data_dir):
    state = load_doc_state(doc)
    state.sections[0].history = [
        HistoryEntry(html=f"<p>entry number {n} filler words here</p>", ts="2026-01-01T00:00:00+00:00")
        for n in range(1000)
    ]
    write_doc_state(doc, state)
    started = time.perf_counter()
    response = client.get(f"/api/history?doc={doc}&q=entry number 999")
    elapsed = time.perf_counter() - started
    assert response.json()["matches"][0]["index"] == 999
    assert elapsed < 0.2


def test_history_env_override_changes_config(tmp_path, monkeypatch):
    from interactive_docs import storage

    config_file = tmp_path / "config.yaml"
    config_file.write_text("history:\n  max_entries: 0\n  search_max_matches: 200\n  search_snippet_radius: 60\n")
    monkeypatch.setenv("INTERACTIVE_DOCS_HISTORY_MAX_ENTRIES", "7")
    config = storage.load_section(config_file, "history", storage.HistoryConfig)
    assert config.max_entries == 7
    assert config.search_max_matches == 200


def test_version_list_exposes_max_entries(client, doc, data_dir):
    section_id = load_doc_state(doc).sections[0].id
    body = client.get("/api/history", params={"doc": doc, "section_id": section_id}).json()
    assert body["max_entries"] == DEFAULT_HISTORY_LIMIT


def test_version_list_max_entries_follows_config(client, doc, data_dir, monkeypatch):
    from interactive_docs import storage

    monkeypatch.setattr(storage, "HISTORY", storage.HISTORY.model_copy(update={"max_entries": ENV_OVERRIDE_LIMIT}))
    section_id = load_doc_state(doc).sections[0].id
    assert client.get("/api/history", params={"doc": doc, "section_id": section_id}).json()["max_entries"] == ENV_OVERRIDE_LIMIT

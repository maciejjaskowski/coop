"""ADR 0017 (amended): a comment POSTed again with the same client id (an
outbox retry) is stored once. ADR 0006: comments.jsonl stays append-only.
"""

import json

from interactive_docs import storage


def _post(client, doc, comment_id, text):
    return client.post(
        "/api/comment",
        json={"doc": doc, "section_id": "general", "text": text, "id": comment_id},
    )


def test_same_client_id_posted_twice_is_stored_once_and_append_only(client, doc, data_dir):
    comments_file = data_dir / doc / "comments.jsonl"
    assert _post(client, doc, "outbox-1", "first").status_code == 200
    before = comments_file.read_bytes()

    retry = _post(client, doc, "outbox-1", "first")

    assert retry.status_code == 200
    assert retry.json() == {"ok": True, "id": "outbox-1"}
    assert comments_file.read_bytes() == before


def test_different_client_ids_are_both_stored_after_a_duplicate(client, doc, data_dir):
    comments_file = data_dir / doc / "comments.jsonl"
    _post(client, doc, "outbox-1", "first")
    _post(client, doc, "outbox-1", "first")
    before = comments_file.read_bytes()

    _post(client, doc, "outbox-2", "second")

    after = comments_file.read_bytes()
    assert after.startswith(before)
    stored_ids = [json.loads(line)["id"] for line in after.decode("utf-8").splitlines()]
    assert stored_ids == ["outbox-1", "outbox-2"]


def test_outbox_config_defaults_come_from_config_yaml():
    assert storage.OUTBOX.request_timeout_ms == 10000
    assert storage.OUTBOX.storage_key_prefix == "interactive-docs-outbox"
    assert "sent_stale_after_ms" not in storage.OutboxConfig.model_fields


def test_outbox_config_env_override(tmp_path, monkeypatch):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        "outbox:\n  request_timeout_ms: 1\n  retry_base_ms: 2\n  retry_max_ms: 3\n  retry_factor: 2\n  storage_key_prefix: k\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("INTERACTIVE_DOCS_OUTBOX_REQUEST_TIMEOUT_MS", "777")

    config = storage.load_section(config_file, "outbox", storage.OutboxConfig)

    assert config.request_timeout_ms == 777
    assert config.retry_base_ms == 2


def test_doc_page_embeds_outbox_config(client, doc):
    page = client.get(f"/{doc}/doc.html").text

    assert "{{OUTBOX_CONFIG}}" not in page
    assert storage.OUTBOX.model_dump_json() in page


def test_outbox_config_ignores_the_removed_sent_stale_key(tmp_path):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        "outbox:\n  request_timeout_ms: 1\n  retry_base_ms: 2\n  retry_max_ms: 3\n  retry_factor: 2\n  sent_stale_after_ms: 4\n  storage_key_prefix: k\n",
        encoding="utf-8",
    )

    config = storage.load_section(config_file, "outbox", storage.OutboxConfig)

    assert not hasattr(config, "sent_stale_after_ms")


def test_config_yaml_has_no_sent_stale_key():
    assert "sent_stale_after_ms" not in (storage.CODE_DIR / "config.yaml").read_text(encoding="utf-8")


def test_doc_page_has_no_stale_send_state(client, doc):
    page = client.get(f"/{doc}/doc.html").text

    assert "OUTBOX_CONFIG.sent_stale_after_ms" not in page
    assert "isStaleSent" not in page
    assert "retryStaleSent" not in page
    assert "discardStaleSent" not in page

import pytest
from pydantic import ValidationError

from interactive_docs import storage

OUT_OF_RANGE_MAX_LENGTHS = ["0", "-1", "201", "300"]

OVERLONG_TITLE_LENGTH = 300


def test_overlong_title_creates_doc_with_truncated_slug(client, data_dir):
    response = client.post("/api/docs", json={"title": "a" * OVERLONG_TITLE_LENGTH})

    assert response.status_code == 200
    slug = response.json()["slug"]
    assert len(slug) <= storage.SLUG.max_length
    assert (data_dir / slug).is_dir()


def test_overlong_titles_sharing_a_prefix_get_distinct_slugs(client):
    first = client.post("/api/docs", json={"title": "word " * OVERLONG_TITLE_LENGTH})
    second = client.post("/api/docs", json={"title": "word " * (OVERLONG_TITLE_LENGTH + 1)})

    assert first.status_code == second.status_code == 200
    assert first.json()["slug"] != second.json()["slug"]


def test_truncated_slug_drops_the_dash_left_at_the_cut(client):
    limit = storage.SLUG.max_length
    title = "a" * (limit - 1) + " b"

    response = client.post("/api/docs", json={"title": title})

    assert response.status_code == 200
    assert response.json()["slug"] == "a" * (limit - 1)


def test_truncated_slug_keeps_exactly_max_length_characters(client):
    limit = storage.SLUG.max_length

    response = client.post("/api/docs", json={"title": "a" * (limit + 50)})

    assert response.json()["slug"] == "a" * limit


@pytest.mark.parametrize("value", OUT_OF_RANGE_MAX_LENGTHS)
def test_out_of_range_max_length_env_fails_at_config_load(monkeypatch, value):
    monkeypatch.setenv("INTERACTIVE_DOCS_SLUG_MAX_LENGTH", value)

    with pytest.raises(ValidationError):
        storage.load_section(storage.CODE_DIR / "config.yaml", "slug", storage.SlugConfig)


def test_overlong_group_name_is_truncated(client):
    response = client.post("/api/docs", json={"title": "Doc", "group": "g" * OVERLONG_TITLE_LENGTH})

    assert response.status_code == 200
    state = storage.load_doc_state(response.json()["slug"])
    assert state is not None
    assert state.group is not None
    assert len(state.group) <= storage.SLUG.max_length


def test_overlong_title_response_states_slug_was_shortened(client):
    response = client.post("/api/docs", json={"title": "a" * OVERLONG_TITLE_LENGTH})

    assert response.json()["slug_shortened"] is True


def test_title_within_limit_response_states_slug_was_not_shortened(client):
    response = client.post("/api/docs", json={"title": "a" * storage.SLUG.max_length})

    assert response.json()["slug_shortened"] is False


def test_title_whose_cut_only_drops_a_trailing_dash_counts_as_shortened(client):
    limit = storage.SLUG.max_length

    response = client.post("/api/docs", json={"title": "a" * (limit - 1) + " b"})

    assert response.json()["slug_shortened"] is True


def test_duplicate_title_suffix_is_not_reported_as_shortened(client):
    client.post("/api/docs", json={"title": "Same"})

    response = client.post("/api/docs", json={"title": "Same"})

    assert response.json()["slug_shortened"] is False

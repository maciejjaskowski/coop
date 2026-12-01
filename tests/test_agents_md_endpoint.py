"""GET /api/agents.md: the dynamic-address counterpart to agents/coop-api.md
(ADR 0044's pi-rpc bridge needs this, since the `pi` subprocess it spawns may
be reached through a non-localhost PI_BRIDGE_HUB_URL). Proxied live from
disk, same live-proxy pattern as GET /api/instructions (ADR 0022), but with
the file's hardcoded `localhost:7010` / `http://127.0.0.1:7010` references
substituted for whatever host actually answered this request -- never a
hardcoded string, since the whole point is portability to an address this
test doesn't control.
"""

from pathlib import Path

COOP_API_PATH = Path(__file__).resolve().parent.parent / "agents" / "coop-api.md"


def test_agents_md_contains_requests_own_host_not_hardcoded_localhost(client):
    response = client.get("/api/agents.md")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/markdown")

    # TestClient's default base_url host -- asserting against the real
    # request's own host, not a literal "testserver" guess, keeps this test
    # honest about what's actually being verified.
    request_host = str(response.request.url).split("/api/agents.md")[0]
    assert request_host in response.text
    assert "127.0.0.1:7010" not in response.text
    assert "localhost:7010" not in response.text


def test_agents_md_is_coop_api_md_with_addresses_substituted(client):
    response = client.get("/api/agents.md")

    original = COOP_API_PATH.read_text(encoding="utf-8")
    request_host = str(response.request.url).split("/api/agents.md")[0]
    expected = original.replace("http://127.0.0.1:7010", request_host).replace(
        "localhost:7010", request_host.split("://", 1)[-1]
    )
    assert response.text == expected

"""Thin HTTP client wrapping the hub's existing comment/listen API (ADR
0044). The pi-rpc bridge is an HTTP client of coop like any other agent --
this module is the only place it talks to the hub, and it never reads or
writes anything under INTERACTIVE_DOCS_DATA directly. GET /api/hand-over is
the one route added for it (ADR 0056); GET /api/comments, POST /api/listen,
/api/listen-group, /api/comment/land, /api/reply, /api/section and
/api/item are all pre-existing endpoints.

`http` is injected (an `httpx.Client`, or anything with the same
`get`/`post` signatures, such as `fastapi.testclient.TestClient`) rather
than constructed here -- dependency injection over parameter drilling, per
`agents/dev-practices.md`.
"""
from __future__ import annotations

from typing import Any, cast


STATE_ROUTE = "/api/state"
HAND_OVER_ROUTE = "/api/hand-over"


class UnknownSinceId(Exception):
    """Raised when GET /api/comments 404s with {"error": "unknown
    since_id", ...} (see routes_comments.py) -- a stale/unknown cursor, not
    "nothing new"."""

    def __init__(self, first_id: str | None, last_id: str | None):
        super().__init__(f"unknown since_id (first_id={first_id!r}, last_id={last_id!r})")
        self.first_id = first_id
        self.last_id = last_id


class HubClient:
    # `http` is injected deliberately untyped: `httpx.Client` and
    # `fastapi.testclient.TestClient` (an httpx.Client subclass used by
    # scripts/bridges/test_daemon.py) both satisfy the same `get`/`post`
    # usage below, but ty's structural Protocol matching is stricter about
    # `**kwargs` than either class's own real signature, so a Protocol type
    # here would reject one of the two for no behavioral reason.
    def __init__(self, http: Any):
        self._http = http

    def listen(self, doc: str, agent_id: str) -> None:
        resp = self._http.post("/api/listen", json={"doc": doc, "agent_id": agent_id})
        resp.raise_for_status()

    def heartbeat(self, doc: str, agent_id: str) -> None:
        resp = self._http.post("/api/heartbeat", json={"doc": doc, "agent_id": agent_id})
        resp.raise_for_status()

    def listen_group(self, group: str, agent_id: str) -> None:
        resp = self._http.post(
            "/api/listen-group", json={"group": group, "agent_id": agent_id}
        )
        resp.raise_for_status()

    def list_groups(self) -> list[str]:
        resp = self._http.get("/api/groups")
        resp.raise_for_status()
        return cast(list[str], resp.json())

    def list_docs(self, group: str | None = None) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"group": group} if group is not None else {}
        resp = self._http.get("/api/docs", params=params)
        resp.raise_for_status()
        return resp.json()

    def poll_comments(self, doc: str, since_id: str | None = None) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"doc": doc}
        if since_id is not None:
            params["since_id"] = since_id
        resp = self._http.get("/api/comments", params=params)
        if resp.status_code == 404:
            body = resp.json()
            if "first_id" in body or "last_id" in body:
                raise UnknownSinceId(body.get("first_id"), body.get("last_id"))
        resp.raise_for_status()
        return resp.json()

    def agent_instructions(self, doc: str) -> dict[str, Any] | None:
        resp = self._http.get("/api/agent-instructions", params={"doc": doc})
        resp.raise_for_status()
        return cast("dict[str, Any] | None", resp.json().get("active"))

    def open_hand_over(self, doc: str) -> dict[str, Any] | None:
        resp = self._http.get(HAND_OVER_ROUTE, params={"doc": doc})
        resp.raise_for_status()
        return cast("dict[str, Any] | None", resp.json().get("hand_over"))

    def propose_shared_note(self, doc: str, text: str) -> None:
        resp = self._http.post("/api/shared-note/propose", json={"doc": doc, "text": text})
        resp.raise_for_status()

    def answer_hand_over(self, doc: str, hand_over_id: str, agent_id: str) -> None:
        resp = self._http.post(
            "/api/hand-over/answer",
            json={"doc": doc, "hand_over_id": hand_over_id, "agent_id": agent_id},
        )
        resp.raise_for_status()

    def create_section(self, doc: str, title: str, agent_id: str) -> str:
        resp = self._http.post(
            "/api/section", json={"doc": doc, "title": title, "agent_id": agent_id}
        )
        resp.raise_for_status()
        return cast(str, resp.json()["id"])

    def create_item(self, doc: str, parent_id: str, title: str, agent_id: str) -> str:
        resp = self._http.post(
            "/api/item",
            json={"doc": doc, "parent_id": parent_id, "title": title, "agent_id": agent_id},
        )
        resp.raise_for_status()
        return cast(str, resp.json()["id"])

    def land(self, doc: str, section_id: str, comment_id: str) -> None:
        resp = self._http.post(
            "/api/comment/land",
            json={"doc": doc, "section_id": section_id, "comment_id": comment_id},
        )
        resp.raise_for_status()

    def reply(
        self,
        doc: str,
        section_id: str,
        text: str,
        agent_id: str,
        kind: str | None = None,
        comment_id: str | None = None,
        comment_state: str | None = None,
    ) -> None:
        # `kind` (adr/0047): omitted from the request body entirely when
        # `None`, not sent as a `null`-valued key -- keeps the body
        # byte-identical to a pre-0047 caller's for an ordinary reply.
        body: dict[str, Any] = {
            "doc": doc,
            "section_id": section_id,
            "text": text,
            "agent_id": agent_id,
        }
        if kind is not None:
            body["kind"] = kind
        if comment_id is not None:
            body["comment_id"] = comment_id
        if comment_state is not None:
            body["comment_state"] = comment_state
        resp = self._http.post("/api/reply", json=body)
        resp.raise_for_status()

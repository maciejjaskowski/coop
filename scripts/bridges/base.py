"""Generic bridge interface (ADR 0044).

Deliberately minimal: a `Bridge` owns zero or more independent per-doc
sessions and exposes three methods. A daemon loop (see `daemon.py`) drives
it entirely from the outside, over the hub's existing HTTP API -- a bridge
implementation itself never talks to the hub. Adding a protocol other than
pi's later means writing one more sibling module implementing this same
interface, not extending any registry/plugin-loading machinery here.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass


class BridgeCrashed(Exception):
    """Raised by `Bridge.send()` when the underlying per-doc session has
    died (before or during that call). The caller is responsible for not
    calling `send()` again for that doc until `restart()` is called -- a
    bridge implementation never silently restarts its own session."""


@dataclass
class BridgeReply:
    """The result of one `Bridge.send()` call (adr/0047): `thinking`, the
    model's own "thinking"/reasoning content for this turn, kept separate
    from `text`, its final answer, so a caller can post them as two distinct
    hub replies (see `daemon.py`'s `_handle_line`). `thinking` is often
    empty -- not every turn produces any, and an implementation with no
    concept of thinking content at all always leaves it empty.

    `posted_own_reply` is True when the underlying tool already posted its
    answer to the hub itself during the turn; `text` is then only the tool's
    own narration about that post, and a caller must not post it again."""

    thinking: str
    text: str
    posted_own_reply: bool = False


ThinkingPoster = Callable[[str], None]


class Bridge(ABC):
    @abstractmethod
    def send(
        self,
        doc: str,
        text: str,
        section_id: str,
        comment_id: str,
        post_thinking: ThinkingPoster | None = None,
    ) -> BridgeReply:
        """Feed `text` verbatim into `doc`'s own session -- starting one
        lazily on first use for that doc -- and return that session's
        reply as a `BridgeReply` (thinking content, if any, plus the final
        answer), both verbatim. Raises `BridgeCrashed` if the session's
        underlying process has died. `section_id` identifies which section
        the comment belongs to and `comment_id` which comment it is, for an
        implementation that needs to tell the underlying tool that (see
        `pi_rpc.py`'s own use of them).

        `post_thinking`, when given, is called with the turn's thinking text
        at the latest moment that is still before the underlying tool posts
        its own reply to the hub (adr/0047), so the thinking reply lands
        first. Thinking handed to it is then left out of the returned
        `BridgeReply.thinking`."""

    @abstractmethod
    def restart(self, doc: str) -> None:
        """Discard `doc`'s current session, if any (dead or alive), so the
        next `send()` starts a fresh one. The only recovery path out of a
        `BridgeCrashed` pause -- never triggered automatically."""

    @abstractmethod
    def is_paused(self, doc: str) -> bool:
        """True once `send()` has raised `BridgeCrashed` for `doc` and
        `restart()` hasn't been called since."""

"""agent_instructions.json (ADR 0056): a doc's owner-written instructions for
the agent, stored as a list of variants. The owner writes them through
routes_agent_instructions.py; the agent only reads the active variant through
GET /api/agent-instructions. The text is never part of the shared note.

Depends on storage.py for DATA_DIR, doc_dir, write_lock, comments_file and the
control-line tags, same as notes.py and tasks.py.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from interactive_docs import storage

HOOK_EVENTS = ("before_reply", "on_comment", "on_stop")
CONTROL_LINE_TYPE = "agent_instructions_changed"


class InstructionVariant(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: uuid.uuid4().hex, min_length=1)
    name: str = Field(min_length=1)
    text: str = ""
    active: bool = False
    hooks: dict[str, str] = Field(default_factory=dict)

    @field_validator("hooks", mode="before")
    @classmethod
    def _known_hooks_only(cls, value):
        if not isinstance(value, dict):
            return {}
        return {
            event: text
            for event, text in value.items()
            if event in HOOK_EVENTS and isinstance(text, str) and text
        }


class AgentInstructionsFile(BaseModel):
    model_config = ConfigDict(extra="ignore")
    variants: list[InstructionVariant] = Field(default_factory=list)
    updated_ts: str | None = None

    @field_validator("variants", mode="before")
    @classmethod
    def _filter_variants(cls, value):
        if not isinstance(value, list):
            return []
        valid = []
        for entry in value:
            try:
                valid.append(InstructionVariant.model_validate(entry))
            except ValidationError:
                continue
        return valid


class AgentInstructionsChangedLine(BaseModel):
    model_config = ConfigDict(extra="allow")
    type: str = CONTROL_LINE_TYPE
    doc: str
    id: str
    ts: str
    template_version: int | None = None
    shared_note: str | None = None


class PutAgentInstructionsRequest(BaseModel):
    doc: str | None = None
    variants: list[InstructionVariant] | None = None

    @model_validator(mode="after")
    def _within_size_limits(self):
        limits = storage.AGENT_INSTRUCTIONS
        variants = self.variants or []
        if len(variants) > limits.max_variants:
            raise ValueError(f"at most {limits.max_variants} variants")
        for variant in variants:
            if len(variant.name) > limits.max_name_length:
                raise ValueError(f"variant name is longer than {limits.max_name_length} characters")
            if len(variant.text) > limits.max_text_length:
                raise ValueError(f"variant text is longer than {limits.max_text_length} characters")
            if any(len(hook) > limits.max_hook_text_length for hook in variant.hooks.values()):
                raise ValueError(f"hook text is longer than {limits.max_hook_text_length} characters")
        return self


def doc_exists(slug: str) -> bool:
    return storage.doc_dir(slug).is_dir()


def _file(slug: str) -> Path:
    return storage.doc_dir(slug) / "agent_instructions.json"


def _single_active(variants: list[InstructionVariant]) -> list[InstructionVariant]:
    seen_active = False
    result = []
    for variant in variants:
        keep = variant.active and not seen_active
        seen_active = seen_active or keep
        result.append(variant.model_copy(update={"active": keep}))
    return result


def read(slug: str) -> AgentInstructionsFile:
    try:
        raw = json.loads(_file(slug).read_text(encoding="utf-8"))
        stored = AgentInstructionsFile.model_validate(raw)
    except (FileNotFoundError, json.JSONDecodeError, OSError, ValidationError):
        return AgentInstructionsFile()
    return stored.model_copy(update={"variants": _single_active(stored.variants)})


def view(stored: AgentInstructionsFile) -> dict[str, Any]:
    active = next((variant for variant in stored.variants if variant.active), None)
    return {
        "variants": [variant.model_dump() for variant in stored.variants],
        "active": active.model_dump() if active else None,
        "updated_ts": stored.updated_ts,
        "hook_events": list(HOOK_EVENTS),
        "limits": storage.AGENT_INSTRUCTIONS.model_dump(),
    }


def has_valid_active_count(variants: list[InstructionVariant]) -> bool:
    if not variants:
        return True
    return sum(1 for variant in variants if variant.active) == 1


def has_unique_ids(variants: list[InstructionVariant]) -> bool:
    return len({variant.id for variant in variants}) == len(variants)


def save_and_report_change(slug: str, variants: list[InstructionVariant]) -> bool:
    with storage.write_lock:
        current = read(slug)
        if [v.model_dump() for v in current.variants] == [v.model_dump() for v in variants]:
            return False
        updated_ts = storage.now_iso()
        _file(slug).write_text(
            AgentInstructionsFile(variants=variants, updated_ts=updated_ts).model_dump_json(indent=2),
            encoding="utf-8",
        )
        line = AgentInstructionsChangedLine(
            doc=slug,
            id=uuid.uuid4().hex,
            ts=updated_ts,
            template_version=storage.template_version(),
            shared_note=storage.shared_note_snapshot(slug),
        )
        with storage.comments_file(slug).open("a", encoding="utf-8") as f:
            f.write(line.model_dump_json(exclude_none=True) + "\n")
    return True

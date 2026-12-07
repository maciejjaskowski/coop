from __future__ import annotations

import re

from fastapi import Request

from interactive_docs import storage

FORWARDED_PREFIX_HEADER = "x-forwarded-prefix"
SAFE_SEGMENT = re.compile(r"[A-Za-z0-9._~-]+")
DOT_ONLY_SEGMENT = re.compile(r"\.+")


def path_prefix(request: Request) -> str:
    raw = request.headers.get(FORWARDED_PREFIX_HEADER, "")
    if len(raw) > storage.PUBLIC_URL.max_prefix_length:
        return ""
    segments = [segment for segment in raw.split("/") if segment]
    for segment in segments:
        if not SAFE_SEGMENT.fullmatch(segment) or DOT_ONLY_SEGMENT.fullmatch(segment):
            return ""
    return "".join(f"/{segment}" for segment in segments)


def public_base_url(request: Request) -> str:
    return f"{str(request.base_url).rstrip('/')}{path_prefix(request)}"

"""Reasoning levels a service publishes in its own /v1/models entries.

Kept apart from the catalog metadata so the stock model-effort lookup can stay untouched: discovered levels are
written into the same service-keyed efforts table the stock lookup already reads.
"""
from __future__ import annotations

from typing import Any
import urllib.parse

from freehand.modelmetadata import LEVELS, effort_levels


def service(api_base: Any) -> str:
    """The service key the catalog efforts table uses for this API address."""
    return (urllib.parse.urlparse(str(api_base or "")).hostname or "").lower()


def levels(info: Any) -> str | None:
    """The levels a /v1/models entry publishes ("low medium high"), "" when it says reasoning is off, else None."""
    if not isinstance(info, dict):
        return None
    found: set[str] = set()
    known = False
    for key in ("supported_reasoning_levels", "reasoning_levels"):
        values = info.get(key)
        if not isinstance(values, list):
            continue
        for value in values:
            effort = value if isinstance(value, str) else (value.get("effort") if isinstance(value, dict) else None)
            if isinstance(effort, str) and effort in LEVELS:
                found.add(effort)
                known = True
    if known:
        return " ".join(level for level in LEVELS if level in found)
    if "reasoning_options" in info:
        return effort_levels(info.get("reasoning_options"))
    if info.get("reasoning") is False:
        return ""
    return None


def merge(cached: dict[str, Any], provider: dict[str, Any]) -> dict[str, dict[str, str]]:
    """Combine the catalog table with levels reported by services' model lists (the service list wins)."""
    merged: dict[str, Any] = dict(cached) if isinstance(cached, dict) else {}
    for name, models in (provider or {}).items():
        if isinstance(name, str) and isinstance(models, dict):
            merged[name] = {**(merged.get(name) or {}), **models}
    return merged

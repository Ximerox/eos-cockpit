"""What went to EOS, what came back, what was switched and what failed. No Home Assistant imports.

An entry has a code and data; the panel turns them into text. Repeats are folded: an entry with
the same key as the newest entry of its code only counts up, so the minute-by-minute messages
do not push everything else out.
"""

from __future__ import annotations

from collections import deque
from datetime import datetime

OUT, IN, SWITCH, ERROR = "out", "in", "switch", "error"


def short(value, limit: int = 300) -> str:
    text = value if isinstance(value, str) else repr(value)
    return text if len(text) <= limit else text[:limit] + " …"


class Journal:
    def __init__(self, size: int = 400) -> None:
        self._entries: deque[dict] = deque(maxlen=size)
        self._next = 1

    def add(self, kind: str, code: str, data: dict | None = None, *, when: datetime, key: str | None = None) -> None:
        stamp = when.isoformat()
        if key is not None:
            for entry in reversed(self._entries):
                if entry["code"] != code:
                    continue
                if entry["key"] == key:  # the newest of its code says the same: fold
                    self._entries.remove(entry)
                    entry.update(t=stamp, count=entry["count"] + 1, data=data or {})
                    self._entries.append(entry)
                    return
                break
        self._entries.append({"id": self._next, "t": stamp, "first": stamp, "count": 1, "kind": kind, "code": code,
                              "key": key, "data": data or {}})
        self._next += 1

    def entries(self) -> list[dict]:
        """Newest first."""
        return [{name: value for name, value in entry.items() if name != "key"} for entry in reversed(self._entries)]

"""Redis-backed storage for the shortener.

Keys:
    url:counter          -> integer, INCR gives each new link a unique id
    url:<code>           -> the long URL
    clicks:<code>        -> integer click count
"""
from __future__ import annotations

from .shortener import encode


class LinkStore:
    def __init__(self, redis):
        self.redis = redis

    def create(self, long_url: str) -> str:
        """Allocate a new short code for long_url and return it."""
        new_id = self.redis.incr("url:counter")
        code = encode(new_id)
        self.redis.set(f"url:{code}", long_url)
        return code

    def resolve(self, code: str) -> str | None:
        """Return the long URL for a code, or None if unknown."""
        value = self.redis.get(f"url:{code}")
        if value is None:
            return None
        return value.decode() if isinstance(value, bytes) else value

    def record_click(self, code: str) -> None:
        self.redis.incr(f"clicks:{code}")

    def clicks(self, code: str) -> int:
        value = self.redis.get(f"clicks:{code}")
        if value is None:
            return 0
        return int(value)

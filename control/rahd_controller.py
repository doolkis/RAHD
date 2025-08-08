# -*- coding: utf-8 -*-
"""
RAHD Controller – rövid/közép/hosszú memória összefogása.
Egyszerű irányító, hogy a MEM-1/2/3 elérhető legyen 1 helyről.

API példa:
    c = RAHDController(short_max=256)
    c.put_short("session", {"user":"joe"})
    c.put_mid("Kedves felhasználó")
    c.put_long({"kind":"note","text":"első jegyzet"})
    assert c.get_short("session")["user"] == "joe"
    hits = c.match_mid("kedves felh")
    data = c.query_long(lambda d: d.get("kind") == "note")
"""
from __future__ import annotations

from typing import Any, Callable, List, Tuple

# Short (LRU)
from memory.rahd_short_memory import ShortMemoryLRU

# Mid (trigram cosine) – modul-szintű store/match_pattern
import memory.rahd_mid_memory as mid

# Long (JSON)
from memory import rahd_long_memory as lmem


class RAHDController:
    def __init__(self, short_max: int = 256) -> None:
        self.short = ShortMemoryLRU[str, Any](max_size=short_max)

    # --- Short memory (LRU) ---
    def put_short(self, key: str, value: Any) -> None:
        self.short.store(key, value)

    def get_short(self, key: str) -> Any:
        return self.short.retrieve(key)

    # --- Mid memory (patterns) ---
    def put_mid(self, pattern: str) -> None:
        mid.store(pattern)

    def match_mid(self, input_text: str, threshold: float = 0.6) -> List[Tuple[str, float]]:
        return mid.match_pattern(input_text, threshold=threshold)

    # --- Long memory (JSON) ---
    def put_long(self, record: dict) -> None:
        lmem.save(record)

    def load_long(self) -> list[dict]:
        return lmem.load()

    def query_long(self, cond: Callable[[dict], bool]) -> list[dict]:
        return lmem.query(cond)

    # --- Egyszerű "prioritize" router ---
    def prioritize(self, item: Any) -> None:
        """
        Laza heurisztika:
        - (key, value) tuple -> short
        - str -> mid (mintának tekintjük)
        - dict -> long (tartós)
        - egyéb -> long, 'data' kulcs alá csomagolva
        """
        if isinstance(item, tuple) and len(item) == 2:
            k, v = item
            self.put_short(str(k), v)
        elif isinstance(item, str):
            self.put_mid(item)
        elif isinstance(item, dict):
            self.put_long(item)
        else:
            self.put_long({"data": item})

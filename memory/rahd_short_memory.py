# tests/test_memory_short.py
import pytest

from memory.rahd_short_memory import ShortMemoryLRU


def test_store_and_retrieve_basic():
    mem = ShortMemoryLRU[str, int](max_size=3)
    mem.store("a", 1)
    mem.store("b", 2)
    assert mem.retrieve("a") == 1
    assert mem.retrieve("b") == 2
    assert mem.retrieve("missing") is None


def test_contains_and_dunder():
    mem = ShortMemoryLRU[str, int](2)
    mem.store("x", 10)
    assert mem.contains("x") is True
    assert ("x" in mem) is True
    assert len(mem) == 1


def test_lru_eviction_on_overflow():
    mem = ShortMemoryLRU[str, int](max_size=2)
    mem.store("a", 1)  # LRU=a
    mem.store("b", 2)  # LRU=a, MRU=b
    mem.store("c", 3)  # túlcsordulás → törlődik a LRU: a
    assert mem.contains("a") is False
    assert mem.contains("b") is True
    assert mem.contains("c") is True


def test_update_moves_to_mru():
    mem = ShortMemoryLRU[str, int](max_size=2)
    mem.store("a", 1)
    mem.store("b", 2)
    # frissítés: "a" MRU lesz
    mem.store("a", 11)
    mem.store("c", 3)  # most a LRU: "b" → törlődik
    assert mem.contains("b") is False
    assert mem.retrieve("a") == 11


def test_retrieve_moves_to_mru():
    mem = ShortMemoryLRU[str, int](max_size=2)
    mem.store("a", 1)
    mem.store("b", 2)
    # kiolvasás: "a" MRU lesz
    assert mem.retrieve("a") == 1
    mem.store("c", 3)  # most a LRU: "b" → törlődik
    assert mem.contains("b") is False
    assert mem.contains("a") is True


def test_clear_and_len():
    mem = ShortMemoryLRU[str, int](max_size=3)
    for i in range(3):
        mem.store(str(i), i)
    assert len(mem) == 3
    mem.clear()
    assert len(mem) == 0
    assert mem.retrieve("0") is None


def test_invalid_max_size_type():
    with pytest.raises(TypeError):
        ShortMemoryLRU(max_size="2")  # type: ignore[arg-type]


def test_invalid_max_size_value():
    with pytest.raises(ValueError):
        ShortMemoryLRU(max_size=0)

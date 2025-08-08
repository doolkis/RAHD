# -*- coding: utf-8 -*-
import pytest

from memory.rahd_mid_memory import store, match_pattern


@pytest.fixture(autouse=True)
def _isolation():
    # A modul singletonja miatt minden teszt külön modulpéldányt igényelne.
    # Egyszerű workaround: újratöltjük a modult tesztek között.
    import importlib, memory.rahd_mid_memory as mm
    importlib.reload(mm)
    globals()["store"] = mm.store
    globals()["match_pattern"] = mm.match_pattern
    yield


def test_positive_matches_sorted_and_threshold():
    samples = [
        "Hello világ",
        "A gyors barna róka átugrik",
        "Budapest, Magyarország",
        "Python programozás",
        "Lorem ipsum dolor sit amet",
    ]
    for s in samples:
        store(s)

    # Hasonló a "Hello világ"-hoz (elütés + ékezet)
    q = "hello vilag"
    res = match_pattern(q, threshold=0.5)
    assert res, "Legalább egy találatot várunk"
    # Legjobb találat az első legyen
    top = res[0][0]
    assert "Hello világ" in top

    # Threshold szigorítás: 0.9-re már ne legyen találat
    strict = match_pattern(q, threshold=0.9)
    assert strict == []


def test_negative_no_match():
    for s in ["Python programozás", "Budapest Hungary", "lorem IPSUM"]:
        store(s)
    # Teljesen eltérő minta
    res = match_pattern("java coffee", threshold=0.6)
    assert res == []


def test_tie_breaker_stable_order():
    # Két nagyon hasonló minta – pontegyenlőség esetén ABC szerint rendezünk
    store("almafa")
    store("almamag")
    out = match_pattern("almanedv", threshold=0.1)
    assert out == sorted(out, key=lambda t: (-t[1], t[0]))

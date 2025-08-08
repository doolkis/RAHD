# -*- coding: utf-8 -*-
"""
RAHDMidMemory – minták tárolása és hasonlósági lekérdezés.

API:
    store(pattern: str) -> None
    match_pattern(input_text: str, threshold: float = 0.6) -> list[tuple[str, float]]

Elfogadás:
- Találatok hasonlóság szerinti sorrendben.
- threshold működik (csak >= threshold pontszámú találatok).
Spec: RAHD v2.0 – Fejlesztési feladatkiosztás / MEM-2.  # noqa: E501
"""
from __future__ import annotations

from collections import Counter
from typing import Dict, Iterable, List, Tuple
import unicodedata


def _normalize(text: str) -> str:
    # Normalizálás ékezetes UTF-8 támogatással (NFC), kisbetűsítés.
    return unicodedata.normalize("NFC", text).casefold().strip()


def _trigrams(text: str) -> Iterable[str]:
    # Egyszerű karakter trigramok szóközökkel együtt.
    if not text:
        return []
    padded = f"  {text}  "
    return (padded[i : i + 3] for i in range(len(padded) - 2))


def _vec(text: str) -> Counter:
    return Counter(_trigrams(_normalize(text)))


def _cosine(a: Counter, b: Counter) -> float:
    if not a or not b:
        return 0.0
    dot = sum(a[g] * b[g] for g in a.keys() & b.keys())
    na = sum(v * v for v in a.values()) ** 0.5
    nb = sum(v * v for v in b.values()) ** 0.5
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


class _MidMemory:
    """
    Egyszerű mintatároló + hasonlósági kereső.
    Dedup: azonos normalizált mintát nem tároljuk többször.
    """

    def __init__(self) -> None:
        self._patterns: Dict[str, Counter] = {}  # norm_text -> tf vektor
        self._originals: Dict[str, str] = {}  # norm_text -> eredeti megőrzése

    def store(self, pattern: str) -> None:
        norm = _normalize(pattern)
        if not norm:
            return
        if norm in self._patterns:
            return
        self._patterns[norm] = _vec(pattern)
        self._originals[norm] = pattern

    def match_pattern(self, input_text: str, threshold: float = 0.6) -> List[Tuple[str, float]]:
        query_v = _vec(input_text)
        scores: List[Tuple[str, float]] = []
        for norm, vec in self._patterns.items():
            score = _cosine(query_v, vec)
            if score >= float(threshold):
                scores.append((self._originals[norm], round(score, 6)))
        # Rendezés pontszám (desc), azonos pontnál ABC szerint stabil.
        scores.sort(key=lambda t: (-t[1], t[0]))
        return scores


# Modul-szintű singleton + API-wrapper a ticket szerinti aláírásokhoz.
_MM = _MidMemory()


def store(pattern: str) -> None:
    """
    Minta eltárolása (idempotens a normalizált szövegre).
    """
    _MM.store(pattern)


def match_pattern(input_text: str, threshold: float = 0.6) -> List[Tuple[str, float]]:
    """
    Hasonlósági keresés karakter-trigram koszinusszal.

    :param input_text: lekérdezett szöveg
    :param threshold: alsó küszöb (0..1)
    :return: [(eredeti_minta, pontszám)], pontszám szerint csökkenő sorrendben.
    """
    return _MM.match_pattern(input_text, threshold=threshold)

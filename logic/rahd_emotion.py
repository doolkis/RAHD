# logic/rahd_emotion.py
from typing import Dict, List

POSITIVE_WORDS = ["jó", "imádom", "szeretem", "great", "love", "fantasztikus", "pozitív", "elégedett"]
NEGATIVE_WORDS = ["rossz", "utálom", "csalódott", "borzalmas", "worried", "aggódom", "negatív", "szomorú"]

def evaluate_emotion(text: str) -> Dict:
    t = text.lower()
    score = 0
    tags: List[str] = []

    for w in POSITIVE_WORDS:
        if w in t:
            score += 1
            tags.append(w)
    for w in NEGATIVE_WORDS:
        if w in t:
            score -= 1
            tags.append(w)

    valence = max(-1.0, min(1.0, score / 3))
    arousal = min(1.0, abs(valence))
    dominance = 0.5 + (valence / 2)

    return {
        "valence": valence,
        "arousal": arousal,
        "dominance": dominance,
        "tags": tags,
        "confidence": 0.8
    }

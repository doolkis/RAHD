from difflib import SequenceMatcher

class MidMemory:
    def __init__(self):
        self.patterns = []

    def store(self, pattern: str):
        if not isinstance(pattern, str):
            raise TypeError("A minta sztring kell legyen.")
        self.patterns.append(pattern)

    def match_pattern(self, input_text: str, threshold: float = 0.6):
        matches = []
        for pattern in self.patterns:
            similarity = SequenceMatcher(None, input_text, pattern).ratio()
            if similarity >= threshold:
                matches.append((pattern, similarity))
        matches.sort(key=lambda x: x[1], reverse=True)
        return matches

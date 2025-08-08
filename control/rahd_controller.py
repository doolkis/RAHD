from memory.rahd_short_memory import ShortMemoryLRU
from memory.rahd_mid_memory import MidMemory
from memory.rahd_long_memory import LongMemory

class MemoryController:
    def __init__(self):
        self.short = ShortMemoryLRU(max_size=5)
        self.mid = MidMemory()
        self.long = LongMemory("long_memory.json")

    def prioritize(self, data: dict):
        priority = data.get("priority", "").lower()
        if priority == "high":
            self.long.save(data); return "long"
        elif priority == "medium":
            if "pattern" in data: self.mid.store(data["pattern"]); return "mid"
        else:
            key = data.get("key", str(hash(str(data))))
            self.short.store(key, data); return "short"

    def migrate(self, from_layer: str, to_layer: str, data):
        if to_layer == "short":
            key = data.get("key", str(hash(str(data))))
            self.short.store(key, data)
        elif to_layer == "mid":
            if "pattern" in data: self.mid.store(data["pattern"])
        elif to_layer == "long":
            self.long.save(data)
        else:
            raise ValueError(f"Ismeretlen célréteg: {to_layer}")

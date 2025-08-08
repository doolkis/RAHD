import json, os

class LongMemory:
    def __init__(self, filepath="long_memory.json"):
        self.filepath = filepath
        self._ensure_file()

    def _ensure_file(self):
        if not os.path.exists(self.filepath):
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump([], f)

    def save(self, data: dict):
        if not isinstance(data, dict):
            raise TypeError("A mentendő adatnak dict típusúnak kell lennie.")
        all_data = self.load()
        all_data.append(data)
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(all_data, f, ensure_ascii=False, indent=2)

    def load(self):
        with open(self.filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def query(self, condition_fn):
        return [item for item in self.load() if condition_fn(item)]

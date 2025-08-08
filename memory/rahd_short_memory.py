from collections import OrderedDict

class ShortMemoryLRU:
    def __init__(self, max_size: int = 100):
        if max_size <= 0:
            raise ValueError("max_size pozitív egész szám kell legyen.")
        self.max_size = max_size
        self.cache = OrderedDict()

    def store(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.max_size:
            self.cache.popitem(last=False)

    def retrieve(self, key):
        if key not in self.cache:
            return None
        self.cache.move_to_end(key)
        return self.cache[key]

    def contains(self, key):
        return key in self.cache

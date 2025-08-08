class PathInterpreter:
    def __init__(self):
        self.symbol_map = {
            "R": "reakció",
            "R'": "visszareakció",
            "F": "figyelem",
            "F'": "felismerés",
            "D": "döntés",
            "D2": "dupla döntés",
            "U": "újraértékelés",
            "L": "logikai elágazás",
        }
        self.composite_patterns = {
            ("R", "F'", "D2"): "ellentmondás feloldása",
            ("F", "D"): "reagálás és döntés",
        }

    def interpret_path(self, path_list):
        if not isinstance(path_list, list):
            raise TypeError("Bemenetnek listának kell lennie.")
        composite = self.composite_patterns.get(tuple(path_list))
        if composite:
            return [composite]
        return [self.symbol_map.get(s, f"(ismeretlen: {s})") for s in path_list]

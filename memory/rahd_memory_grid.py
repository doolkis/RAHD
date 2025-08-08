class MemoryGrid:
    @staticmethod
    def _validate_coords(x, y, z):
        for val in (x, y, z):
            if not isinstance(val, int) or val < 0:
                raise ValueError("Koordináták nemnegatív egész számok kell legyenek.")

    @staticmethod
    def get_address(x: int, y: int, z: int) -> str:
        MemoryGrid._validate_coords(x, y, z)
        return f"{x:02X}-{y:02X}-{z:02X}"

    @staticmethod
    def resolve_address(address: str) -> tuple:
        try:
            parts = address.split("-")
            if len(parts) != 3:
                raise ValueError
            return tuple(int(p, 16) for p in parts)
        except Exception:
            raise ValueError("Érvénytelen HEX cím formátum (pl. '1F-0A-2B').")

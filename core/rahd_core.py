def encode(text: str) -> str:
    """Szöveg HEX-re kódolása."""
    if not isinstance(text, str):
        raise TypeError("A bemenet nem sztring.")
    return text.encode("utf-8").hex().upper()

def decode(hex_str: str) -> str:
    """HEX visszaalakítása szöveggé."""
    if not isinstance(hex_str, str):
        raise TypeError("A bemenet nem sztring.")
    try:
        return bytes.fromhex(hex_str).decode("utf-8")
    except ValueError:
        raise ValueError("Érvénytelen HEX formátum.")

import pytest
from core.rahd_core import encode, decode

def test_basic_roundtrip():
    text = "hello"
    h = encode(text)
    assert h == "68656C6C6F"
    assert decode(h) == text

def test_accented_utf8_roundtrip():
    text = "árvíztűrő tükörfúrógép"
    h = encode(text)
    assert decode(h) == text

def test_empty_string():
    assert encode("") == ""
    assert decode("") == ""

def test_invalid_hex_characters():
    with pytest.raises(ValueError):
        decode("GG")  # 'G' nem hex

def test_invalid_hex_odd_length():
    with pytest.raises(ValueError):
        decode("ABC")  # páratlan hossz

def test_invalid_utf8_sequence():
    with pytest.raises(ValueError):
        decode("FF")  # érvénytelen UTF-8

def test_type_checks():
    with pytest.raises(TypeError):
        encode(123)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        decode(123)  # type: ignore[arg-type]

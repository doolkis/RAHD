# -*- coding: utf-8 -*-
import os
from pathlib import Path
import json
import importlib
import types

MODULE_PATH = "memory.rahd_long_memory"
ENV_VAR = "RAHD_LONG_MEMORY_PATH"

def reload_with_tmp(tmp_path: Path) -> types.ModuleType:
    test_file = tmp_path / "long_memory.json"
    os.environ[ENV_VAR] = str(test_file)
    if MODULE_PATH in list(importlib.sys.modules):
        importlib.reload(importlib.import_module(MODULE_PATH))
    mod = importlib.import_module(MODULE_PATH)
    importlib.reload(mod)
    return mod

def test_load_idempotent_when_missing(tmp_path):
    mod = reload_with_tmp(tmp_path)
    assert mod.load() == []

def test_save_and_load_roundtrip(tmp_path):
    mod = reload_with_tmp(tmp_path)
    mod.save({"id": 1, "text": "alma"})
    mod.save({"id": 2, "text": "körte"})
    data = mod.load()
    assert isinstance(data, list)
    assert len(data) == 2
    assert data[0]["id"] == 1 and data[1]["id"] == 2

def test_query_filtering(tmp_path):
    mod = reload_with_tmp(tmp_path)
    mod.save({"kind": "fruit", "name": "alma", "qty": 3})
    mod.save({"kind": "fruit", "name": "körte", "qty": 1})
    mod.save({"kind": "tool",  "name": "kalapács", "qty": 5})
    only_fruits = mod.query(lambda d: d.get("kind") == "fruit")
    assert len(only_fruits) == 2
    high_qty = mod.query(lambda d: d.get("qty", 0) >= 3)
    assert len(high_qty) == 2
    bad = mod.query(lambda d: 1 / 0)  # type: ignore
    assert bad == []

def test_utf8_and_file_autocreate(tmp_path):
    mod = reload_with_tmp(tmp_path)
    mod.save({"note": "árvíztűrő tükörfúrógép"})
    file_path = Path(os.environ[ENV_VAR])
    assert file_path.exists()
    data = json.loads(file_path.read_text(encoding="utf-8"))
    assert data and isinstance(data, list)
    assert "árvíztűrő" in data[0]["note"]

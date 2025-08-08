# -*- coding: utf-8 -*-
"""
RAHD v2.0 – MEM-3: Hosszú távú memória (JSON)
Tartós tárolás listás JSON-fájlban.

API:
    save(data: dict) -> None
    load() -> list[dict]
    query(cond_fn: Callable[[dict], bool]) -> list[dict]
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable, List, Dict
import json
import os
import tempfile

_DEFAULT_REL_PATH = Path("data") / "long_memory.json"
_ENV_VAR = "RAHD_LONG_MEMORY_PATH"

def _memory_path() -> Path:
    env_path = os.getenv(_ENV_VAR)
    if env_path and env_path.strip():
        return Path(env_path).expanduser().resolve()
    root = Path(__file__).resolve().parents[1]
    return (root / _DEFAULT_REL_PATH).resolve()

def _ensure_parent_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

def _read_json_list(path: Path) -> List[Dict]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return [x for x in data if isinstance(x, dict)]
        return []
    except Exception:
        return []

def _atomic_write_json_list(path: Path, records: List[Dict]) -> None:
    _ensure_parent_dir(path)
    safe_records = [dict(x) for x in records]
    with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as tmp:
        json.dump(safe_records, tmp, ensure_ascii=False, indent=2)
        tmp.flush()
        os.fsync(tmp.fileno())
        tmp_name = tmp.name
    os.replace(tmp_name, path)

def save(data: Dict) -> None:
    path = _memory_path()
    records = _read_json_list(path)
    records.append(dict(data))
    _atomic_write_json_list(path, records)

def load() -> List[Dict]:
    path = _memory_path()
    return _read_json_list(path)

def query(cond_fn: Callable[[Dict], bool]) -> List[Dict]:
    items = load()
    try:
        return [rec for rec in items if cond_fn(rec)]
    except Exception:
        return []

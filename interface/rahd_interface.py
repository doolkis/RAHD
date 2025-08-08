# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse, json, sys
from typing import Any, Dict, List

# Core
try:
    from core.rahd_core import encode as core_encode, decode as core_decode
except Exception:
    core_encode = None
    core_decode = None

# Long memory
from memory import rahd_long_memory as LM
# Temporal
from logic import rahd_temporal as TM

def cmd_encode(args: argparse.Namespace) -> int:
    if core_encode is None:
        print("Hiba: core encode nem elérhető.", file=sys.stderr)
        return 2
    print(core_encode(args.text)); return 0

def cmd_decode(args: argparse.Namespace) -> int:
    if core_decode is None:
        print("Hiba: core decode nem elérhető.", file=sys.stderr)
        return 2
    try:
        print(core_decode(args.hex)); return 0
    except Exception as e:
        print(f"Hiba a dekódolásnál: {e}", file=sys.stderr); return 3

def _parse_kv_list(kvs: List[str]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for item in kvs or []:
        if "=" not in item:
            raise ValueError(f"Hibás --kv: {item!r}")
        k, v = item.split("=", 1)
        k, v = k.strip(), v.strip()
        try: out[k] = json.loads(v)
        except Exception: out[k] = v
    return out

def cmd_memory_put(args: argparse.Namespace) -> int:
    rec: Dict[str, Any] = {}
    if args.json:
        try:
            rec = json.loads(args.json)
            if not isinstance(rec, dict): raise ValueError("JSON objektum kell.")
        except Exception as e:
            print(f"Hibás JSON: {e}", file=sys.stderr); return 2
    if args.kv:
        try: rec.update(_parse_kv_list(args.kv))
        except Exception as e:
            print(f"Hibás --kv: {e}", file=sys.stderr); return 2
    if not rec:
        print("Adj meg --json-t vagy --kv párokat.", file=sys.stderr); return 2
    LM.save(rec); print("OK"); return 0

def cmd_memory_get(args: argparse.Namespace) -> int:
    cond = None
    if args.where:
        try:
            cond = eval(args.where, {"__builtins__": {}}, {})
            if not callable(cond): raise ValueError("A --where függvényt (lambda) adjon.")
        except Exception as e:
            print(f"Hibás --where: {e}", file=sys.stderr); return 2
    elif args.key and args.equals is not None:
        def cond(d): return d.get(args.key) == args.equals  # type: ignore
    else:
        cond = lambda d: True  # type: ignore
    res = LM.query(cond) if cond else LM.load()
    print(json.dumps(res, ensure_ascii=False, indent=2)); return 0

def cmd_tm_add(args: argparse.Namespace) -> int:
    TM.tm_add(args.text, tags=args.tag or None); print("OK"); return 0

def cmd_tm_last(args: argparse.Namespace) -> int:
    out = TM.tm_last(args.n); print(json.dumps(out, ensure_ascii=False, indent=2)); return 0

def cmd_tm_range(args: argparse.Namespace) -> int:
    out = TM.tm_range(args.start, args.end); print(json.dumps(out, ensure_ascii=False, indent=2)); return 0

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="rahd", description="RAHD CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_enc = sub.add_parser("encode"); p_enc.add_argument("--text", required=True); p_enc.set_defaults(func=cmd_encode)
    p_dec = sub.add_parser("decode"); p_dec.add_argument("--hex", required=True);  p_dec.set_defaults(func=cmd_decode)

    p_mem = sub.add_parser("memory"); sub_mem = p_mem.add_subparsers(dest="mem_cmd", required=True)
    p_put = sub_mem.add_parser("put"); p_put.add_argument("--json"); p_put.add_argument("--kv", action="append"); p_put.set_defaults(func=cmd_memory_put)
    p_get = sub_mem.add_parser("get"); p_get.add_argument("--where"); p_get.add_argument("--key"); p_get.add_argument("--equals"); p_get.set_defaults(func=cmd_memory_get)

    p_tm = sub.add_parser("tm"); sub_tm = p_tm.add_subparsers(dest="tm_cmd", required=True)
    p_tm_add = sub_tm.add_parser("add");  p_tm_add.add_argument("--text", required=True); p_tm_add.add_argument("--tag", action="append"); p_tm_add.set_defaults(func=cmd_tm_add)
    p_tm_last = sub_tm.add_parser("last"); p_tm_last.add_argument("-n", type=int, default=1); p_tm_last.set_defaults(func=cmd_tm_last)
    p_tm_range = sub_tm.add_parser("range"); p_tm_range.add_argument("--start", required=True); p_tm_range.add_argument("--end", required=True); p_tm_range.set_defaults(func=cmd_tm_range)

    return p

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv); return args.func(args)  # type: ignore[attr-defined]

if __name__ == "__main__":
    raise SystemExit(main())

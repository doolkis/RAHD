# interface/rahd_interface.py

import argparse
from core.rahd_core import encode, decode
from memory.rahd_long_memory import LongMemory
from logic.rahd_pathways import PathInterpreter

# Tartós memória (JSON fájlban)
memory = LongMemory("long_memory.json")
interpreter = PathInterpreter()


def main():
    parser = argparse.ArgumentParser(description="RAHD – Parancssoros felület")
    subparsers = parser.add_subparsers(dest="command")

    # encode
    p_enc = subparsers.add_parser("encode", help="Szöveg HEX-re kódolása")
    p_enc.add_argument("text")

    # decode
    p_dec = subparsers.add_parser("decode", help="HEX visszafejtése")
    p_dec.add_argument("hex_str")

    # memory put (tartós)
    p_put = subparsers.add_parser("memory_put", help="Adat mentése (tartós memória)")
    p_put.add_argument("key")
    p_put.add_argument("value")

    # memory get (tartós)
    p_get = subparsers.add_parser("memory_get", help="Adat lekérdezése (tartós memória)")
    p_get.add_argument("key")

    # run path
    p_path = subparsers.add_parser("run_path", help="Jelentésútvonal futtatása")
    p_path.add_argument("symbols", nargs="+")

    args = parser.parse_args()

    if args.command == "encode":
        print(encode(args.text))

    elif args.command == "decode":
        try:
            print(decode(args.hex_str))
        except ValueError as e:
            print("Hibás HEX:", e)

    elif args.command == "memory_put":
        memory.save({"key": args.key, "value": args.value})
        print(f"Mentve (tartósan): {args.key} → {args.value}")

    elif args.command == "memory_get":
        items = memory.load()
        found = next((i["value"] for i in items if i.get("key") == args.key), None)
        if found is not None:
            print(f"{args.key} → {found}")
        else:
            print(f"{args.key} nem található.")

    elif args.command == "run_path":
        print("→", " | ".join(interpreter.interpret_path(args.symbols)))

    else:
        parser.print_help()


if __name__ == "__main__":
    main()

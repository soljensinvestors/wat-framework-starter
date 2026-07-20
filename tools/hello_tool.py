#!/usr/bin/env python3
"""
hello_tool.py — Tool minimo verificador de entorno WAT.

Es el primer comando del quickstart: confirma que Python, la configuracion base
(config.py) y la escritura en .tmp/ funcionan. Solo necesita python-dotenv.

Usage:
    python tools/hello_tool.py
    python tools/hello_tool.py --name "Ada"
"""
import argparse
import json
from datetime import datetime

from config import TMP_DIR, ensure_tmp


def main():
    parser = argparse.ArgumentParser(description="Verificador minimo del entorno WAT.")
    parser.add_argument("--name", default="mundo", help="Nombre a saludar (default: mundo).")
    args = parser.parse_args()

    # Nos aseguramos de que la carpeta de temporales exista.
    ensure_tmp()

    payload = {
        "tool": "hello_tool",
        "name": args.name,
        "mensaje": f"Hola, {args.name}! El entorno WAT esta listo.",
        "timestamp": datetime.now().isoformat(),
    }

    out_path = TMP_DIR / "hello.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    # Resumen legible con un check.
    print("✓ entorno WAT verificado")
    print(f"  {payload['mensaje']}")
    print(f"  timestamp: {payload['timestamp']}")
    print(f"  salida:    {out_path}")


if __name__ == "__main__":
    main()

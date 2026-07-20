#!/usr/bin/env python3
"""
write_vault_note.py — Convierte el JSON de salida de un tool en una nota de
Obsidian con frontmatter YAML (escribe al "segundo cerebro").

Toma datos ya calculados por otro tool y los renderiza como markdown listo para
el vault. Por seguridad soporta --dry-run: imprime la nota sin escribir nada.
El write-back al vault siempre debe pasar por aprobacion humana.

Usage:
    python tools/write_vault_note.py --note "02 Finanzas/snapshot.md" \\
        --template snapshot --data '{"Ventas": 100, "Margen": "42%"}'

    python tools/write_vault_note.py --note "10 Aprendizajes/nota.md" \\
        --template json --data @salida.json --dry-run
"""
import argparse
import json
from datetime import datetime
from pathlib import Path

from config import VAULT_ROOT


def _frontmatter(title, period, template):
    fecha = datetime.now().strftime("%Y-%m-%d")
    lines = [
        "---",
        f"title: {title}",
        f"period: {period}",
        f"template: {template}",
        f"created: {fecha}",
        "source: WAT tool",
        "---",
        "",
    ]
    return "\n".join(lines)


def _iter_pairs(data):
    """Normaliza el JSON de entrada a una lista de pares (clave, valor)."""
    if isinstance(data, dict):
        return list(data.items())
    if isinstance(data, list):
        return [(str(i), v) for i, v in enumerate(data)]
    return [("valor", data)]


def render_snapshot(data, period):
    """Tabla Metrica | Valor | Estado a partir de los pares del JSON."""
    rows = ["| Metrica | Valor | Estado |", "| --- | --- | --- |"]
    for key, value in _iter_pairs(data):
        if isinstance(value, dict):
            valor = value.get("valor", "")
            estado = value.get("estado", "")
        else:
            valor = value
            estado = ""
        rows.append(f"| {key} | {valor} | {estado} |")
    body = "\n".join(rows)
    return f"# Snapshot — {period}\n\n{body}\n"


def render_report(data, period):
    """Titulo + una seccion por cada clave del JSON."""
    parts = [f"# Reporte — {period}", ""]
    for key, value in _iter_pairs(data):
        parts.append(f"## {key}")
        if isinstance(value, (dict, list)):
            parts.append("```json")
            parts.append(json.dumps(value, ensure_ascii=False, indent=2))
            parts.append("```")
        else:
            parts.append(str(value))
        parts.append("")
    return "\n".join(parts)


def render_json(data, period):
    """Vuelca el JSON crudo en un bloque de codigo, con una nota."""
    dump = json.dumps(data, ensure_ascii=False, indent=2)
    return (
        f"# Datos crudos — {period}\n\n"
        "> Nota: salida directa de un tool WAT, sin procesar.\n\n"
        "```json\n"
        f"{dump}\n"
        "```\n"
    )


# Renderers disponibles (elegibles con --template).
TEMPLATES = {
    "snapshot": render_snapshot,
    "report": render_report,
    "json": render_json,
}


def _load_data(raw):
    """Soporta --data '@archivo.json' (lee del disco) o JSON inline."""
    if raw.startswith("@"):
        path = Path(raw[1:]).expanduser()
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return json.loads(raw)


def main():
    parser = argparse.ArgumentParser(description="Escribe una nota de Obsidian desde el JSON de un tool.")
    parser.add_argument("--vault", default=str(VAULT_ROOT), help="Raiz del vault (default: VAULT_ROOT de config).")
    parser.add_argument("--note", required=True, help="Ruta relativa dentro del vault, ej. '02 Finanzas/snapshot.md'.")
    parser.add_argument("--data", required=True, help="JSON inline o @archivo.json.")
    parser.add_argument("--template", choices=sorted(TEMPLATES.keys()), default="json", help="Plantilla de render.")
    parser.add_argument("--period", default=datetime.now().strftime("%Y-%m"), help="Periodo (default: YYYY-MM actual).")
    parser.add_argument("--dry-run", action="store_true", help="Imprime la nota sin escribir al disco.")
    args = parser.parse_args()

    data = _load_data(args.data)
    renderer = TEMPLATES[args.template]
    body = renderer(data, args.period)

    title = Path(args.note).stem
    content = _frontmatter(title, args.period, args.template) + body

    if args.dry_run:
        print("--- DRY RUN (no se escribio nada) ---")
        print(content)
        return

    dest = Path(args.vault) / args.note
    dest.parent.mkdir(parents=True, exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"✓ nota escrita: {dest}")


if __name__ == "__main__":
    main()

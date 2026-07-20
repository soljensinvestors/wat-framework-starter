#!/usr/bin/env python3
"""
md_to_pdf.py — Convierte un archivo Markdown a PDF (o HTML como fallback).

Lee el .md, lo convierte a HTML con la libreria `markdown` (tablas y bloques de
codigo), lo envuelve en una plantilla con CSS limpio y opcionalmente inserta un
logo desde assets/brand/. Para el PDF usa Chrome/Chromium headless (auto-
detectando el binario en macOS/Linux); si no encuentra Chrome, guarda el HTML al
lado y avisa claramente.

Marca-neutral: si no hay logo, usa un wordmark de texto placeholder.

Usage:
    python tools/md_to_pdf.py --input reporte.md
    python tools/md_to_pdf.py --input reporte.md --output reporte.pdf
    python tools/md_to_pdf.py --input reporte.md --logo assets/brand/logo.png
"""
import argparse
import base64
import subprocess
import sys
import tempfile
from pathlib import Path
from shutil import which

try:
    import markdown as md_lib
except ImportError:
    md_lib = None

from config import WAT_ROOT

CSS = """
body { font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
       color: #1a1a1a; line-height: 1.55; max-width: 800px; margin: 40px auto; padding: 0 24px; }
h1, h2, h3 { line-height: 1.25; }
h1 { border-bottom: 2px solid #dddddd; padding-bottom: 8px; }
table { border-collapse: collapse; width: 100%; margin: 16px 0; }
th, td { border: 1px solid #cccccc; padding: 8px 10px; text-align: left; }
th { background: #f4f4f4; }
code { background: #f4f4f4; padding: 2px 5px; border-radius: 4px; font-size: 0.9em; }
pre { background: #f4f4f4; padding: 12px; border-radius: 6px; overflow-x: auto; }
pre code { background: none; padding: 0; }
.brand { margin-bottom: 28px; }
.brand img { max-height: 56px; }
.brand .wordmark { font-size: 22px; font-weight: 700; letter-spacing: 1px; color: #333333; }
"""

# Rutas comunes de Chrome/Chromium en macOS y Linux.
CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/snap/bin/chromium",
]


def _find_chrome():
    for candidate in CHROME_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    # Buscar tambien en el PATH por si acaso.
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        found = which(name)
        if found:
            return found
    return None


def _find_logo(explicit_logo):
    # 1) Logo explicito por --logo.
    if explicit_logo:
        p = Path(explicit_logo)
        if p.exists():
            return p
    # 2) Buscar en assets/brand/.
    brand_dir = WAT_ROOT / "assets" / "brand"
    for name in ("logo.png", "logo_black.png"):
        candidate = brand_dir / name
        if candidate.exists():
            return candidate
    return None


def _brand_header(logo_path):
    if logo_path:
        data = base64.b64encode(logo_path.read_bytes()).decode("ascii")
        return f'<div class="brand"><img src="data:image/png;base64,{data}" alt="logo"></div>'
    # Fallback marca-neutral: wordmark de texto placeholder.
    return '<div class="brand"><span class="wordmark">[TU MARCA]</span></div>'


def _build_html(md_text, logo_path):
    if md_lib is None:
        raise RuntimeError("Falta la libreria 'markdown'. Instala con: pip install markdown")
    body_html = md_lib.markdown(md_text, extensions=["tables", "fenced_code"])
    header = _brand_header(logo_path)
    return (
        '<!DOCTYPE html>\n<html lang="es">\n<head>\n'
        '<meta charset="utf-8">\n'
        f"<style>{CSS}</style>\n"
        "</head>\n<body>\n"
        f"{header}\n{body_html}\n"
        "</body>\n</html>\n"
    )


def _render_pdf(html, output_path, chrome_bin):
    # Chrome headless necesita un archivo HTML de entrada en disco.
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html)
        tmp_path = Path(tmp.name)
    try:
        cmd = [
            chrome_bin,
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={output_path}",
            f"file://{tmp_path}",
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        tmp_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description="Convierte Markdown a PDF (HTML como fallback).")
    parser.add_argument("--input", required=True, help="Archivo .md de entrada.")
    parser.add_argument("--output", help="Archivo .pdf de salida (default: mismo nombre con .pdf).")
    parser.add_argument("--logo", help="Ruta a un logo PNG (opcional).")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"✗ No existe el archivo de entrada: {input_path}")
        sys.exit(1)

    md_text = input_path.read_text(encoding="utf-8")
    logo_path = _find_logo(args.logo)
    try:
        html = _build_html(md_text, logo_path)
    except RuntimeError as exc:
        print(f"✗ {exc}")
        sys.exit(1)

    output_path = Path(args.output) if args.output else input_path.with_suffix(".pdf")

    chrome_bin = _find_chrome()
    if chrome_bin:
        _render_pdf(html, output_path, chrome_bin)
        print(f"✓ PDF generado: {output_path}")
        if logo_path:
            print(f"  logo: {logo_path}")
        else:
            print("  logo: (placeholder de texto — no se encontro logo en assets/brand/)")
    else:
        # Fallback: guardar el HTML al lado y avisar claramente.
        html_path = output_path.with_suffix(".html")
        html_path.write_text(html, encoding="utf-8")
        print("Aviso: no se encontro Chrome/Chromium; se genero HTML en vez de PDF.")
        print(f"  HTML: {html_path}")
        print("  Para PDF instala Chrome o Chromium y vuelve a correr el tool.")


if __name__ == "__main__":
    main()

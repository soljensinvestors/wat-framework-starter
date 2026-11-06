#!/usr/bin/env python3
"""
security_scan.py — Escáner de seguridad ANTES de compartir.

Revisa una carpeta buscando:
  - Archivos que por su nombre contienen secretos (.env, credentials.json, ...).
  - Secretos incrustados en texto (llaves privadas, tokens de Anthropic/OpenAI/Shopify/
    Meta/Google/GitHub, JWT de APIs/CRMs, AWS, Slack, y asignaciones genéricas api_key/secret/password).
  - (Opcional --pii) datos personales: emails y posibles cédulas.

Es SOLO lectura, sin red, sin dependencias externas (stdlib pura).
Los secretos encontrados se muestran REDACTADOS (no se vuelven a filtrar en el reporte).

Uso:
    python tools/security_scan.py                 # escanea la raíz del proyecto
    python tools/security_scan.py <carpeta>       # escanea otra carpeta
    python tools/security_scan.py --include-tmp   # incluye .tmp/ y data/
    python tools/security_scan.py --pii           # además busca emails/cédulas
    python tools/security_scan.py --json          # salida JSON

Códigos de salida:  2 = hay CRÍTICOS · 1 = hay ALTOS · 0 = limpio
"""
from __future__ import annotations
import argparse
import json
import os
import re
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".idea", ".vscode"}
HEAVY_DIRS = {".tmp", "data"}  # se saltan salvo --include-tmp

SENSITIVE_FILENAMES = {
    ".env", "credentials.json", "token.json", "service_account.json",
    "client_secret.json",
}
SENSITIVE_SUFFIXES = (".pem", ".key", ".p12", ".pfx")

# Extensiones binarias/ofimáticas: no se escanea su contenido de texto.
BINARY_EXT = {
    ".pdf", ".xlsx", ".xls", ".docx", ".doc", ".pptx", ".heic", ".png", ".jpg",
    ".jpeg", ".gif", ".zip", ".gz", ".tar", ".db", ".sqlite", ".sqlite3",
    ".woff", ".woff2", ".ttf", ".ico", ".mp4", ".mov", ".mp3", ".m4a",
}
BUSINESS_BINARY_EXT = {".pdf", ".xlsx", ".xls", ".docx", ".doc", ".heic"}

# No aplicar reglas de "asignación genérica" a estos archivos (son plantillas/este script).
GENERIC_SKIP_FILES = {".env.example", "security_scan.py"}

# (nombre, regex, severidad)
SECRET_PATTERNS = [
    ("Llave privada (PEM)", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "CRITICAL"),
    ("Token Shopify", re.compile(r"shpat_[0-9A-Fa-f]{20,}"), "CRITICAL"),
    ("Token Meta/Facebook", re.compile(r"EAA[0-9A-Za-z]{40,}"), "CRITICAL"),
    ("Google API key", re.compile(r"AIza[0-9A-Za-z_\-]{35}"), "CRITICAL"),
    ("AWS access key", re.compile(r"AKIA[0-9A-Z]{16}"), "CRITICAL"),
    ("Token Slack", re.compile(r"xox[baprs]-[0-9A-Za-z-]{10,}"), "CRITICAL"),
    ("API key de Anthropic", re.compile(r"sk-ant-[0-9A-Za-z_\-]{20,}"), "CRITICAL"),
    ("API key de OpenAI", re.compile(r"sk-(?!ant-)(?:proj-)?[0-9A-Za-z_\-]{32,}"), "CRITICAL"),
    ("Token de GitHub", re.compile(r"gh[pousr]_[0-9A-Za-z]{36,}"), "CRITICAL"),
    ("JWT (posible token de API/CRM)", re.compile(r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{6,}"), "HIGH"),
]

GENERIC_ASSIGN = re.compile(
    r"""(?i)\b(api[_-]?key|secret|access[_-]?token|client[_-]?secret|
        password|passwd|pwd|token|private[_-]?key)\b\s*[:=]\s*["']([^"']{8,})["']""",
    re.VERBOSE,
)

PLACEHOLDER_HINTS = (
    "xxx", "tu_", "tu-", "your_", "your-", "example", "placeholder", "redact",
    "changeme", "change-me", "dummy", "fake", "sample", "<", "...", "aqui", "aquí",
    "id_de_la", "tu token", "tu password",
)

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
CEDULA_RE = re.compile(r"(?<!\d)[1-9]-?\d{4}-?\d{4}(?!\d)")


def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    if len(set(v)) <= 3:
        return True
    return any(h in v for h in PLACEHOLDER_HINTS)


def redact(s: str) -> str:
    s = s.strip()
    if len(s) <= 10:
        return s[:2] + "…"
    return f"{s[:6]}…{s[-2:]}"


def iter_files(root: str, include_heavy: bool):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in dirnames
            if d not in SKIP_DIRS and (include_heavy or d not in HEAVY_DIRS)
        ]
        for fn in filenames:
            yield os.path.join(dirpath, fn)


def scan(root: str, include_heavy: bool = False, check_pii: bool = False) -> list[dict]:
    findings: list[dict] = []
    root = os.path.abspath(root)
    for path in iter_files(root, include_heavy):
        rel = os.path.relpath(path, root)
        base = os.path.basename(path)
        ext = os.path.splitext(base)[1].lower()

        # 1) Archivos secretos por nombre
        if base in SENSITIVE_FILENAMES or base.endswith(SENSITIVE_SUFFIXES):
            findings.append({
                "severity": "CRITICAL", "file": rel, "line": 0,
                "type": "Archivo de secretos",
                "detail": f"'{base}' contiene credenciales — NUNCA compartir/versionar.",
            })
            continue  # no dumpear su contenido

        # 2) Binarios / ofimática: no escanear contenido
        if ext in BINARY_EXT:
            if ext in BUSINESS_BINARY_EXT:
                findings.append({
                    "severity": "INFO", "file": rel, "line": 0,
                    "type": "Dato de negocio (binario)",
                    "detail": "Documento del negocio — no incluir en material a compartir.",
                })
            continue

        # 3) Texto: escanear línea por línea
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as fh:
                lines = fh.readlines()
        except (OSError, ValueError):
            continue

        emails = 0
        cedulas = 0
        for i, line in enumerate(lines, 1):
            for name, rx, sev in SECRET_PATTERNS:
                m = rx.search(line)
                if m:
                    findings.append({
                        "severity": sev, "file": rel, "line": i, "type": name,
                        "detail": f"coincidencia: {redact(m.group(0))}",
                    })
            if base not in GENERIC_SKIP_FILES:
                gm = GENERIC_ASSIGN.search(line)
                if gm and not is_placeholder(gm.group(2)):
                    findings.append({
                        "severity": "HIGH", "file": rel, "line": i,
                        "type": f"Asignación de secreto ({gm.group(1)})",
                        "detail": f"valor: {redact(gm.group(2))}",
                    })
            if check_pii:
                emails += len(EMAIL_RE.findall(line))
                cedulas += len(CEDULA_RE.findall(line))

        if check_pii and (emails or cedulas):
            bits = []
            if emails:
                bits.append(f"{emails} email(s)")
            if cedulas:
                bits.append(f"{cedulas} posible(s) cédula(s)")
            findings.append({
                "severity": "INFO", "file": rel, "line": 0, "type": "PII",
                "detail": "contiene " + ", ".join(bits),
            })
    return findings


ORDER = {"CRITICAL": 0, "HIGH": 1, "INFO": 2}
ICON = {"CRITICAL": "🔴", "HIGH": "🟠", "INFO": "🔵"}


def print_report(findings: list[dict], root: str) -> None:
    findings.sort(key=lambda f: (ORDER.get(f["severity"], 9), f["file"], f["line"]))
    crit = sum(1 for f in findings if f["severity"] == "CRITICAL")
    high = sum(1 for f in findings if f["severity"] == "HIGH")
    info = sum(1 for f in findings if f["severity"] == "INFO")

    print(f"\n🔍 Escaneo de seguridad — {root}")
    print("=" * 64)
    if not findings:
        print("✅ Sin hallazgos. Nada evidente que filtre secretos.")
    for f in findings:
        loc = f["file"] + (f":{f['line']}" if f["line"] else "")
        print(f"{ICON.get(f['severity'], '•')} {f['severity']:<8} {f['type']}")
        print(f"     {loc}")
        print(f"     {f['detail']}")
    print("=" * 64)
    print(f"Resumen: 🔴 {crit} críticos · 🟠 {high} altos · 🔵 {info} informativos")
    if crit:
        print("⛔ NO compartas esta carpeta tal cual: hay secretos expuestos.")
    elif high:
        print("⚠️  Revisa los 'altos' antes de compartir.")
    else:
        print("✅ Sin críticos ni altos.")


def main() -> int:
    ap = argparse.ArgumentParser(description="Escáner de secretos/PII antes de compartir.")
    ap.add_argument("path", nargs="?", default=PROJECT_ROOT, help="carpeta a escanear")
    ap.add_argument("--include-tmp", action="store_true", help="incluir .tmp/ y data/")
    ap.add_argument("--pii", action="store_true", help="además buscar emails/cédulas")
    ap.add_argument("--json", action="store_true", help="salida JSON")
    args = ap.parse_args()

    findings = scan(args.path, include_heavy=args.include_tmp, check_pii=args.pii)

    if args.json:
        print(json.dumps({"root": os.path.abspath(args.path), "findings": findings}, ensure_ascii=False, indent=2))
    else:
        print_report(findings, os.path.abspath(args.path))

    if any(f["severity"] == "CRITICAL" for f in findings):
        return 2
    if any(f["severity"] == "HIGH" for f in findings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
api_client.py — Cliente REST generico y reutilizable para el framework WAT.

Destilado del patron de un cliente de API tipo Graph: maneja Authorization
Bearer, timeouts, reintentos con backoff ante 429/5xx y paginacion por cursor.
NO contiene logica de negocio: es la base para construir integraciones concretas
(plataforma de ads, CRM, e-commerce, ERP, banco, etc.).

Usage:
    python tools/api_client.py --path /me
    python tools/api_client.py --path /users --paginate

Variables de entorno (opcionales para la demo):
    API_BASE_URL   base de la API, ej. https://api.ejemplo.com/v1
    API_KEY        token Bearer (si la API lo requiere)
"""
import argparse
import json
import time

import requests

from config import get_env

TIMEOUT = 60  # segundos


class ApiError(Exception):
    """Error de API que conserva el status HTTP y el payload de la respuesta."""

    def __init__(self, message, status=None, payload=None):
        super().__init__(message)
        self.status = status
        self.payload = payload


def _base_url():
    base = get_env("API_BASE_URL")
    if not base:
        raise ApiError("API_BASE_URL no esta definida en el entorno (.env).")
    return base.rstrip("/")


def _headers():
    headers = {"Accept": "application/json"}
    api_key = get_env("API_KEY")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    return headers


def _build_url(path):
    # Si `path` ya es una URL completa (ej. un cursor de paginacion), usarla tal cual.
    if path.startswith("http://") or path.startswith("https://"):
        return path
    return f"{_base_url()}/{path.lstrip('/')}"


def _backoff(attempt):
    # Espera creciente con techo: 1s, 2s, 4s, 8s, ... (max 30s).
    return min(2 ** (attempt - 1), 30)


def _retry_after(resp):
    # Respeta el header Retry-After si la API lo envia (en segundos).
    value = resp.headers.get("Retry-After")
    if value is None:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def _safe_json(resp):
    try:
        return resp.json()
    except ValueError:
        return {"raw": resp.text}


def _request(method, path, params=None, data=None, retries=3):
    url = _build_url(path)
    attempt = 0
    while True:
        attempt += 1
        try:
            resp = requests.request(
                method,
                url,
                params=params,
                json=data,
                headers=_headers(),
                timeout=TIMEOUT,
            )
        except requests.RequestException as exc:
            # Error de red (timeout, DNS, conexion): reintentar con backoff.
            if attempt <= retries:
                time.sleep(_backoff(attempt))
                continue
            raise ApiError(f"Fallo de red tras {retries} reintentos: {exc}")

        # Reintento ante rate limit (429) o errores de servidor (5xx).
        if resp.status_code == 429 or 500 <= resp.status_code < 600:
            if attempt <= retries:
                wait = _retry_after(resp) or _backoff(attempt)
                time.sleep(wait)
                continue

        if not resp.ok:
            raise ApiError(
                f"HTTP {resp.status_code} en {method} {url}",
                status=resp.status_code,
                payload=_safe_json(resp),
            )

        return _safe_json(resp)


def get(path, params=None, retries=3):
    """GET a `path`. Devuelve el JSON parseado. Reintenta ante 429/5xx."""
    return _request("GET", path, params=params, retries=retries)


def post(path, data=None, retries=3):
    """POST a `path` con cuerpo JSON `data`. Devuelve el JSON. Reintenta ante 429/5xx."""
    return _request("POST", path, data=data, retries=retries)


def _extract_next(result):
    # Formato 1: campo "next" con una URL completa.
    nxt = result.get("next")
    if nxt:
        return nxt
    # Formato 2: {"paging": {"next": "..."}} (estilo Graph API).
    paging = result.get("paging")
    if isinstance(paging, dict):
        return paging.get("next")
    return None


def paginate(path, params=None, max_pages=1000):
    """
    Sigue el cursor de paginacion y acumula todos los items del campo "data".

    Soporta dos formatos comunes de cursor:
      - {"data": [...], "next": "https://.../pagina2"}
      - {"data": [...], "paging": {"next": "https://.../pagina2"}}
    """
    items = []
    next_path = path
    next_params = params
    pages = 0

    while next_path and pages < max_pages:
        result = get(next_path, params=next_params)
        pages += 1

        if isinstance(result, dict):
            data = result.get("data", [])
            if isinstance(data, list):
                items.extend(data)
            else:
                items.append(data)
            next_path = _extract_next(result)
        else:
            # Respuesta que no es un dict: la agregamos y cortamos.
            items.append(result)
            next_path = None

        # Los params ya viajan dentro de la URL del cursor "next"; no repetir.
        next_params = None

    return items


def main():
    parser = argparse.ArgumentParser(description="Cliente REST generico WAT (demo).")
    parser.add_argument("--path", default="/", help="Ruta o endpoint a consultar.")
    parser.add_argument("--paginate", action="store_true", help="Seguir la paginacion y acumular 'data'.")
    args = parser.parse_args()

    if not get_env("API_BASE_URL"):
        print("API_BASE_URL no esta seteada. Ejemplo de uso:")
        print("  export API_BASE_URL=https://api.ejemplo.com/v1")
        print("  export API_KEY=tu_token   # opcional")
        print("  python tools/api_client.py --path /me")
        print("  python tools/api_client.py --path /users --paginate")
        return

    try:
        if args.paginate:
            result = paginate(args.path)
            print(f"✓ {len(result)} items acumulados desde {args.path}")
        else:
            result = get(args.path)
            print(f"✓ respuesta de {args.path}:")
        print(json.dumps(result, ensure_ascii=False, indent=2)[:2000])
    except ApiError as exc:
        print(f"✗ ApiError: {exc}")
        if exc.status is not None:
            print(f"  status: {exc.status}")
        if exc.payload is not None:
            print(f"  payload: {json.dumps(exc.payload, ensure_ascii=False)[:500]}")


if __name__ == "__main__":
    main()

"""
config.py — Modulo central de configuracion del framework WAT.

Carga las variables de entorno desde .env (si existe) y resuelve las rutas
base del repo: WAT_ROOT, VAULT_ROOT y TMP_DIR. Todos los tools importan desde
aqui para leer credenciales y rutas de forma consistente, sin hardcodear nada.
"""
import os
from pathlib import Path

# Cargar .env de forma segura: si python-dotenv no esta instalado o no hay
# archivo .env, NO fallamos (los tools deben poder correr igual con las env
# vars del sistema).
try:
    from dotenv import load_dotenv

    # El .env vive en la raiz del repo (el padre de tools/).
    _ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
    if _ENV_PATH.exists():
        load_dotenv(_ENV_PATH)
    else:
        # Intento suave: cargar un .env del directorio actual si existiera.
        load_dotenv()
except Exception:
    # Sin dotenv o sin .env seguimos adelante con el entorno del sistema.
    pass


def get_env(name, default=None):
    """Devuelve la variable de entorno `name`, o `default` si no existe o esta vacia."""
    value = os.environ.get(name)
    if value is None or value == "":
        return default
    return value


# WAT_ROOT: por defecto la carpeta raiz del repo (el padre de tools/).
_DEFAULT_WAT_ROOT = Path(__file__).resolve().parent.parent
WAT_ROOT = Path(get_env("WAT_ROOT", str(_DEFAULT_WAT_ROOT)))

# VAULT_ROOT: por defecto $WAT_ROOT/vault-template, o la env var si se definio.
VAULT_ROOT = Path(get_env("VAULT_ROOT", str(WAT_ROOT / "vault-template")))

# TMP_DIR: $WAT_ROOT/.tmp para archivos intermedios (JSON de salida de tools).
TMP_DIR = WAT_ROOT / ".tmp"
os.makedirs(TMP_DIR, exist_ok=True)


def ensure_tmp():
    """Garantiza que TMP_DIR exista y devuelve su ruta (Path)."""
    os.makedirs(TMP_DIR, exist_ok=True)
    return TMP_DIR

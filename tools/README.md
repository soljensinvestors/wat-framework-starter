# Tools — La capa de ejecucion

En el framework **WAT** (Workflows, Agents, Tools), los **tools** son la capa de
EJECUCION: scripts Python deterministicos que hacen el trabajo real (llamadas a
APIs, transformaciones de datos, archivos, PDFs). El agente (Claude) razona y
orquesta; los tools ejecutan de forma confiable, repetible y testeable.

> Por que importa: si cada paso de un proceso es 90% preciso, 5 pasos encadenados
> dan `0.9^5 ~ 59%`. Por eso la ejecucion exacta se delega a scripts, no al modelo.

## La Regla de Oro: buscar antes de crear

Antes de escribir un tool nuevo, **revisa esta carpeta**. Reutilizar es mejor que
reinventar. La mayoria de las tareas se resuelven combinando los tools que ya existen.

## Convenciones de un tool WAT

Todo tool en esta carpeta sigue el mismo patron para que sea predecible:

1. **Shebang + docstring** con un bloque `Usage:` que muestra como se corre.
2. **argparse** para los argumentos (nada de `input()` interactivo).
3. **Config centralizada**: carga `.env` via `tools/config.py`. Las credenciales
   se leen de variables de entorno, **nunca** hardcodeadas.
4. **Salida JSON a `.tmp/`**: los resultados intermedios se guardan en
   `$WAT_ROOT/.tmp/` para que otro tool los consuma.
5. **Resumen legible** en stdout (con un `✓` cuando termina bien).
6. **`--dry-run` cuando el tool escribe o publica**: por defecto no toca nada
   destructivo; requiere confirmacion explicita para escribir.
7. **Comentarios en espanol** y codigo que corre en **Python 3.9+**.
8. **Codigos de salida claros**: `0` = ok, distinto de `0` = error.

## Tools incluidos

| Tool | Proposito |
| --- | --- |
| `config.py` | Modulo central: carga `.env` y resuelve `WAT_ROOT`, `VAULT_ROOT`, `TMP_DIR`. Todos importan de aqui. |
| `hello_tool.py` | Verificador de entorno. Primer comando del quickstart: confirma que todo carga y escribe en `.tmp/`. |
| `api_client.py` | Cliente REST generico: Bearer auth, timeouts, reintentos con backoff (429/5xx) y paginacion por cursor. |
| `write_vault_note.py` | Convierte el JSON de un tool en una nota de Obsidian con frontmatter (plantillas: `snapshot`, `report`, `json`). |
| `md_to_pdf.py` | Convierte Markdown a PDF (Chrome headless) o HTML como fallback; inserta un logo opcional. |
| `security_scan.py` | Escaner de secretos antes de compartir una carpeta: archivos de credenciales, llaves incrustadas (Anthropic, OpenAI, Meta, Shopify, Google, GitHub...) y, con `--pii`, correos e identificaciones. Muestra todo redactado. Sale con `2` si hay criticos. Solo stdlib. |
| `orbita/` | **Órbita**: isla en el notch del Mac que muestra el uso de Claude Code en vivo (app Swift + mod de Claude Code). Se instala con `orbita/install.sh`. Ver [docs/ORBITA.md](../docs/ORBITA.md). |

## Como correr un tool

```bash
# 1) Instalar dependencias
pip install -r requirements.txt

# 2) Verificar el entorno
python tools/hello_tool.py --name "tu nombre"

# 3) Ver el resultado
cat .tmp/hello.json
```

Dependencias minimas por tool: `python-dotenv` (config y hello), `requests`
(api_client), `markdown` (md_to_pdf).

## Loop de auto-mejora

Cada falla es una oportunidad de robustecer el sistema:

1. Identificar que se rompio (lee el error completo).
2. Arreglar el tool.
3. Verificar que el arreglo funciona.
4. Actualizar el workflow que lo usa.
5. Documentar la solucion para que no vuelva a pasar.

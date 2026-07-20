# Reporte desde una API → Nota en el Vault

## Objetivo

Extraer datos de una API externa, analizarlos contra unos benchmarks de referencia y dejar un reporte legible como nota en el vault (el "segundo cerebro"). Es el patrón base de "traer datos de afuera y convertirlos en una decisión".

## Inputs requeridos

| Input | Descripción | Ejemplo / Placeholder |
|-------|-------------|-----------------------|
| `endpoint` | Recurso de la API a consultar | `[/tu-endpoint]` |
| `rango de fechas` | Periodo a analizar | `[2026-01-01..2026-01-31]` |
| `título del reporte` | Nombre de la nota que se creará | `[Reporte mensual de tu métrica]` |

## Prerrequisitos / Permisos

- Variables en `.env`: `API_BASE_URL`, `API_KEY` (las carga `tools/config.py`; nunca se escriben en el texto).
- Rutas del sistema definidas en `.env`: `WAT_ROOT`, `VAULT_ROOT`.
- Tools que deben existir en `tools/`: `tools/api_client.py`, `tools/write_vault_note.py`.

## Secuencia de ejecución

1. **Extraer los datos** — `python3 tools/api_client.py --endpoint [/tu-endpoint] --since [fecha] --until [fecha]`
   - Llama a la API usando `API_BASE_URL` + `API_KEY` desde `.env`.
   - Escribe el resultado crudo en `$WAT_ROOT/.tmp/api_raw.json` e imprime un resumen legible.
   - `api_client.py` ya trae **backoff automático** ante rate limit, así que no hace falta reintentar a mano.

2. **Analizar los datos** — el agente lee `$WAT_ROOT/.tmp/api_raw.json` y responde el framework de análisis (abajo), comparando cada métrica contra la tabla de benchmarks.

3. **Redactar la nota (vista previa)** — `python3 tools/write_vault_note.py --template report --title "[título del reporte]" --dry-run`
   - Muestra exactamente qué se escribiría, **sin** tocar el vault.
   - Revisar el contenido y el destino antes de confirmar.

4. **Escribir la nota** — `python3 tools/write_vault_note.py --template report --title "[título del reporte]" --commit`
   - Crea la nota en `$VAULT_ROOT/00 Dashboard/` (o la carpeta que indique la plantilla `report`).

> **Regla de write-back del vault:** proponé el contenido, mostralo con `--dry-run`, esperá el OK humano, y recién entonces corré `--commit`.

## Framework de análisis (4 preguntas)

Antes de escribir el reporte, el agente responde:

1. **¿Cuál es el número principal y cómo se compara con su benchmark?** (¿verde, amarillo o rojo?)
2. **¿Qué cambió respecto al periodo anterior?** (tendencia: sube, baja, estable)
3. **¿Cuál es la causa más probable del cambio?** (hipótesis, no certeza)
4. **¿Cuál es la única acción recomendada para la próxima semana?** (una sola, priorizada)

### Tabla de benchmarks (ejemplo genérico)

> Valores de referencia **de ejemplo**. Reemplazalos por los de [tu producto] / [tu país] / [tu meta].

| Métrica | Rojo (mal) | Amarillo (revisar) | Verde (bien) |
|---------|-----------|--------------------|--------------|
| Tasa de conversión | `< 1.5%` | `1.5% – 3%` | `> 3%` |
| Costo por resultado | `> [tu umbral alto]` | `[rango medio]` | `< [tu umbral bajo]` |
| Tasa de respuesta | `< 20%` | `20% – 40%` | `> 40%` |
| Retención a 30 días | `< 25%` | `25% – 45%` | `> 45%` |

## Salvaguardas

- El paso de escritura corre primero en **`--dry-run`** (por defecto) y solo escribe con **`--commit`** explícito.
- La extracción es de **solo lectura**: no modifica la fuente.
- Los archivos de `$WAT_ROOT/.tmp/` son disponibles y se regeneran; el deliverable real vive en el vault.

## Outputs

- Intermedio: `$WAT_ROOT/.tmp/api_raw.json` (datos crudos, regenerable).
- Deliverable: una nota nueva en `$VAULT_ROOT/...` con el análisis, la comparación contra benchmarks y la acción recomendada.

## Errores conocidos y soluciones

| Error | Causa probable | Solución / Acción |
|-------|----------------|-------------------|
| `429 Too Many Requests` (rate limit) | Demasiadas llamadas seguidas a la API | `api_client.py` aplica **backoff automático** y reintenta; si persiste, esperar y bajar la frecuencia de corridas |
| `401 Unauthorized` / token inválido | `API_KEY` vencido o mal cargado | Regenerar el token en el proveedor y actualizar `API_KEY` en `.env`; no hardcodear el valor |
| `.tmp/api_raw.json` vacío | El endpoint devolvió 0 registros para el rango | Verificar el rango de fechas y el `endpoint`; confirmar que hay datos en ese periodo |
| La nota no aparece en el vault | Se corrió solo con `--dry-run` | Volver a correr con `--commit` tras aprobar la vista previa |

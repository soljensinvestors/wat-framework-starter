# [Nombre del Workflow]

<!--
  PLANTILLA DE WORKFLOW (SOP) — framework WAT.
  Copiá este archivo con un nombre descriptivo (ej: workflows/reporte_ventas_semanal.md)
  y rellená cada sección. Borrá los comentarios guía cuando termines.
  Reglas: rutas como $WAT_ROOT/... y $VAULT_ROOT/... (nunca rutas absolutas de tu máquina).
  Credenciales SIEMPRE desde .env, nunca escritas en el texto.
-->

## Objetivo

<!-- Una o dos frases: qué logra este workflow y por qué existe. -->
[Describe en lenguaje plano qué resultado produce este SOP.]

## Inputs requeridos

<!-- Qué datos o parámetros hacen falta antes de arrancar. Marcá cuáles son obligatorios. -->

| Input | Descripción | Ejemplo / Placeholder |
|-------|-------------|-----------------------|
| `[parametro_1]` | [para qué sirve] | `[tu valor]` |
| `[parametro_2]` | [para qué sirve] | `[tu valor]` |

## Prerrequisitos / Permisos

<!-- Accesos, tokens, credenciales y variables de .env que deben existir. Omití esta sección si no aplica. -->

- Variables en `.env`: `[VARIABLE_1]`, `[VARIABLE_2]`
- Permisos / scopes necesarios: `[ej: lectura de la hoja X]`
- Tools que deben existir en `tools/`: `[ej: tools/api_client.py]`

## Secuencia de ejecución

<!--
  Pasos numerados. Cada paso dice qué tool corre y con qué argumentos.
  Recordá la Regla de Oro: revisá tools/ antes de crear algo nuevo.
-->

1. **[Nombre del paso]** — `python3 tools/[tool].py --[flag] [valor]`
   - Qué hace: [explicación breve].
   - Salida intermedia: `$WAT_ROOT/.tmp/[archivo].json`
2. **[Nombre del paso]** — [análisis o transformación que hace el agente].
3. **[Nombre del paso]** — `python3 tools/[tool].py --dry-run`
   - Revisar la vista previa antes de confirmar.
4. **[Nombre del paso]** — `python3 tools/[tool].py --commit`

## Salvaguardas

<!-- Obligatorio SI el workflow escribe o publica algo. Si es solo lectura, indicá "Solo lectura, sin efectos secundarios". -->

- **`--dry-run` por defecto:** el tool muestra qué haría sin ejecutarlo.
- **`--commit` explícito:** nada se escribe/publica sin este flag.
- **`--max-per-run N`:** límite de acciones por corrida para contener errores.
- **Idempotencia:** [cómo se evita duplicar; ej: se marca cada ítem como procesado con su id y no se reprocesa].
- **Detención automática:** ante error de permiso/token/spam, el tool se detiene y no continúa.

## Outputs

<!-- Qué produce y dónde queda. -->

- Archivo intermedio: `$WAT_ROOT/.tmp/[archivo].json` (disponible, se regenera).
- Deliverable final: `[nota en $VAULT_ROOT/... | fila en la hoja X | PDF | etc.]`

## Errores conocidos y soluciones

<!-- Esta tabla crece con el uso. Cada falla nueva = una fila nueva (loop de auto-mejora). -->

| Error | Causa probable | Solución / Acción |
|-------|----------------|-------------------|
| `[mensaje o síntoma]` | `[por qué pasa]` | `[qué hacer para recuperarse]` |

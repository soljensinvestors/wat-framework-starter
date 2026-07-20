# Cola de aprobación (Human-in-the-loop)

## Objetivo

Publicar respuestas o acciones (mensajes, comentarios, correos, cambios) de forma **segura**, poniendo una **compuerta de aprobación humana** entre el borrador generado por Claude y el mundo real. Nada sale automáticamente: un humano revisa y aprueba explícitamente antes de que se publique.

Este es el patrón a usar siempre que una acción sea **irreversible o de cara al público**.

## Inputs requeridos

| Input | Descripción | Ejemplo / Placeholder |
|-------|-------------|-----------------------|
| `fuente de ítems` | De dónde salen las cosas a responder/publicar | `[bandeja, lista, export CSV]` |
| `plantilla / tono` | Guía para redactar los borradores | `[tu tono de marca]` |
| `límite por corrida` | Cuántas acciones máximo publicar por ejecución | `[N, ej: 5]` |

## Prerrequisitos / Permisos

- Variables en `.env` según el canal de publicación (ej: `REVIEW_QUEUE_SHEET_ID` para la cola; el token/scope del canal donde se publica).
- La cola de revisión existe: una Google Sheet o un CSV con las columnas `id`, `borrador`, `APROBAR`, `estado`, `enviado_id`.
- Permiso/scope de escritura en el canal donde se van a publicar las acciones.

## Secuencia de ejecución

1. **Generar borradores** — `python3 tools/[generar_borradores].py --out $WAT_ROOT/.tmp/drafts.json`
   - Claude redacta cada borrador según la plantilla/tono. Queda en `$WAT_ROOT/.tmp/` (nada se publica todavía).

2. **Subir a la cola de revisión** — `python3 tools/[subir_cola].py --from $WAT_ROOT/.tmp/drafts.json`
   - Escribe una fila por ítem en la Google Sheet (o CSV), con `APROBAR = FALSE` y `estado = pendiente`.

3. **Revisión humana (paso manual)** — la persona lee cada borrador y marca `APROBAR = TRUE` solo en los que aprueba. Puede editar el texto del borrador antes de aprobar.

4. **Bajar los aprobados** — `python3 tools/[bajar_aprobados].py --out $WAT_ROOT/.tmp/approved.json`
   - Trae únicamente las filas con `APROBAR = TRUE` y `estado = pendiente`.

5. **Publicar en DRY-RUN** — `python3 tools/[publicar].py --from $WAT_ROOT/.tmp/approved.json --dry-run`
   - Muestra exactamente qué se publicaría y a dónde, **sin** enviar nada. Última verificación.

6. **Publicar de verdad** — `python3 tools/[publicar].py --from $WAT_ROOT/.tmp/approved.json --commit --max-per-run [N]`
   - Publica solo con `--commit`, respetando el tope `--max-per-run`.
   - **Escalado por días:** empezá con `--max-per-run` bajo (ej: 5) el día 1, y subí el tope día a día conforme confirmes que todo sale bien. Así un error de plantilla no se multiplica por cientos.

## Salvaguardas

- **`--dry-run` por defecto:** el tool de publicación no envía nada salvo que reciba `--commit`.
- **`--commit` explícito:** la publicación real exige el flag a propósito.
- **`--max-per-run N`:** tope duro de acciones por corrida; escalá el número por días.
- **Pausas entre envíos:** el tool espera unos segundos entre acciones para no gatillar filtros de rate limit / spam.
- **Idempotencia:** al publicar cada ítem, el tool marca su fila como `estado = enviado` y guarda el `enviado_id`. Si se vuelve a correr, **salta** los ya enviados: nunca se reenvía lo mismo.
- **Detención automática:** ante un error de **permiso/scope**, **token expirado** o **bloqueo por spam**, el tool se **detiene de inmediato** y no procesa el resto de la tanda (para no quemar la cuenta ni duplicar fallos).

## Outputs

- Intermedios en `$WAT_ROOT/.tmp/`: `drafts.json`, `approved.json` (regenerables).
- Cola de revisión (Google Sheet / CSV) con el rastro de auditoría: `estado` y `enviado_id` por fila.
- Acciones publicadas en el canal correspondiente, solo las aprobadas.

## Errores conocidos y soluciones

| Error | Causa probable | Acción |
|-------|----------------|--------|
| Token expirado / `401` | Credencial del canal vencida | El tool se **detiene**; regenerar el token y actualizarlo en `.env`; reanudar (los ya enviados se saltan por idempotencia) |
| Permiso / scope faltante | La credencial no tiene el scope de escritura del canal | El tool se **detiene**; habilitar el scope correcto y volver a correr |
| Rate limit (`429`) | Se publicó muy rápido | Respetar las pausas entre envíos y bajar `--max-per-run`; reintentar más tarde |
| Acción bloqueada por spam | El canal marcó el envío como sospechoso | El tool se **detiene**; revisar contenido/frecuencia, espaciar más los envíos y reducir el volumen por corrida |
| Se publicó un ítem duplicado | Se corrió sin respetar el rastro de `enviado_id` | Confirmar que el tool lee `estado`/`enviado_id` antes de enviar; los marcados como `enviado` nunca se reprocesan |

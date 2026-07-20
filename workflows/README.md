# Workflows — Los SOPs del framework WAT

Esta carpeta contiene los **Workflows**: los procedimientos operativos estándar (SOPs) escritos en markdown. Son la **capa 1** del framework WAT.

## ¿Qué es un Workflow en WAT?

Un workflow es una receta en lenguaje plano que le dice al agente **QUÉ** hacer, en qué orden, con qué herramientas y cómo manejar los errores. No contiene código: describe el proceso igual que si le explicaras la tarea a alguien nuevo en tu equipo.

Recordá la separación de responsabilidades del framework:

- **Workflows (esta carpeta)** = el QUÉ hacer (SOPs en markdown).
- **Agents (`agents/`)** = el CRITERIO (Claude razona y orquesta).
- **Tools (`tools/`)** = la EJECUCIÓN confiable (scripts de Python deterministicos).

### ¿Por qué separar el QUÉ de la EJECUCIÓN?

Porque la precisión se degrada al encadenar pasos. Si cada paso de un proceso es 90% preciso, cinco pasos encadenados dan `0.9^5 ≈ 59%` de éxito. Por eso los pasos exactos y repetibles se delegan a scripts de Python (deterministicos, testeables), y el agente se queda con lo que hace bien: leer el SOP, decidir, orquestar y recuperarse de errores.

## Secciones obligatorias de un SOP

Todo workflow en esta carpeta debe tener estas secciones, en este orden:

1. **Objetivo** — qué logra este workflow en una o dos frases.
2. **Inputs requeridos** — qué datos o parámetros necesita antes de arrancar.
3. **Prerrequisitos / Permisos** — accesos, variables de `.env`, tokens o credenciales necesarias (si aplica).
4. **Secuencia de ejecución** — pasos numerados, cada uno indicando qué tool se corre y con qué argumentos.
5. **Salvaguardas** — si el workflow escribe o publica: `--dry-run` por defecto, `--commit` explícito, `--max-per-run`, e idempotencia.
6. **Outputs** — qué se produce y dónde queda (archivo en `.tmp/`, nota en el vault, fila en una hoja, etc.).
7. **Errores conocidos y soluciones** — una tabla con el error, su causa y la acción de recuperación.

Para arrancar uno nuevo, copiá `_TEMPLATE_workflow.md` y rellená cada sección.

## Los workflows evolucionan con el aprendizaje

Un SOP no es un documento muerto. Es memoria operativa que mejora con cada uso. Cada vez que algo falla, se aplica el **loop de auto-mejora**:

1. Identificar qué se rompió.
2. Arreglar el tool.
3. Verificar que el arreglo funciona.
4. **Actualizar este workflow** con el nuevo enfoque (nueva fila en "Errores conocidos", nuevo paso, nueva salvaguarda).
5. Seguir con un sistema más robusto.

Así, un rate limit que te frenó una vez queda documentado para siempre: la próxima persona (o la próxima sesión de Claude) ya no tropieza con la misma piedra.

> **Regla de Oro:** antes de crear un tool nuevo para un paso, revisá si ya existe en `tools/`. Reutilizar gana a reinventar.

## Ejemplos incluidos

- **`example_api_report.md`** — extraer datos de una API, analizarlos y dejar un reporte en el vault.
- **`example_approval_queue.md`** — patrón *human-in-the-loop*: publicar acciones de forma segura con una compuerta de aprobación humana.
- **`_TEMPLATE_workflow.md`** — esqueleto en blanco para tu próximo SOP.

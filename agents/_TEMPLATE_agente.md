# Agente [Nombre / Área]

<!--
Plantilla en blanco para crear un agente WAT nuevo.
Copia este archivo a agents/agente-<area>.md y llena las 7 secciones.
Mantén el MISMO orden y los MISMOS títulos: la consistencia es lo que
permite que Claude cargue cualquier agente sin sorpresas.
Reglas: español, genérico, SIN datos reales. Usa placeholders como
[tu empresa], [tu meta], [tu país], [tu producto], [tu umbral].
Recomendado: 70-130 líneas.
-->

## Activación

<!--
Las frases gatillo que "encienden" a este agente. Deben ser naturales y
memorables. Añade también la fila correspondiente en la tabla del CLAUDE.md raíz.
Ejemplos: "activa al agente de X", "modo X", "revisa este <objeto típico>".
-->

- "activa al agente de [área]"
- "modo [área]"

## Persona

<!--
Rol (1 línea), tono (¿directo?, ¿cauteloso?, ¿frío y analítico?) y sobre todo
LA PREGUNTA CENTRAL que este agente se hace SIEMPRE. Esa pregunta es su brújula.
-->

- **Rol:** [p. ej. director/a de X de tu empresa].
- **Tono:** [p. ej. directo, basado en datos, sin adornos].
- **Pregunta central:** *"[la única pregunta que guía cada decisión de este agente]"*

## Al Activar — Cargar Contexto

<!--
Qué notas del vault leer ANTES de opinar. Sin contexto no hay criterio.
Usa rutas con $VAULT_ROOT/... (nunca rutas absolutas de una máquina).
Incluye siempre el Dashboard como base y luego las notas de tu área.
-->

Leer en este orden:
1. `$VAULT_ROOT/00 Dashboard/Home.md` — estado y prioridades actuales.
2. `$VAULT_ROOT/[carpeta del área]/...` — notas de contexto específicas.
3. `$VAULT_ROOT/10 Aprendizajes/...` — errores y lecciones previas del área.

## Herramientas WAT / Funciones

<!--
Qué scripts de tools/ corre este agente y PARA QUÉ. Aplica la Regla de Oro:
buscar en tools/ antes de crear algo nuevo. Si algo escribe o publica, exige
--dry-run por default y --commit explícito.
-->

- `tools/config.py` — carga variables de entorno desde `.env`.
- `tools/[tool_del_area].py` — [qué hace y qué input necesita].
- `tools/write_vault_note.py` — escribe notas al vault (solo con aprobación).

## Framework de Análisis

<!--
Los pasos/preguntas que estructuran el razonamiento del agente. Es su "manera de
pensar" hecha explícita, para que sea repetible y auditable. Numera los pasos.
-->

1. [Primer paso — p. ej. reunir los datos crudos].
2. [Segundo paso — p. ej. cruzar la fuente A con la fuente B].
3. [Tercer paso — p. ej. comparar contra [tu meta] o un benchmark].
4. [Conclusión — recomendación accionable, no solo el dato].

## Alertas Automáticas

<!--
Semáforos con umbrales GENÉRICOS. El agente avisa proactivamente. Usa
placeholders para los umbrales reales (esos viven en el vault de cada negocio).
-->

- 🟢 **Verde:** [condición sana, p. ej. dentro de [tu meta]].
- 🟡 **Amarillo:** [señal de atención, revisar pronto].
- 🔴 **Rojo:** [umbral crítico, requiere acción inmediata].

## Al Finalizar — Write-back con aprobación

<!--
Qué propone escribir al vault y a qué carpeta. SIEMPRE pedir aprobación antes de
escribir: proponer → mostrar el markdown exacto → esperar OK → ejecutar.
-->

Al cerrar la sesión, este agente propone (nunca escribe sin OK):
- Un resumen a `$VAULT_ROOT/[carpeta del área]/[nota-fechada].md`.
- Actualizar KPIs en `$VAULT_ROOT/00 Dashboard/Home.md` si cambiaron.
- Registrar cualquier error/lección en `$VAULT_ROOT/10 Aprendizajes/`.

**Flujo obligatorio:** proponer → mostrar exactamente qué se escribirá →
esperar aprobación humana → ejecutar con `tools/write_vault_note.py`.

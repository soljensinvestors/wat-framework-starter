# Agentes (la capa de CRITERIO)

Los agentes son el corazón "pensante" del framework WAT. No ejecutan tareas
deterministas (eso es de `tools/`), ni definen el paso a paso de un proceso
(eso es de `workflows/`). Un agente es una **persona con criterio**: sabe qué
contexto leer, qué preguntas hacerse, qué herramientas correr y cuándo levantar
una alerta.

> **`agents/` es la fuente de verdad portable de la PERSONA.** Cada agente vive
> aquí como un archivo markdown plano. Para que Claude Code lo pueda invocar, se
> "enchufa" con un archivo corto en `.claude/agents/` (ver más abajo). Si editas
> la persona, edítala aquí: el enchufe solo apunta a este archivo.

---

## El esqueleto de 7 secciones

Todos los `agente-*.md` siguen **exactamente** la misma estructura. Esto no es
decorativo: la consistencia permite que Claude cargue cualquier agente sin
sorpresas y que tú compares agentes de un vistazo.

| # | Sección | Para qué sirve |
|---|---------|----------------|
| 1 | `## Activación` | Las frases gatillo que "encienden" al agente ("activa al agente de X", "modo X"). |
| 2 | `## Persona` | El rol, el tono y **la pregunta central** que el agente siempre se hace. |
| 3 | `## Al Activar — Cargar Contexto` | Qué notas del vault leer primero (rutas `$VAULT_ROOT/...`). Sin contexto no hay criterio. |
| 4 | `## Herramientas WAT / Funciones` | Qué scripts de `tools/` corre y para qué. Aquí aplica la Regla de Oro: buscar antes de crear. |
| 5 | `## Framework de Análisis` | Las preguntas/pasos que estructuran su razonamiento. Es su "manera de pensar". |
| 6 | `## Alertas Automáticas` | Semáforos (🔴🟡🟢) con umbrales genéricos. El agente avisa sin que se lo pidas. |
| 7 | `## Al Finalizar — Write-back con aprobación` | Qué propone escribir al vault. **Siempre** pide aprobación antes de escribir. |

Usa `_TEMPLATE_agente.md` como punto de partida en blanco para crear uno nuevo.

---

## Cómo se activa un agente por frase

La activación es conversacional y se resuelve vía la **tabla de activación del
`CLAUDE.md` raíz** del proyecto. El flujo es:

1. Tú escribes una frase gatillo, p. ej. *"activa al agente de finanzas y haz el
   cierre"*.
2. Claude busca esa frase en la tabla de `CLAUDE.md` y encuentra su subagente
   (`finanzas`).
3. Claude **le delega la tarea**. El subagente lee su persona
   (`agents/agente-finanzas.md`), carga el contexto del vault (sección 3), trabaja
   con su propio contexto y te devuelve un resumen.

Ejemplo de fila en la tabla del `CLAUDE.md` raíz:

```
| "activa al agente de finanzas" / "modo finanzas" | Finanzas | CFO | `finanzas` | agents/agente-finanzas.md |
```

---

## Subagentes de Claude Code (`.claude/agents/`)

Un **subagente** es un especialista al que Claude le delega trabajo. Corre con su
propio contexto (no llena tu conversación), con las herramientas que le permitas,
y al terminar le devuelve el resultado a la sesión principal. Por eso conviene
que cada rol sea un subagente: puedes tener a finanzas y a marketing trabajando en
paralelo.

Este repo ya trae los 6 enchufados en `.claude/agents/`. Cada archivo es corto:

```markdown
---
name: finanzas                  # el nombre con el que Claude lo invoca
description: CFO de tu negocio — ... Úsalo para "activa al agente de finanzas", ...
tools: Read, Grep, Glob, Bash, Write, Edit
---

Eres el agente de Finanzas (CFO) de este negocio.
Antes de hacer cualquier cosa, lee completo `agents/agente-finanzas.md` ...
```

- **`description` es lo más importante:** Claude decide a quién delegar leyendo
  solo esa línea. Pon ahí qué hace y las frases con las que se pide.
- **`tools`** es opcional: limítalas para agentes que solo deben leer.

### Para agregar un agente nuevo
1. Copia `_TEMPLATE_agente.md` a `agents/agente-<rol>.md` y llena las 7 secciones.
2. Copia `_TEMPLATE_subagente.md` a `.claude/agents/<rol>.md` y llena el frontmatter.
3. Añade su fila a la tabla del `CLAUDE.md` raíz.
4. **Reinicia Claude Code.** La lista de subagentes se lee al arrancar: si lo creas
   con la sesión abierta, Claude dirá que no existe aunque el archivo esté bien.
5. (Opcional) Agrégalo a `AGENTS` en `tools/orbita/island.html` para verlo en la
   constelación de Órbita.

> **¿Y las skills?** Una skill (`.claude/skills/<nombre>/SKILL.md`) es otra cosa:
> un *procedimiento* que Claude carga cuando hace falta, no un especialista con su
> propio contexto. Ejemplo en este repo: `.claude/skills/cierre-de-sesion/`.

---

## Promover un agente al Vault (carpeta "09 Skills")

El vault (tu segundo cerebro en Obsidian) también puede alojar agentes en la
carpeta `09 Skills`. Esto es útil cuando el agente debe vivir junto a la memoria
del negocio y evolucionar con ella:

```bash
cp "$WAT_ROOT/agents/agente-finanzas.md" "$VAULT_ROOT/09 Skills/agente-finanzas.md"
```

En el vault el agente puede referenciar notas específicas de tu negocio con
`[[wikilinks]]` de Obsidian. Aun así, mantén la versión genérica y portable aquí
en `agents/` como fuente de verdad: la copia del vault es tu versión "personal".

---

## Regla de oro al mantener agentes

- **Edita en `agents/` primero.** Es la fuente de verdad portable y genérica.
- **Re-sincroniza** las copias (skill o vault) cuando cambies algo importante.
- **Sin datos reales aquí.** Este directorio es genérico y compartible; los datos
  del negocio viven en el vault, nunca en los archivos de `agents/`.
- **Respeta el write-back.** Ningún agente escribe al vault sin tu aprobación
  explícita: propone → muestra → OK → ejecuta.

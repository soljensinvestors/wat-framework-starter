# Agentes (la capa de CRITERIO)

Los agentes son el corazón "pensante" del framework WAT. No ejecutan tareas
deterministas (eso es de `tools/`), ni definen el paso a paso de un proceso
(eso es de `workflows/`). Un agente es una **persona con criterio**: sabe qué
contexto leer, qué preguntas hacerse, qué herramientas correr y cuándo levantar
una alerta.

> **`agents/` es la fuente de verdad portable.** Cada agente vive aquí como un
> archivo markdown plano. Desde aquí lo puedes "promover" a un skill de Claude
> Code o a tu vault (ver más abajo). Si editas el agente, edítalo aquí primero y
> luego re-sincroniza las copias.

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

No hay que "instalar" nada. La activación es conversacional y se resuelve vía la
**tabla de activación del `CLAUDE.md` raíz** del proyecto. El flujo es:

1. Tú escribes una frase gatillo, p. ej. *"activa al agente de finanzas"*.
2. Claude busca esa frase en la tabla de `CLAUDE.md` y encuentra el archivo del
   agente (`agents/agente-finanzas.md`).
3. Claude **lee ese archivo**, adopta la persona, carga el contexto del vault
   (sección 3) y opera con ese criterio hasta que cambies de agente.

Ejemplo de fila en la tabla del `CLAUDE.md` raíz:

```
| "activa al agente de finanzas" / "modo finanzas" | Finanzas (CFO) | agents/agente-finanzas.md |
```

Para agregar un agente nuevo: crea el `.md` aquí y añade su fila a esa tabla.

---

## Promover un agente a Skill de Claude Code

Si usas un agente a diario, conviértelo en un **skill** para que esté disponible
en cualquier sesión sin depender de la tabla:

```bash
# Opción A — copiar (independiente, hay que re-copiar al editar)
cp "$WAT_ROOT/agents/agente-finanzas.md" ~/.claude/skills/agente-finanzas.md

# Opción B — enlace simbólico (siempre refleja la fuente de verdad)
ln -s "$WAT_ROOT/agents/agente-finanzas.md" ~/.claude/skills/agente-finanzas.md
```

Recomendamos el **enlace simbólico**: editas una sola vez en `agents/` y el skill
queda actualizado solo. Con `cp` tendrás que volver a copiar tras cada cambio.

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

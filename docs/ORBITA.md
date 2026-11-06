# Órbita — tu uso de Claude Code, en vivo, en el notch del Mac

> **Qué es:** una "isla" que vive en el notch de tu MacBook (o arriba al centro, si tu
> pantalla no tiene notch) y te muestra en tiempo real cuánto te queda de tu plan de
> Claude Code, qué están haciendo tus sesiones y qué agentes están trabajando.
>
> **Por qué existe:** cuando trabajas con agentes, el recurso escaso ya no es tu tiempo:
> es tu **ventana de uso**. Órbita convierte ese número escondido en algo que ves de
> reojo, sin cambiar de pantalla, para decidir *antes* de quedarte sin cupo.

![Panel de Órbita (datos de demostración)](img/orbita-panel.png)

---

## Qué ves

**En reposo**, una píldora negra pegada al notch: el % usado de la ventana de 5 horas, la
cuenta regresiva al reinicio y una línea que compara *uso* contra *tiempo transcurrido*.

![Órbita en reposo](img/orbita-reposo.png)

**Avisos en las alas** (a la misma altura que la barra de menú, nunca tapan tus pestañas):

| Aviso | Cuándo aparece |
|---|---|
| ![Te necesita](img/orbita-te-necesita.png) | Una sesión espera tu aprobación o te hizo una pregunta. Un clic te lleva a esa ventana. |
| ![Agente en órbita](img/orbita-agente.png) | Un subagente empezó a trabajar (y otro aviso cuando termina, con su duración). |
| ▲ / ◆ 50 · 80 · 95 % | Cruzaste un umbral de la ventana de 5 horas, con la hora estimada en que se agota. |
| Ventana nueva | Se reinició la ventana: 100 % libre. |

**Al pasar el mouse** se abre el panel completo:

- **Reactor:** el anillo de uso de 5 h contra el reloj, más el anillo de la semana.
- **Ritmo:** `1×` significa que llegas justo al reinicio; más de `1×` te avisa a qué hora
  se agota *si sigues así*.
- **Semana y cupo diario:** cuánto llevas del límite semanal y cuánto puedes gastar por día
  para que te alcance.
- **Sesiones:** hasta 3 sesiones abiertas (VS Code, Terminal, Desktop) con su modelo, su %
  de contexto y lo que están haciendo ahora mismo.
- **Constelación:** tus agentes. Se encienden cuando trabajan y cuentan sus misiones del día.
- **Hoy:** tiempo de Claude trabajando, herramientas usadas, subagentes y costo equivalente
  en API.

---

## Cómo funciona

Son dos piezas que se hablan por archivos, sin internet:

```
  Claude Code (cada sesión)                      Tu Mac
 ┌──────────────────────────┐   escribe   ┌───────────────────────────────┐
 │  SENSOR  (un "mod")      │ ───────────▶ │ ~/.claude/orbita/sessions/    │
 │  tools/orbita/sensor/    │              │   <id-de-sesión>.json         │
 └──────────────────────────┘              └───────────────┬───────────────┘
                                                           │ lee cada segundo
                                           ┌───────────────▼───────────────┐
                                           │  APP  Órbita.app              │
                                           │  Orbita.swift + island.html   │
                                           └───────────────────────────────┘
```

1. **El sensor** es un *mod* de Claude Code: un módulo que se engancha a los eventos de
   cada sesión (inicio, turno, herramienta, permiso, subagente, fin). Con cada respuesta
   de Claude anota las ventanas de uso tal como las reporta Claude Code.
2. **La app** es una ventana transparente de macOS (Swift + WebKit) que lee esos archivos
   y dibuja la isla con `island.html`.

Es un buen ejemplo del método WAT: la parte que *tiene que ser exacta* (medir, guardar,
leer) es código determinista; la IA solo te ayudó a construirlo.

### Privacidad: qué anota y qué no

| Sí anota | Nunca anota |
|---|---|
| Porcentajes de uso y horas de reinicio | El texto de tus mensajes ni las respuestas |
| Estado de la sesión (trabajando, te necesita, en reposo) | Los comandos completos |
| Nombre de la herramienta + nombre del archivo, o la descripción corta del comando | Los patrones de búsqueda |
| Tipo y descripción corta de cada subagente | Credenciales o el contenido de `.env` |

Todo se queda en tu Mac, en `~/.claude/orbita/`. Los archivos de sesiones de más de 3 días
se borran solos.

---

## Instalar

**Requisitos:** Mac con macOS 14 o superior, las Command Line Tools de Apple
(`xcode-select --install`; no hace falta Xcode) y una versión reciente de Claude Code.

```bash
tools/orbita/install.sh
```

El script hace tres cosas y te dice cada una:

1. Compila la app en `~/Applications/Orbita.app`.
2. La deja arrancando sola al iniciar sesión (si se cae, se levanta; si la cierras con
   ⏻, se queda cerrada hasta el próximo inicio).
3. Conecta el sensor agregando `CLAUDE_CODE_PLUGIN_DIRS` a `~/.claude/settings.json`
   (antes guarda un respaldo de ese archivo; si ya tenías esa variable con otro valor, no
   la toca y te dice qué agregar a mano).

Después **abre una sesión nueva de Claude Code**: las que ya estaban abiertas no cargan el
sensor.

### Probarla sin instalar nada

- **En el navegador:** abre `tools/orbita/island.html` en Chrome. Arranca sola en modo demo
  (sirve también en Windows o Linux para verla).
- **En el notch, con datos simulados:** `open -n ~/Applications/Orbita.app --args --demo`
  (cierra antes la versión en vivo con ⏻ para no tener dos islas).

---

## Personalizar tu constelación

La constelación trae los 6 agentes de este repo (`.claude/agents/`) más los 3 que vienen con
Claude Code (Explore, Plan y general-purpose). Si creas un agente nuevo:

1. Abre `tools/orbita/island.html` y busca `const AGENTS`.
2. Agrega una fila con el `name` de su archivo, el nombre a mostrar, su inicial y su rol:
   `['ventas', 'Ventas', 'V', 'Cierre']`.
3. Vuelve a correr `tools/orbita/install.sh` (o solo `tools/orbita/build.sh`).

Los agentes que no estén en la lista igual se cuentan, como "agentes genéricos".

---

## Para curiosos y para QA

```bash
# Foto de la isla sin capturar tu pantalla real (vistas: pill, live, agent, open, real)
~/Applications/Orbita.app/Contents/MacOS/Orbita --snapshot /tmp/orbita.png open

# Si algo falla, el registro está aquí
cat ~/.claude/orbita/orbita.log
```

| Archivo | Qué hace |
|---|---|
| `tools/orbita/sensor/` | El mod de Claude Code (`hooks/register.ts`). |
| `tools/orbita/Orbita.swift` | La ventana transparente: posición en el notch, mouse, lectura de archivos. |
| `tools/orbita/island.html` | Todo lo visual: píldora, avisos, panel, demo. |
| `tools/orbita/build.sh` | Compila la app con `swiftc`. |
| `tools/orbita/install.sh` | Instala o desinstala todo en un paso. |

## Desinstalar

```bash
tools/orbita/install.sh --uninstall
```

Quita la app, el arranque automático y el sensor de tu `settings.json`. Tus datos locales
quedan en `~/.claude/orbita/` por si los quieres revisar; bórralos cuando quieras.

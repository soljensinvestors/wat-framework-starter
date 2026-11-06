# WAT Framework Starter

> Un kit de arranque para operar tu negocio con Claude Code, usando la
> arquitectura **WAT (Workflows, Agents, Tools)**. Pensado para emprendedores
> **que no programan**: tu describes el proceso en lenguaje sencillo, la IA
> razona, y unos scripts confiables hacen el trabajo pesado.

<p align="center">
  <em>Workflows (el QUE) → Agents (el CRITERIO) → Tools (la EJECUCION)</em>
</p>

> **Nuevo (noviembre 2026):**
> 🪐 **[Órbita](#órbita-tu-uso-de-claude-code-en-vivo)**: tu uso de Claude Code en vivo, en el notch del Mac ·
> 🤖 subagentes de verdad en `.claude/agents/` ·
> 🧩 una skill de ejemplo en `.claude/skills/` ·
> 🛡️ [protocolo de seguridad](#seguridad-primero) + escaner de secretos.

---

## Que es WAT y para quien

**WAT** separa las responsabilidades para que la **IA probabilistica razone** y
el **codigo deterministico ejecute**. Esa division es lo que hace confiable al
sistema.

- **Para quien:** dueños de negocio, operadores y emprendedores que quieren
  automatizar tareas reales (reportes, conciliaciones, pauta, catalogos) sin
  convertirse en ingenieros.
- **La promesa:** tu escribes *instrucciones en español*; el sistema las ejecuta
  con la precision de un script y el criterio de un asistente.

### Por que separar razonamiento y ejecucion: la matematica del error

Si le pides a la IA que ejecute un proceso entero paso a paso, los errores se
acumulan. Supongamos que cada paso sale bien el 90% de las veces:

```
1 paso   → 0.9        = 90%
2 pasos  → 0.9^2      = 81%
3 pasos  → 0.9^3      = 73%
5 pasos  → 0.9^5      ≈ 59%   ← poco confiable
```

Cinco pasos encadenados a 90% cada uno dan apenas **59% de exito**. La solucion:
delegar la **ejecucion exacta a scripts** (que son ~100% consistentes) y dejar
que la IA se dedique a **decidir y orquestar**, que es donde brilla.

---

## Las 3 Capas

```
   ┌──────────────────────────────────────────────────────────┐
   │  WORKFLOWS   (SOPs en markdown)     →  el QUE hacer        │
   │  "Genera el reporte semanal de pauta y guardalo en Sheets" │
   └───────────────────────────┬──────────────────────────────┘
                               │  el agente LEE la instruccion
                               ▼
   ┌──────────────────────────────────────────────────────────┐
   │  AGENTS      (Claude razona)        →  el CRITERIO         │
   │  Elige el tool correcto, maneja errores, pide aprobacion   │
   └───────────────────────────┬──────────────────────────────┘
                               │  el agente CORRE el tool
                               ▼
   ┌──────────────────────────────────────────────────────────┐
   │  TOOLS       (scripts de Python)    →  la EJECUCION        │
   │  Llamadas a API, transformaciones, exports, escrituras     │
   └──────────────────────────────────────────────────────────┘
```

1. **Workflows** — SOPs en `workflows/`. El *que hacer*, en lenguaje sencillo.
2. **Agents** — tu rol como Claude. El *criterio*: leer, decidir, orquestar,
   recuperarse de fallas.
3. **Tools** — scripts en `tools/`. La *ejecucion* confiable y repetible.

---

## La magnitud: una sola fuente de verdad

El valor real de WAT aparece cuando **cruzas muchas fuentes de datos** en un solo
lugar para decidir. Un negocio vive con sus datos dispersos; WAT los reune:

| Fuente | Que aporta | Tool / integracion |
|---|---|---|
| Hojas de calculo (Google Sheets / Excel) | Tu fuente maestra editable a mano | `gspread`, `openpyxl` |
| Meta Ads (Facebook / Instagram) | Gasto, alcance, resultados de pauta | Meta Marketing API |
| CRM | Leads, clientes, pipeline | API del CRM |
| E-commerce (Shopify) | Ventas, pedidos, catalogo | Shopify Admin API |
| Banco | Ingresos y egresos reales | Export / conciliacion |
| ERP | Inventario, costos, ordenes | API / base de datos |
| Base de datos (Supabase / Postgres) | Datos operativos estructurados | `supabase`, `DATABASE_URL` |

Cuando todo esto llega a **una sola fuente de verdad**, dejas de adivinar: puedes
comparar el gasto de pauta contra las ventas reales, el costo del ERP contra el
precio en Shopify, o el flujo del banco contra lo que dice tu hoja. Ahi es donde
las decisiones se vuelven obvias.

---

## Las piezas de Claude Code en este repo

Ademas de las 3 capas WAT, el repo usa las piezas con las que Claude Code se
personaliza. Cada una vive en un lugar fijo:

| Pieza | Donde vive | Para que sirve |
|---|---|---|
| **Memoria fija** | `CLAUDE.md` | Claude lo lee al inicio de cada sesion: reglas, estructura, como operar. |
| **Subagentes** | `.claude/agents/` | Especialistas a los que Claude delega una tarea; cada uno trabaja con su propio contexto. |
| **Skills** | `.claude/skills/` | Procedimientos que Claude carga solo cuando hacen falta (ej. cerrar la sesion guardando lo aprendido). |
| **Mods (hooks)** | `tools/orbita/sensor/` | Codigo que se engancha a los eventos de Claude Code; aqui mide el uso para Órbita. |
| **Conectores (MCP)** | [docs/MCP-INTEGRATIONS.md](docs/MCP-INTEGRATIONS.md) | Gmail, Drive, Sheets, Canva y otros servicios, en lenguaje natural. |
| **Permisos** | `.claude/settings.local.json` | Que puede hacer Claude sin preguntarte. |

> **Ojo:** Claude Code lee `.claude/agents/` y `.claude/skills/` **al arrancar**. Si
> creas uno nuevo con la sesion abierta, reiniciala; si no, Claude dira que no existe.

---

## Estructura del repo

```
wat-framework-starter/
├── README.md                     # Esta portada
├── CLAUDE.md                     # La constitucion WAT (como opera el agente)
├── LICENSE                       # MIT
├── CONTRIBUTING.md               # Como contribuir
├── requirements.txt              # Dependencias de Python
├── .env.example                  # Plantilla de variables de entorno
├── .gitignore
│
├── .claude/                      # Lo que Claude Code carga solo al arrancar
│   ├── agents/                   # Subagentes invocables, uno por rol
│   │   ├── finanzas.md
│   │   ├── marketing.md
│   │   ├── it.md
│   │   ├── legal.md
│   │   ├── operaciones.md
│   │   └── aprendizaje.md
│   ├── skills/
│   │   └── cierre-de-sesion/     # Skill de ejemplo: guardar lo aprendido (con OK)
│   └── settings.local.json.example
│
├── agents/                       # La persona completa de cada agente (7 secciones)
│   ├── _TEMPLATE_agente.md
│   ├── _TEMPLATE_subagente.md    # Como "enchufar" un agente a .claude/agents/
│   ├── agente-finanzas.md
│   ├── agente-marketing.md
│   ├── agente-it.md
│   ├── agente-legal.md
│   ├── agente-operaciones.md
│   └── agente-aprendizaje.md
│
├── workflows/                    # SOPs: el QUE hacer
│   ├── _TEMPLATE_workflow.md
│   ├── example_api_report.md
│   └── example_approval_queue.md
│
├── tools/                        # Scripts: la ejecucion
│   ├── config.py                 # Carga .env y expone rutas/claves
│   ├── hello_tool.py             # Tool de ejemplo (prueba de humo)
│   ├── api_client.py             # Cliente generico de API
│   ├── write_vault_note.py       # Escribe notas al vault (con --dry-run)
│   ├── md_to_pdf.py              # Convierte markdown a PDF
│   ├── security_scan.py          # Busca secretos antes de compartir una carpeta
│   └── orbita/                   # Órbita: la isla del notch (Mac)
│       ├── install.sh            # Instala / desinstala todo en un paso
│       ├── build.sh              # Compila la app (sin Xcode)
│       ├── Orbita.swift          # La ventana transparente del notch
│       ├── island.html           # Todo lo visual (tambien abre en Chrome)
│       └── sensor/               # Mod de Claude Code que mide cada sesion
│
├── docs/
│   ├── SETUP.md                  # Guia de instalacion detallada
│   ├── MCP-INTEGRATIONS.md       # Conectar servicios via MCP
│   ├── SEGURIDAD.md              # Reglas de secretos y datos delicados
│   ├── ORBITA.md                 # Como funciona e instala Órbita
│   └── img/
│
├── vault-template/               # Ejemplo del "segundo cerebro"
│   ├── 00 Dashboard/
│   ├── 02 Finanzas/
│   ├── 03 Marketing/
│   ├── 09 Skills/
│   ├── 10 Aprendizajes/
│   ├── 11 Costos & Precios/
│   └── raw/
│
└── .tmp/                         # Temporales (gitignored, regenerables)
```

---

## Quickstart

```bash
# 1. Clona el repo (o usa "Use this template" en GitHub)
git clone https://github.com/soljensinvestors/wat-framework-starter.git
cd wat-framework-starter

# 2. Crea un entorno virtual de Python
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Instala las dependencias
pip install -r requirements.txt

# 4. Copia la plantilla de variables y llena las que uses
cp .env.example .env

# 5. Prueba de humo: corre el tool de ejemplo
python3 tools/hello_tool.py --name test
```

Si el ultimo comando saluda a `test`, tu entorno esta listo. Para una guia paso a
paso (Google OAuth, Meta, Shopify, etc.) revisa **[docs/SETUP.md](docs/SETUP.md)**.

---

## Como activar un agente

Los agentes son especialistas. Cada uno tiene dos archivos:

- su **persona** completa en `agents/agente-<rol>.md` (quien es, que lee, que tools
  usa, como analiza, que alertas levanta), y
- su **enchufe** a Claude Code en `.claude/agents/<rol>.md`, que lo vuelve un
  **subagente**: Claude le delega la tarea y el subagente trabaja con su propio
  contexto, sin llenar tu conversacion. Al terminar te devuelve un resumen.

```
Tu:  activa al agente de finanzas y haz el cierre del mes
      → Claude delega al subagente `finanzas`, que lee agents/agente-finanzas.md,
        carga los KPIs del vault, corre los tools y te devuelve el resumen.
```

| Frase gatillo | Agente | Subagente |
|---|---|---|
| "activa al agente de finanzas" | Finanzas (CFO) | `finanzas` |
| "activa al agente de marketing" | Marketing (performance) | `marketing` |
| "activa al agente de IT" | IT (web, ERP, datos) | `it` |
| "activa al agente legal" | Legal (contratos) | `legal` |
| "activa al agente de operaciones" | Operaciones (coordinacion) | `operaciones` |
| "activa al agente de aprendizaje" | Aprendizaje (mejora del sistema) | `aprendizaje` |

Para crear uno nuevo: copia `agents/_TEMPLATE_agente.md` (la persona) y
`agents/_TEMPLATE_subagente.md` (el enchufe), y **reinicia Claude Code**.

---

## Como funciona el segundo cerebro (Vault)

WAT usa un **vault** — una carpeta de notas markdown (tipo Obsidian) — como
**memoria persistente** de tu negocio. Es lo que le da continuidad a la IA entre
sesiones.

- **Al inicio de sesion**, Claude LEE el vault: primero `$VAULT_ROOT/CLAUDE.md`
  (identidad y reglas del negocio) y luego `$VAULT_ROOT/00 Dashboard/Home.md`
  (KPIs y prioridades del momento).
- **Al final**, Claude propone ESCRIBIR de vuelta lo aprendido, pero **nunca sin
  tu aprobacion**. El flujo siempre es:
  `proponer → mostrar exactamente que se va a escribir → tu apruebas → se ejecuta`.

Asi tu negocio acumula memoria en vez de empezar de cero cada vez. La skill
`.claude/skills/cierre-de-sesion/` hace justo eso: al decir *"cerremos"*, Claude
junta lo aprendido, te muestra el texto exacto y solo escribe lo que apruebes.

---

## Órbita: tu uso de Claude Code, en vivo

![Órbita, el panel completo (datos de demostracion)](docs/img/orbita-panel.png)

Una isla en el notch del Mac que te muestra, sin cambiar de pantalla, **cuanto te
queda** de la ventana de 5 horas y de la semana, **a que ritmo vas** (y a que hora
se agota si sigues asi), **que hacen tus sesiones** y **que agentes estan
trabajando**. Cuando una sesion necesita tu aprobacion, te avisa en las alas del
notch y un clic te lleva a esa ventana.

![Órbita en reposo](docs/img/orbita-reposo.png)

```bash
tools/orbita/install.sh           # Mac con macOS 14+; se desinstala con --uninstall
```

Para verla sin instalar nada, abre `tools/orbita/island.html` en Chrome: arranca en
modo demo. Todo lo nuevo esta explicado en **[docs/ORBITA.md](docs/ORBITA.md)**: como
funciona, que datos anota (y cuales nunca) y como personalizar tu constelacion de
agentes.

---

## Seguridad primero

Claude Code corre en tu computadora, pero **el modelo corre en la nube**: todo lo
que Claude lee viaja a procesarse. Por eso el `CLAUDE.md` arranca con un protocolo
de seguridad que Claude lee en cada sesion:

- Los secretos viven **solo en `.env`**. Claude usa el *nombre* de la variable,
  nunca el valor, y nunca se pegan en el chat.
- Antes de compartir cualquier carpeta: `python3 tools/security_scan.py`. Si sale
  un 🔴 critico, no se comparte.
- Lo mas delicado se procesa local; lo demas, minimizado y redactado.

Reglas completas y ajustes de privacidad recomendados:
**[docs/SEGURIDAD.md](docs/SEGURIDAD.md)**.

---

## Documentacion

- **[docs/SETUP.md](docs/SETUP.md)** — instalacion detallada, credenciales y
  primeros pasos.
- **[docs/MCP-INTEGRATIONS.md](docs/MCP-INTEGRATIONS.md)** — como conectar
  servicios externos via MCP (Model Context Protocol).
- **[docs/SEGURIDAD.md](docs/SEGURIDAD.md)** — secretos, datos delicados y el
  escaner antes de compartir.
- **[docs/ORBITA.md](docs/ORBITA.md)** — la isla del notch: como funciona,
  privacidad, instalacion y personalizacion.

---

## Usar como plantilla

Este repo es un **template de GitHub**. Haz clic en el boton verde
**"Use this template"** arriba a la derecha para crear tu propia copia privada sin
arrastrar el historial de commits. Luego sigue el Quickstart.

---

## Licencia

Publicado bajo la licencia **MIT**. Uso libre para fines personales y
comerciales. Ver [LICENSE](LICENSE).

---

## In English (summary)

**WAT Framework Starter** is a template for running your business with Claude
Code using the **WAT architecture: Workflows, Agents, Tools**. Workflows are
plain-language SOPs (the *what*), the Agent is Claude reasoning and orchestrating
(the *judgment*), and Tools are deterministic Python scripts (the *reliable
execution*). The core idea: chaining five AI steps at 90% accuracy each yields
only `0.9^5 ≈ 59%` success — so exact execution is delegated to scripts while the
model focuses on decisions.

Its real power shows when you **cross many data sources into a single source of
truth** — spreadsheets, Meta Ads, CRM, Shopify, bank, ERP, and Supabase — so you
can compare ad spend against real sales, ERP cost against store price, and bank
flow against your books. A markdown **vault** acts as a persistent "second brain":
Claude reads it at the start of each session and writes back only with your
explicit approval.

**New (Nov 2026):** **Órbita**, a macOS notch "island" that shows your Claude Code
usage live (5-hour and weekly windows, pace forecast, open sessions, active
subagents), fed by a small Claude Code mod that records only numbers, times and
names, never your messages (`tools/orbita/install.sh`, see `docs/ORBITA.md`).
Also new: invocable subagents in `.claude/agents/`, an example skill in
`.claude/skills/`, and a security protocol with a secret scanner
(`tools/security_scan.py`, see `docs/SEGURIDAD.md`).

Built for **non-programmer founders**. Clone it (or hit *Use this template*),
create a virtualenv, install requirements, copy `.env.example` to `.env`, and run
`python3 tools/hello_tool.py --name test`. Licensed under MIT.

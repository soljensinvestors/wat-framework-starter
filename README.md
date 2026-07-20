# WAT Framework Starter

> Un kit de arranque para operar tu negocio con Claude Code, usando la
> arquitectura **WAT (Workflows, Agents, Tools)**. Pensado para emprendedores
> **que no programan**: tu describes el proceso en lenguaje sencillo, la IA
> razona, y unos scripts confiables hacen el trabajo pesado.

<p align="center">
  <em>Workflows (el QUE) → Agents (el CRITERIO) → Tools (la EJECUCION)</em>
</p>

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
├── agents/                       # Skills de los especialistas
│   ├── _TEMPLATE_agente.md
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
├── tools/                        # Scripts de Python: la ejecucion
│   ├── config.py                 # Carga .env y expone rutas/claves
│   ├── hello_tool.py             # Tool de ejemplo (prueba de humo)
│   ├── api_client.py             # Cliente generico de API
│   ├── write_vault_note.py       # Escribe notas al vault (con --dry-run)
│   └── md_to_pdf.py              # Convierte markdown a PDF
│
├── docs/
│   ├── SETUP.md                  # Guia de instalacion detallada
│   └── MCP-INTEGRATIONS.md       # Conectar servicios via MCP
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

Los agentes son especialistas. Los activas con una frase en lenguaje natural, y
Claude carga su skill desde `agents/`, lee el contexto del vault y empieza a
trabajar en ese rol.

```
Tu:  activa al agente de finanzas
      → Claude lee agents/agente-finanzas.md, carga los KPIs del vault
        y responde como tu CFO.
```

| Frase gatillo | Agente |
|---|---|
| "activa al agente de finanzas" | Finanzas (CFO) |
| "activa al agente de marketing" | Marketing (performance) |
| "activa al agente de IT" | IT (web, ERP, datos) |
| "activa al agente legal" | Legal (contratos) |
| "activa al agente de operaciones" | Operaciones (coordinacion) |
| "activa al agente de aprendizaje" | Aprendizaje (mejora del sistema) |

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

Asi tu negocio acumula memoria en vez de empezar de cero cada vez.

---

## Documentacion

- **[docs/SETUP.md](docs/SETUP.md)** — instalacion detallada, credenciales y
  primeros pasos.
- **[docs/MCP-INTEGRATIONS.md](docs/MCP-INTEGRATIONS.md)** — como conectar
  servicios externos via MCP (Model Context Protocol).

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

Built for **non-programmer founders**. Clone it (or hit *Use this template*),
create a virtualenv, install requirements, copy `.env.example` to `.env`, and run
`python3 tools/hello_tool.py --name test`. Licensed under MIT.

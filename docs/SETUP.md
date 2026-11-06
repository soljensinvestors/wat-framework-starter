# Guía de Setup — WAT Framework Starter

> **Para quién es esto:** emprendedores que quieren operar su negocio con Claude Code, **sin saber programar**. Si sabes copiar, pegar y seguir instrucciones, puedes hacer esto. No necesitas ser desarrollador.

Esta guía te lleva de cero a un sistema funcionando en **7 pasos**. Cada paso explica **qué haces** y, más importante, **por qué**. No te saltes el "por qué": es lo que hace que el sistema sea confiable en lugar de un montón de scripts sueltos.

Antes de empezar, entiende la idea en una frase:

> **WAT = Workflows + Agents + Tools.** Los **Workflows** son instrucciones en markdown (el QUÉ hacer). El **Agent** es Claude razonando y decidiendo (el CRITERIO). Las **Tools** son scripts de Python que ejecutan sin fallar (la EJECUCIÓN confiable).

**¿Por qué separar así?** Porque si cada paso de un proceso tiene 90% de precisión, al encadenar 5 pasos te queda `0.9^5 ≈ 59%` de éxito. Inaceptable para un negocio. La solución: dejar que Claude **decida** (donde es bueno) y que los scripts **ejecuten** (donde no puede equivocarse). Esa división es todo el truco.

En estas instrucciones usamos dos rutas como placeholders:

- `$WAT_ROOT` → la carpeta de este repositorio (tu "sala de máquinas": tools, workflows, agents).
- `$VAULT_ROOT` → la carpeta de tu vault de Obsidian (tu "segundo cerebro": la memoria del negocio).

Cuando veas `$WAT_ROOT` o `$VAULT_ROOT`, reemplázalo por la ruta real en **tu** computadora.

---

## Índice

1. [Instalar VS Code + Claude Code y autenticar](#paso-1--instalar-vs-code--claude-code-y-autenticar)
2. [Crear tu vault (segundo cerebro) y escribir tu CLAUDE.md](#paso-2--crear-tu-vault-segundo-cerebro-y-escribir-tu-claudemd)
3. [Instalar este template WAT](#paso-3--instalar-este-template-wat)
4. [Conectar tu primera integración](#paso-4--conectar-tu-primera-integración)
5. [Definir tus agentes por rol](#paso-5--definir-tus-agentes-por-rol)
6. [Tu primer workflow + tool (con aprobación)](#paso-6--tu-primer-workflow--tool-con-aprobación)
7. [Activar el loop de mejora](#paso-7--activar-el-loop-de-mejora)
8. [Extra (Mac): ver tu uso en vivo con Órbita](#extra-mac--ver-tu-uso-en-vivo-con-órbita)

---

## Paso 1 — Instalar VS Code + Claude Code y autenticar

**Qué haces:** instalar el editor de código y la herramienta de Claude que corre dentro de él, y conectarla a tu cuenta.

**Por qué:** VS Code es la ventana donde vas a trabajar. Claude Code es el "agente" que lee tus workflows, corre tus tools y conversa contigo. Sin esto no hay nada.

### 1.1 Instalar VS Code

Descarga e instala Visual Studio Code desde la página oficial: <https://code.visualstudio.com/>. Es gratis, para Mac, Windows y Linux. Ábrelo una vez para confirmar que funciona.

### 1.2 Instalar Claude Code

Claude Code se instala desde la terminal. En VS Code abre la terminal integrada con **Terminal → New Terminal** (o `` Ctrl+` ``) y sigue las instrucciones oficiales de instalación:

- Documentación oficial: <https://docs.claude.com/en/docs/claude-code>

> **Lo que nadie te cuenta:** las páginas de instalación cambian seguido (a veces es un instalador, a veces un comando de terminal). No memorices comandos de blogs viejos; usa **siempre** el enlace oficial de arriba, que está actualizado.

Verifica que quedó instalado:

```bash
claude --version
```

Si te devuelve un número de versión, vas bien.

### 1.3 Autenticar

La primera vez que corras Claude Code te va a pedir iniciar sesión. Ejecuta:

```bash
claude
```

Sigue el flujo de login en el navegador (te va a pedir tu cuenta de Anthropic). Cuando termines, vuelve a la terminal: ya estás dentro.

> **Nota:** hay dos formas de "pagar" el uso: tu suscripción de Claude, o una **API key** de Anthropic (`ANTHROPIC_API_KEY`) para los scripts de Python que llaman a la API directamente. Para el chat de Claude Code basta con tu login. La API key la vas a necesitar más adelante para las tools; la configuramos en el Paso 3.

**Salida esperada de este paso:** puedes escribir en la terminal, correr `claude` y conversar con el agente.

---

## Paso 2 — Crear tu vault (segundo cerebro) y escribir tu CLAUDE.md

**Qué haces:** crear una carpeta que será la memoria persistente de tu negocio, con subcarpetas numeradas, y escribir el archivo `CLAUDE.md` que le dice a Claude quién eres, qué quieres y cómo comportarse.

**Por qué:** Claude no recuerda entre sesiones. El **vault** es su memoria. Cada sesión, Claude **lee** el vault al inicio (para saber en qué vas) y **escribe** en él al final (para guardar lo aprendido). Sin este segundo cerebro, empiezas de cero cada vez. Con él, el sistema **acumula** contexto y mejora solo.

### 2.1 Crear la carpeta del vault

Elige un lugar para tu vault (por ejemplo, junto a tus documentos). Este repo ya trae una plantilla lista en `$WAT_ROOT/vault-template/` que puedes copiar como punto de partida:

```bash
# Copia la plantilla del vault a la ubicación que quieras
cp -R "$WAT_ROOT/vault-template" "$VAULT_ROOT"
```

Las carpetas numeradas ya vienen creadas:

```
$VAULT_ROOT/
├── 00 Dashboard/        # KPIs actuales y prioridades de la semana
├── 02 Finanzas/         # Números, flujo de caja, presupuestos
├── 03 Marketing/        # Pauta, contenido, resultados
├── 09 Skills/           # Instrucciones de tus agentes (los "cerebros" por rol)
├── 10 Aprendizajes/     # Lo que el sistema aprende de cada falla
├── 11 Costos & Precios/ # Márgenes, proveedores, precios
└── raw/                 # Datos crudos, exports sin procesar
```

> **Por qué numeradas:** los números fuerzan un orden fijo. Así "00 Dashboard" siempre queda arriba y las rutas son predecibles para los tools y para Claude.

### 2.2 (Opcional pero recomendado) Instalar Obsidian

El vault es solo carpetas con archivos `.txt`/`.md`, así que **funciona sin ningún programa extra**. Pero [Obsidian](https://obsidian.md/) (gratis) te deja navegarlo cómodo, con enlaces entre notas. Ábrelo, elige "Open folder as vault" y apunta a `$VAULT_ROOT`.

### 2.3 Escribir tu CLAUDE.md

Este es el archivo más importante del vault. Crea `$VAULT_ROOT/CLAUDE.md`. Es el "manual del negocio" que Claude lee primero. Debe responder cuatro cosas:

1. **Quién eres** — el negocio, qué vende, en qué país operas.
2. **Tu meta** — el objetivo concreto del periodo.
3. **Tus reglas** — cómo se toman decisiones, qué nunca hacer.
4. **El protocolo read/write** — qué leer al inicio y la regla de aprobación para escribir.

Plantilla mínima (reemplaza los `[placeholders]`):

```markdown
# CLAUDE.md — [tu empresa]

## Quién soy
Soy [tu empresa], vendemos [tu producto] en [tu país].
Mi rol: [operaciones / dueño / etc.].

## Mi meta
[tu meta] para [este trimestre/mes].

## Reglas del negocio
- Nunca [regla dura, ej. publicar sin revisión].
- Siempre [regla dura, ej. usar el logo oficial en deliverables].
- Los secretos viven solo en .env, nunca en el chat ni en el código.

## Protocolo de inicio de sesión
Al empezar cada sesión, leer en orden:
1. $VAULT_ROOT/CLAUDE.md  (este archivo)
2. $VAULT_ROOT/00 Dashboard/Home.md  (KPIs y prioridades)

Según el área, cargar el skill del agente correspondiente desde
$VAULT_ROOT/09 Skills/ (finanzas, marketing, it, etc.).

## Regla de write-back (CRÍTICO)
Nunca escribir en el vault sin mi aprobación.
Flujo: proponer cambios → mostrar exactamente qué se va a escribir → esperar OK → ejecutar.
```

> **Lo que nadie te cuenta:** la tentación es escribir un `CLAUDE.md` gigante el primer día. No lo hagas. Escribe lo mínimo honesto y déjalo crecer. Un `CLAUDE.md` corto y verdadero vale más que uno largo e inventado.

### 2.4 Crear el Dashboard

Crea `$VAULT_ROOT/00 Dashboard/Home.md` con tus KPIs actuales y las 3 prioridades de la semana. No tiene que ser perfecto; es lo primero que Claude lee para "ponerse al día".

**Salida esperada de este paso:** una carpeta `$VAULT_ROOT` con subcarpetas numeradas, un `CLAUDE.md` que describe tu negocio, y un `Home.md` con tus KPIs.

---

## Paso 3 — Instalar este template WAT

**Qué haces:** poner el repositorio en tu máquina, crear un entorno de Python aislado, instalar las dependencias, configurar tus variables de entorno y correr un tool de prueba.

**Por qué:** este repo es tu "sala de máquinas" (tools, workflows, agents). El entorno aislado (`venv`) evita que las dependencias choquen con otras cosas de tu computadora. El `.env` guarda tus secretos **fuera** del código. El tool de prueba confirma que todo enchufa antes de conectar nada real.

### 3.1 Obtener el repositorio

Si tienes Git, clónalo. Si no, descarga el ZIP desde GitHub y descomprímelo. La carpeta resultante es tu `$WAT_ROOT`.

```bash
# Con Git:
git clone https://github.com/soljensinvestors/wat-framework-starter.git
cd wat-framework-starter
```

### 3.2 Crear e activar el entorno virtual (venv)

Un `venv` es una "caja" de Python solo para este proyecto.

```bash
# Crear el venv (una sola vez)
python3 -m venv .venv

# Activarlo (cada vez que abras una terminal nueva para trabajar aquí)
# Mac / Linux:
source .venv/bin/activate
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
```

Cuando esté activo verás `(.venv)` al inicio de la línea de la terminal.

### 3.3 Instalar dependencias

```bash
pip install -r requirements.txt
```

> Si no existe `requirements.txt` todavía, instala lo básico que usan las tools: `pip install requests python-dotenv`.

### 3.4 Configurar tu `.env`

El archivo `.env` guarda **todos** tus secretos y rutas. El repo trae un ejemplo:

```bash
cp .env.example .env
```

Abre `.env` en VS Code y llena al menos estas dos rutas (las demás las vas llenando por integración, en el Paso 4):

```bash
WAT_ROOT=/ruta/absoluta/a/wat-framework-starter
VAULT_ROOT=/ruta/absoluta/a/tu-vault
ANTHROPIC_API_KEY=sk-ant-...   # tu API key de Anthropic
```

> **CRÍTICO:** `.env` **nunca** se sube a Git. Ya está listado en `.gitignore` de este repo. Si algún día ves `.env` apareciendo en un `git status` para subir, **detente** y revísalo: es tu caja fuerte.
>
> Y **nunca pegues el valor de una llave en el chat con Claude**: pégalo tú directamente en `.env`. Claude solo necesita el *nombre* de la variable. Las reglas completas están en [SEGURIDAD.md](./SEGURIDAD.md); antes de compartir cualquier carpeta corre `python3 tools/security_scan.py`.

### 3.5 Correr el tool de prueba

```bash
python tools/hello_tool.py
```

Debería imprimir un resumen legible confirmando que lee tu `.env` y encuentra tus rutas. Si funciona, **el esqueleto WAT está vivo**.

**Salida esperada de este paso:** `venv` activo, dependencias instaladas, `.env` con tus rutas y API key, y `hello_tool.py` corriendo sin errores.

---

## Paso 4 — Conectar tu primera integración

**Qué haces:** conectar UNA fuente de datos externa (Google Sheets, Meta Ads, Shopify, etc.).

**Por qué:** el valor real del sistema aparece cuando **cruzas** varias fuentes (hoja de cálculo + ads + CRM + banco + e-commerce) en **una sola fuente de verdad** para decidir. Pero eso se construye **de a una**. Conectar todo el primer día es la receta segura para frustrarse.

### La regla de oro del Paso 4: empieza por UNA

Elige la integración que más dolor te quita hoy. Si vives en tus números, empieza por **Google Sheets**. Si vives de la pauta, empieza por **Meta Ads**. Conecta esa, hazla funcionar de punta a punta, y solo entonces agrega la siguiente.

### Cómo conectar

Todo el detalle está en la guía dedicada: **[MCP-INTEGRATIONS.md](./MCP-INTEGRATIONS.md)**. Ahí encuentras, paso a paso:

- Qué es **MCP** y cómo Claude Code habla con tus herramientas.
- Cómo autorizar conectores (`/mcp` dentro del chat, o `claude mcp` en la terminal).
- El instructivo completo de **Meta (Facebook/Instagram)**, **Google**, **Shopify**, **CRM** y **Supabase**.
- Una sección honesta de **"lo que nadie te cuenta"** (tokens que expiran, permisos faltantes, rate limits, verificación de negocio).

Ve allá, conecta **una** integración, llena sus variables en `.env`, y vuelve aquí.

**Salida esperada de este paso:** una integración conectada, sus variables en `.env`, y una prueba de lectura exitosa (por ejemplo, leer una fila de tu Sheet o una métrica de tu pauta).

---

## Paso 5 — Definir tus agentes por rol

**Qué haces:** crear los "cerebros" especializados de tu equipo virtual (finanzas, marketing, IT, etc.), copiando una plantilla, y registrar la frase que los activa en tu `CLAUDE.md`.

**Por qué:** un solo asistente genérico es mediocre en todo. Un **agente por rol** carga solo el contexto de su área, se hace las preguntas correctas de esa disciplina y usa las tools de ese dominio. Es la diferencia entre "un ayudante" y "un equipo".

### 5.1 Conoce los agentes que ya trae el template

En `$WAT_ROOT/agents/` ya vienen ejemplos listos para adaptar:

| Archivo | Rol |
|---|---|
| `agents/agente-finanzas.md` | Números, flujo de caja, márgenes |
| `agents/agente-marketing.md` | Pauta, contenido, performance |
| `agents/agente-it.md` | Web, ERP, integraciones técnicas |
| `agents/agente-legal.md` | Revisión de contratos y riesgos |
| `agents/agente-operaciones.md` | Coordinación, agenda, administración |
| `agents/agente-aprendizaje.md` | El loop de mejora (ver Paso 7) |
| `agents/_TEMPLATE_agente.md` | Plantilla en blanco para crear los tuyos |

### 5.2 Empieza con 2 o 3, no con todos

Elige los 2-3 roles que más usas. Para cada uno, copia la plantilla y edítala:

```bash
cp "$WAT_ROOT/agents/_TEMPLATE_agente.md" "$WAT_ROOT/agents/agente-finanzas.md"
```

Cada agente sigue el **mismo esqueleto de 7 secciones** (no lo cambies; la consistencia es lo que hace predecible al sistema):

1. **Activación** — las frases que lo despiertan (ej. "activa al agente de finanzas").
2. **Persona** — su rol, su tono, y la pregunta central que **siempre** se hace.
3. **Al Activar — Cargar Contexto** — qué notas del vault lee (`$VAULT_ROOT/...`).
4. **Herramientas WAT / Funciones** — qué tools corre y para qué.
5. **Framework de Análisis** — los pasos con los que estructura su razonamiento.
6. **Alertas Automáticas** — semáforos con umbrales (verde/amarillo/rojo).
7. **Al Finalizar — Write-back con aprobación** — qué propone guardar en el vault; siempre pide OK antes de escribir.

### 5.3 Registrar la frase de activación

Para que Claude sepa cuándo despertar cada agente, agrega una tabla a tu `$VAULT_ROOT/CLAUDE.md`:

```markdown
### Activación de Agentes
| Frase gatillo | Agente | Skill |
|---|---|---|
| "activa al agente de finanzas" | Finanzas | agents/agente-finanzas.md |
| "activa al agente de marketing" | Marketing | agents/agente-marketing.md |
```

> **Por qué la frase importa:** es el "interruptor". Cuando dices la frase, Claude sabe a qué especialista pasarle el trabajo y con qué contexto.

### 5.4 Enchufarlos a Claude Code como subagentes

Para que Claude pueda **delegarle** trabajo a un agente (y que ese agente trabaje con su propio contexto, sin llenar tu conversación), cada agente necesita un archivo corto en `.claude/agents/`. Los 6 del template ya vienen enchufados (`.claude/agents/finanzas.md`, `marketing.md`, etc.). Para uno nuevo:

```bash
cp "$WAT_ROOT/agents/_TEMPLATE_subagente.md" "$WAT_ROOT/.claude/agents/ventas.md"
```

Llena su `name` y su `description` (qué hace y con qué frases se pide) y **reinicia Claude Code**: la lista de subagentes se lee al arrancar. Si lo creas con la sesión abierta, Claude dirá que no existe aunque el archivo esté bien.

**Salida esperada de este paso:** 2-3 agentes editados con tu realidad, enchufados en `.claude/agents/` y con sus frases de activación registradas en tu `CLAUDE.md`.

---

## Paso 6 — Tu primer workflow + tool (con aprobación)

**Qué haces:** escribir tu primer **workflow** (el SOP en markdown) y adaptar tu primer **tool** (el script que ejecuta), incluyendo el patrón de **guardar en el vault con aprobación humana**.

**Por qué:** aquí se cierra el triángulo WAT. El workflow dice el QUÉ, el agente decide el CRITERIO, el tool hace la EJECUCIÓN. Y la aprobación humana antes de escribir es lo que te mantiene en control.

### 6.1 Mira los ejemplos que ya trae el template

En `$WAT_ROOT/workflows/`:

- `workflows/example_api_report.md` — leer datos de una API y generar un reporte.
- `workflows/example_approval_queue.md` — el patrón de "cola de aprobación": Claude propone, tú apruebas, el tool ejecuta.
- `workflows/_TEMPLATE_workflow.md` — plantilla en blanco.

Un workflow tiene estas secciones: **Objetivo, Inputs requeridos, Prerrequisitos/Permisos, Secuencia de ejecución (pasos numerados con los tools), Salvaguardas, Outputs, y Errores conocidos y soluciones.**

### 6.2 Adapta un tool

Los tools que ya vienen:

| Tool | Para qué |
|---|---|
| `tools/config.py` | Carga el `.env` y expone las variables a los demás tools. **Todos** lo usan. |
| `tools/hello_tool.py` | Prueba de humo (Paso 3). |
| `tools/api_client.py` | Cliente base para llamar APIs (con reintentos y backoff). Adáptalo a tu integración. |
| `tools/write_vault_note.py` | Escribe una nota en el vault. Trae el patrón de aprobación. |
| `tools/md_to_pdf.py` | Convierte un markdown a PDF para deliverables. |

Para tu primer flujo real, adapta `tools/api_client.py` a la integración que conectaste en el Paso 4. Cambia la URL base y los campos que lees; la mecánica de reintentos ya está resuelta.

### 6.3 El patrón de aprobación (lo más importante)

Cuando un tool **escribe o publica** algo (una nota al vault, un post, un cambio en tu tienda), **nunca** debe hacerlo en silencio. El estándar de este framework:

- Por defecto, `--dry-run`: el tool **muestra** lo que haría, sin hacerlo.
- Solo con `--commit` explícito, ejecuta de verdad.
- `--max-per-run` limita cuántas cosas toca en una corrida (una red de seguridad).
- **Idempotencia:** correr el mismo comando dos veces no duplica el resultado.

Ejemplo con `write_vault_note.py`:

```bash
# 1) Ver qué escribiría (sin escribir nada):
python tools/write_vault_note.py --folder "10 Aprendizajes" --title "Prueba" --dry-run

# 2) Si te gusta, ejecutar de verdad:
python tools/write_vault_note.py --folder "10 Aprendizajes" --title "Prueba" --commit
```

> **Por qué:** el `--dry-run` por defecto es tu cinturón de seguridad. Ves exactamente qué va a pasar **antes** de que pase. Este es el mismo principio de la "regla de write-back" del vault: proponer → mostrar → OK → ejecutar.

**Salida esperada de este paso:** un workflow tuyo escrito, un tool adaptado a tu integración, y una nota guardada en el vault usando el patrón `--dry-run` → `--commit`.

---

## Paso 7 — Activar el loop de mejora

**Qué haces:** poner a trabajar al **agente de aprendizaje** para que cada falla se convierta en una mejora permanente documentada.

**Por qué:** un sistema que no aprende se estanca. El **loop de auto-mejora** es lo que hace que WAT sea más robusto con el tiempo en lugar de más frágil. Cada error que resuelves hoy es un error que **nunca** vuelve a costarte tiempo.

### El loop, en 5 pasos

Cuando algo se rompe (un tool falla, una API te da error, un permiso faltaba):

1. **Identifica qué se rompió** — lee el mensaje de error completo, no solo la última línea.
2. **Arregla el tool** — corrige el script. (Si usa API de pago o créditos, confirma antes de reintentar.)
3. **Verifica que el arreglo funciona** — vuelve a correrlo y comprueba.
4. **Actualiza el workflow** — documenta el hallazgo en la tabla de "Errores conocidos y soluciones" del workflow, para que no se repita.
5. **Guarda el aprendizaje** — escribe una nota en `$VAULT_ROOT/10 Aprendizajes/` (con aprobación).

### Cómo lo usas

El `agents/agente-aprendizaje.md` está diseñado para esto. Actívalo cuando quieras cerrar el ciclo:

> "Activa al agente de aprendizaje. ¿Qué aprendimos hoy y qué deberíamos documentar?"

El agente revisa lo que pasó en la sesión, **propone** qué escribir en `10 Aprendizajes/` y qué actualizar en los workflows, te lo **muestra**, y solo escribe cuando das el **OK**.

> **Lo que nadie te cuenta:** este es el paso que casi todos se saltan, y es el que más valor compuesto genera. Un sistema de 3 meses con el loop activo es dramáticamente más capaz que uno sin él, aunque hayan empezado igual. La memoria del vault + los workflows corregidos = un negocio que **se documenta solo**.

**Salida esperada de este paso:** el agente de aprendizaje activo, al menos un aprendizaje guardado en `10 Aprendizajes/`, y un workflow con su tabla de errores actualizada.

---

## Extra (Mac) — Ver tu uso en vivo con Órbita

**Qué haces:** instalar **Órbita**, una isla en el notch del Mac que te muestra cuánto te queda de tu ventana de uso de Claude Code, a qué ritmo vas, qué hacen tus sesiones y qué agentes están trabajando.

**Por qué:** cuando delegas trabajo a varios agentes, el recurso escaso pasa a ser tu **cupo de uso**. Verlo de reojo te deja decidir antes de quedarte sin él, y te avisa cuando una sesión espera tu aprobación.

```bash
tools/orbita/install.sh
```

Luego abre una sesión **nueva** de Claude Code. Para verla sin instalar nada, abre `tools/orbita/island.html` en Chrome (modo demo). Todo el detalle, incluida la privacidad y cómo desinstalarla: [ORBITA.md](./ORBITA.md).

---

## Ya está — ¿y ahora qué?

Tienes el esqueleto completo: memoria (vault), cerebro (agentes), instrucciones (workflows) y músculo (tools), con una integración conectada y el loop de mejora andando.

**El siguiente movimiento es sumar valor cruzando fuentes.** Conecta una segunda integración (vuelve al [Paso 4](#paso-4--conectar-tu-primera-integración) y a [MCP-INTEGRATIONS.md](./MCP-INTEGRATIONS.md)), y empieza a hacer preguntas que **antes** eran imposibles porque los datos vivían en silos separados: *"¿Qué campaña de pauta trajo los pedidos más rentables este mes?"* — cruzando Meta Ads + Shopify + tus márgenes en el vault.

Ese cruce, en una sola fuente de verdad, es todo el punto del WAT framework.

---

### Referencias oficiales

- Claude Code — <https://docs.claude.com/en/docs/claude-code>
- VS Code — <https://code.visualstudio.com/docs>
- Obsidian — <https://help.obsidian.md/>
- Guía de integraciones de este repo — [MCP-INTEGRATIONS.md](./MCP-INTEGRATIONS.md)

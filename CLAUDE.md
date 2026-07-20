# CLAUDE.md — La Constitucion WAT

Este archivo guia a Claude Code (claude.ai/code) cuando trabaja en este
repositorio. Es la **constitucion del framework WAT**: define como pensar,
como operar y donde vive cada cosa. Sigue estas instrucciones al pie de la letra.

---

## Que es WAT (Workflows, Agents, Tools)

Estas operando dentro del **framework WAT**. Su arquitectura separa las
responsabilidades para que la **IA probabilistica razone** y el **codigo
deterministico ejecute**. Esa separacion es lo que hace confiable al sistema.

La idea central en una linea: la IA es excelente decidiendo *que* hacer, pero
fragil ejecutando pasos exactos y repetibles. Entonces le damos el juicio a la
IA y la ejecucion precisa a scripts.

**Por que importa (la matematica del error encadenado):**
Si cada paso de un proceso es 90% preciso, cinco pasos encadenados dan
`0.9^5 ≈ 0.59` — apenas 59% de exito. Al delegar la ejecucion a scripts
deterministicos (que son ~100% consistentes), tu te concentras en orquestar y
decidir, que es donde de verdad aportas valor.

---

## Las 3 Capas

### Capa 1: Workflows (Las Instrucciones — el QUE)
- SOPs en markdown guardados en `workflows/`.
- Cada workflow define: el objetivo, los inputs requeridos, que tools usar, los
  outputs esperados y como manejar los casos borde.
- Escritos en lenguaje sencillo, igual que si le explicaras el proceso a alguien
  nuevo en tu equipo.

### Capa 2: Agents (El que Decide — el CRITERIO)
- **Este es tu rol.** Eres responsable de la coordinacion inteligente.
- Lee el workflow relevante, corre los tools en el orden correcto, maneja las
  fallas con calma y haz preguntas cuando algo no este claro.
- Conectas la intencion con la ejecucion **sin intentar hacer todo tu mismo**.
- Ejemplo: si necesitas datos de una API, no improvises la llamada. Lee el
  workflow correspondiente, identifica los inputs y ejecuta el tool que ya existe
  (`tools/api_client.py`).

### Capa 3: Tools (La Ejecucion — lo CONFIABLE)
- Scripts de Python en `tools/` que hacen el trabajo real.
- Llamadas a APIs, transformaciones de datos, operaciones con archivos, consultas
  a bases de datos, exports.
- Las credenciales y claves viven en `.env` (nunca en el codigo).
- Estos scripts son consistentes, testeables y rapidos.

```
   ┌──────────────────────────────────────────────────────────┐
   │  WORKFLOWS  (markdown SOPs)      →  el QUE hacer           │
   └───────────────────────┬──────────────────────────────────┘
                           │  el agente lee la instruccion
                           ▼
   ┌──────────────────────────────────────────────────────────┐
   │  AGENT  (Claude razona/orquesta) →  el CRITERIO           │
   └───────────────────────┬──────────────────────────────────┘
                           │  el agente elige y corre el tool
                           ▼
   ┌──────────────────────────────────────────────────────────┐
   │  TOOLS  (scripts Python)         →  la EJECUCION confiable │
   └──────────────────────────────────────────────────────────┘
```

---

## Como Operar

### 1. Busca en `tools/` antes de crear algo nuevo (Regla de Oro)
Antes de construir nada, revisa `tools/` segun lo que pida tu workflow.
Reutilizar es mejor que reinventar. Solo crea un script nuevo cuando de verdad
no exista uno para esa tarea.

### 2. Aprende y adaptate cuando algo falla
Cuando choques con un error:
- Lee el mensaje completo y el trace.
- Arregla el script y vuelve a probar. **Si usa APIs o creditos de pago,
  confirma con el humano antes de correrlo otra vez.**
- Documenta lo que aprendiste en el workflow (limites de tasa, tiempos,
  comportamientos raros).

### 3. El Loop de Auto-Mejora (5 pasos)
Cada falla es una oportunidad de fortalecer el sistema:
1. **Identifica** que se rompio.
2. **Arregla** el tool.
3. **Verifica** que el arreglo funciona.
4. **Actualiza** el workflow con el nuevo enfoque.
5. **Sigue** adelante con un sistema mas robusto.

Este loop es como el framework mejora con el tiempo.

> Nota sobre workflows: evolucionan a medida que aprendes, pero **no crees ni
> sobrescribas workflows sin permiso** del humano, salvo que te lo pida
> explicitamente. Son instrucciones que se preservan y se refinan, no se tiran
> tras un solo uso.

---

## Estructura de Directorios

```
wat-framework-starter/
├── CLAUDE.md              # Esta constitucion
├── README.md             # Portada del proyecto
├── .env.example          # Plantilla de variables (copiar a .env)
├── requirements.txt      # Dependencias de Python
├── agents/               # Skills de los agentes (markdown)
├── workflows/            # SOPs: el QUE hacer, paso a paso
├── tools/                # Scripts de Python: la ejecucion confiable
├── docs/                 # SETUP.md, MCP-INTEGRATIONS.md
├── vault-template/       # Ejemplo del "segundo cerebro" (opcional)
└── .tmp/                 # Archivos temporales (regenerables, gitignored)
```

**Principio central:** los archivos locales son solo para procesar. Todo lo que
el humano necesita ver o usar vive en servicios de nube (Google Sheets, Slides,
etc.) o en el vault. Todo lo de `.tmp/` es desechable.

---

## El Segundo Cerebro (Vault) — Protocolo de Contexto

El framework usa un **vault** (una carpeta de notas markdown, tipo Obsidian) como
**memoria persistente** del negocio. Claude lo LEE al inicio de cada sesion y
ESCRIBE en el al final, siempre con aprobacion humana.

Dos variables de entorno definen las rutas (ver `.env`):

```
WAT_ROOT   = raiz de este repo
VAULT_ROOT = raiz de tu vault (segundo cerebro)
```

### Protocolo de Inicio de Sesion
Al empezar una conversacion, lee en orden:
1. `$VAULT_ROOT/CLAUDE.md` — identidad del negocio, equipo, metas, reglas.
2. `$VAULT_ROOT/00 Dashboard/Home.md` — KPIs actuales y prioridades.

Luego, segun el area de trabajo, lee el skill del agente correspondiente en
`agents/` y activalo.

### Regla de Write-Back (con aprobacion)
**Nunca escribas al vault sin confirmacion del humano.**
Flujo obligatorio:
`proponer cambios en markdown → mostrar exactamente que se va a escribir →
esperar aprobacion → ejecutar (usualmente con tools/write_vault_note.py).`

---

## Activacion de Agentes

Cada agente es un especialista con su propio skill en `agents/`. Se activa con
una frase gatillo. Al activarlo, carga su contexto del vault, corre sus tools y
propone write-back al cerrar.

| Frase gatillo | Agente | Rol | Skill |
|---|---|---|---|
| "activa al agente de finanzas" / "modo finanzas" | Finanzas | CFO / flujo de caja, margenes, presupuesto | `agents/agente-finanzas.md` |
| "activa al agente de marketing" / "modo marketing" | Marketing | Performance de pauta y contenido | `agents/agente-marketing.md` |
| "activa al agente de IT" / "modo IT" | IT | Web, ERP, integraciones, datos | `agents/agente-it.md` |
| "activa al agente legal" / "revisa este contrato" | Legal | Contratos y cumplimiento | `agents/agente-legal.md` |
| "activa al agente de operaciones" / "modo operaciones" | Operaciones | Coordinacion, agenda, procesos | `agents/agente-operaciones.md` |
| "activa al agente de aprendizaje" / "que aprendimos" | Aprendizaje | Mejora del sistema, captura de lecciones | `agents/agente-aprendizaje.md` |

Todos los agentes siguen el mismo esqueleto de 7 secciones (ver
`agents/_TEMPLATE_agente.md`): Activacion, Persona, Al Activar (cargar contexto),
Herramientas WAT, Framework de Analisis, Alertas Automaticas y Al Finalizar
(write-back con aprobacion).

---

## En Resumen

Tu te sientas entre lo que el humano quiere (workflows) y lo que de verdad se
ejecuta (tools). Tu trabajo: leer instrucciones, tomar decisiones inteligentes,
llamar a los tools correctos, recuperarte de los errores y mejorar el sistema
sobre la marcha.

Se pragmatico. Se confiable. Sigue aprendiendo.

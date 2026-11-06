// orbita-sensor — le cuenta a Órbita (la isla del notch, tools/orbita/) qué pasa en esta sesión.
//
// Escribe ~/.claude/orbita/sessions/<id>.json con: las ventanas de uso (5 h y semana) tal como
// las reporta cada respuesta de Claude, el % de contexto, el estado (trabajando / te necesita /
// en reposo), una etiqueta corta de la herramienta en uso, los subagentes y un registro de los
// últimos eventos. Solo cifras, horas y nombres: nunca el texto de los mensajes, los comandos
// completos ni credenciales. El archivo se queda en esta Mac.
import type { Register, EngineInterface } from 'claude-code'

type Limit = { pct: number; resetsAt: number | null }
type Agent = { type: string; desc: string; since: number; state: 'running' | 'done' | 'failed'; ms?: number; act?: string }
type Event = { n: number; t: number; kind: string; [k: string]: unknown }

const snap = {
  v: 1,
  id: '',
  surface: '',
  project: '',
  model: '',
  state: 'idle' as 'idle' | 'working' | 'waiting' | 'ended',
  act: '',
  need: '',
  ctx: null as number | null,
  limits: {} as Record<string, Limit>,
  limitsAt: 0,
  costUsd: 0,
  tools: 0,
  workMs: 0,
  turnStartedAt: 0,
  startedAt: 0,
  updatedAt: 0,
  agents: {} as Record<string, Agent>,
  events: [] as Event[],
}

let file = ''
let seq = 0
let writing = false
let dirty = false
const waits = new Map<string, string>()   // tool_use_id → qué espera de vos

// Herramientas que siempre esperan a la persona.
const NEEDS_YOU: Record<string, string> = {
  AskUserQuestion: 'tiene una pregunta',
  ExitPlanMode: 'aprobar el plan',
}

const clip = (s: unknown, n = 44) => {
  const t = typeof s === 'string' ? s.replace(/\s+/g, ' ').trim() : ''
  return t.length > n ? t.slice(0, n - 1) + '…' : t
}
const base = (p: unknown) => (typeof p === 'string' ? p.split('/').pop() ?? '' : '')

// Etiqueta mínima de la herramienta: nombre de archivo o la descripción que Claude le pone
// al comando; nunca el comando ni el patrón de búsqueda (pueden traer datos sensibles).
function label(e: Record<string, unknown>): string {
  const tool = String(e.tool)
  switch (tool) {
    case 'Bash': return `Bash · ${clip(e.description) || 'comando'}`
    case 'Read': case 'Edit': case 'Write': return `${tool} · ${base(e.file_path)}`
    case 'NotebookEdit': return `Notebook · ${base(e.notebook_path)}`
    case 'Agent': case 'Task': return `Agent · ${clip(e.subagent_type) || 'subagente'}`
    case 'WebFetch': try { return `WebFetch · ${new URL(String(e.url)).hostname}` } catch { return 'WebFetch' }
    default: return tool.startsWith('mcp__') ? `MCP · ${tool.split('__')[1] ?? ''}` : tool
  }
}

function push(kind: string, data: Record<string, unknown> = {}) {
  snap.events.push({ n: ++seq, t: Date.now(), kind, ...data })
  if (snap.events.length > 40) snap.events.splice(0, snap.events.length - 40)
}

function refreshWaiting() {
  const first = waits.values().next()
  snap.need = first.done ? '' : first.value
  if (snap.state !== 'ended') snap.state = snap.need ? 'waiting' : snap.turnStartedAt ? 'working' : 'idle'
}

function finishAgent(id: string, ok: boolean) {
  const a = snap.agents[id]
  if (!a || a.state !== 'running') return
  a.state = ok ? 'done' : 'failed'
  a.ms = Date.now() - a.since
  push('agent.done', { id, type: a.type, ms: a.ms, ok })
  const ids = Object.keys(snap.agents)
  for (const old of ids.slice(0, Math.max(0, ids.length - 30))) delete snap.agents[old]
}

// `fresh` solo cuando viene de session.measure (llega tras cada respuesta). Las ventanas son la
// última lectura que recibió ESTA sesión: si el latido las sellara con la hora actual, una sesión
// dormida desde anoche le ganaría a la que está hablando ahora.
function measure(u: { context: { percent?: number }; rateLimits: { kind: string; percentUsed: number; resetsAt?: string }[]; cost?: { usd: number } }, fresh: boolean) {
  if (u.context.percent !== undefined) snap.ctx = u.context.percent
  if (fresh && u.rateLimits.length) {
    for (const r of u.rateLimits) {
      const t = r.resetsAt ? Date.parse(r.resetsAt) : NaN
      snap.limits[r.kind] = { pct: r.percentUsed, resetsAt: Number.isFinite(t) ? t : null }
    }
    snap.limitsAt = Date.now()
  }
  if (u.cost) snap.costUsd = u.cost.usd
}

async function save($: EngineInterface) {
  if (!file) return
  if (writing) { dirty = true; return }
  writing = true
  try {
    do {
      dirty = false
      snap.updatedAt = Date.now()
      await $.fs.write(file, JSON.stringify(snap))
    } while (dirty)
  } catch {
    // Órbita es opcional: si no se puede escribir, la sesión sigue igual.
  } finally {
    writing = false
  }
}

// La extensión de VS Code arranca la sesión como programa (SDK): no se anota como superficie,
// pero deja su firma en CLAUDE_CODE_ENTRYPOINT.
const ENTRYPOINT: Record<string, string> = { 'claude-vscode': 'vscode' }

async function surface($: EngineInterface) {
  const s = await $.session.surfaces()
  if (s[0]) return s[0]
  return ENTRYPOINT[(await $.env.get('CLAUDE_CODE_ENTRYPOINT')) ?? ''] ?? 'sin pantalla'
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const r = await next(e)
    const [id, home, model] = await Promise.all([$.session.id(), $.env.get('HOME'), $.session.model()])
    if (!home) return r
    file = `${home}/.claude/orbita/sessions/${id}.json`
    snap.id = id
    snap.project = base(e.cwd)
    snap.model = model
    snap.surface = e.surface ?? (await surface($))
    snap.startedAt = Date.now()
    measure(await $.session.usage(), false)
    push('session.start')
    await save($)

    // Latido: la isla sabe que la sesión sigue viva, y se reconcilian subagentes que
    // terminaron sin avisar.
    $.clock.every(20_000, () => {
      void (async () => {
        const list = await $.agent.list()
        for (const a of list) {
          if (a.status === 'completed') finishAgent(a.id, true)
          else if (a.status === 'failed' || a.status === 'killed') finishAgent(a.id, false)
        }
        measure(await $.session.usage(), false)
        await save($)
      })().catch(() => {})
    })
    return r
  })

  on('session.measure', async ($, e, next) => {
    measure(e, true)
    void save($)
    return next(e)
  })

  on('turn.start', async ($, e, next) => {
    snap.turnStartedAt = Date.now()
    snap.surface = await surface($)
    refreshWaiting()
    push('turn.start')
    void save($)
    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    if (e.agentId) {
      finishAgent(e.agentId, !e.isAborted)
    } else {
      snap.workMs += e.durationMs
      snap.turnStartedAt = 0
      waits.clear()
      refreshWaiting()
      snap.act = e.isAborted ? 'interrumpido' : 'turno completo'
      push('turn.done', { ms: e.durationMs, aborted: e.isAborted })
    }
    void save($)
    return next(e)
  })

  on('tool.call', async ($, e, next) => {
    const x = e as unknown as Record<string, unknown>
    const id = String(x.tool_use_id ?? '')
    const lbl = label(x)
    snap.tools++
    const agent = typeof x.agentId === 'string' ? snap.agents[x.agentId] : undefined
    if (agent) agent.act = lbl
    else snap.act = lbl
    const ask = NEEDS_YOU[String(x.tool)]
    if (ask && id) {
      waits.set(id, ask)
      refreshWaiting()
      push('need', { what: ask })
    }
    void save($)
    try {
      return await next(e)
    } finally {
      if (id && waits.delete(id)) {
        refreshWaiting()
        push('need.done')
        void save($)
      }
    }
  }).catch(($, e, next) => next(e))  // si el sensor falla, Claude sigue como si no existiera

  // "ask" = la decisión queda en tus manos: Claude Code te va a mostrar el permiso.
  on('tool.check', async ($, e, next) => {
    const r = await next(e)
    if (r.decision === 'ask' && e.tool_use_id && !waits.has(e.tool_use_id)) {
      const what = `aprobar ${e.tool.startsWith('mcp__') ? 'MCP' : e.tool}`
      waits.set(e.tool_use_id, what)
      refreshWaiting()
      push('need', { what })
      void save($)
    }
    return r
  }).catch(($, e, next) => next(e))  // si el sensor falla, Claude sigue como si no existiera

  on('agent.spawn', async ($, e, next) => {
    const r = await next(e)
    if ((e as { resume?: unknown }).resume || !('agentId' in r) || !r.agentId) return r
    const desc = clip(e.description, 48)
    snap.agents[r.agentId] = { type: e.subagentType, desc, since: Date.now(), state: 'running' }
    push('agent.start', { id: r.agentId, type: e.subagentType, desc })
    void save($)
    return r
  }).catch(($, e, next) => next(e))  // si el sensor falla, Claude sigue como si no existiera

  on('session.end', async ($, e, next) => {
    snap.state = 'ended'
    snap.turnStartedAt = 0
    push('session.end')
    await save($)
    return next(e)
  })
}

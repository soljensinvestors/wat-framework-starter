# 09 Skills — Personas Activables

Aqui viven las **skills**: personas especializadas que Claude puede "activar"
para trabajar un area concreta del negocio (finanzas, marketing, IT, legal,
operaciones, aprendizaje del sistema).

Activar una skill significa: Claude **carga el contexto** de esa persona (su rol,
sus reglas, que notas del vault leer y que tools correr) y responde desde ese
criterio hasta que se cambie de modo.

## Fuente de Verdad: `$WAT_ROOT/agents/`

> **Importante:** las definiciones maestras de cada persona **no viven aqui**.
> Viven en el repo, en `$WAT_ROOT/agents/`:
>
> - `agents/agente-finanzas.md`
> - `agents/agente-marketing.md`
> - `agents/agente-it.md`
> - `agents/agente-legal.md`
> - `agents/agente-operaciones.md`
> - `agents/agente-aprendizaje.md`
> - `agents/_TEMPLATE_agente.md` (plantilla para crear las tuyas)
>
> Esta carpeta del vault es solo el **punto de activacion**: copia o enlaza aqui
> el archivo del agente que quieras usar, o simplemente pidele a Claude que lea la
> ruta en `$WAT_ROOT/agents/`. Manten una sola fuente de verdad para no terminar
> con dos versiones distintas de la misma persona.

## Como Activar una Skill

Frases gatillo tipicas (cada agente define las suyas en su seccion `## Activacion`):

- "activa al agente de finanzas" / "modo finanzas"
- "activa al agente de marketing" / "modo marketing"
- "activa al agente de operaciones"
- ...

Al recibir el gatillo, Claude:
1. Lee `$VAULT_ROOT/CLAUDE.md` y `$VAULT_ROOT/00 Dashboard/Home.md` (contexto base).
2. Lee la definicion de la persona en `$WAT_ROOT/agents/agente-<area>.md`.
3. Carga las notas del vault que ese agente indique en su seccion
   *"Al Activar — Cargar Contexto"*.
4. Opera desde ese rol, corriendo los tools que correspondan.

## Crear tu Propia Skill

1. Copia `$WAT_ROOT/agents/_TEMPLATE_agente.md`.
2. Renombralo como `agente-<tu-area>.md`.
3. Completa las 7 secciones del esqueleto (Activacion, Persona, Al Activar,
   Herramientas WAT, Framework de Analisis, Alertas Automaticas, Al Finalizar).
4. Enlazala o mencionala aqui para tenerla a la mano.

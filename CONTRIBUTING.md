# Guia de Contribucion

Gracias por tu interes en mejorar el **WAT Framework Starter**. Este es un kit
de arranque generico y publico: la meta es que cualquier emprendedor pueda
clonarlo y operar su negocio con Claude Code. Toda contribucion deberia
mantenerlo **generico, seguro y facil de entender para no-programadores**.

---

## Como proponer una mejora

1. Haz un fork del repositorio y crea una rama descriptiva
   (`fix/tool-timeout`, `feat/agente-soporte`).
2. Haz tus cambios siguiendo las convenciones de abajo.
3. Abre un Pull Request explicando **el problema** y **como lo resuelve tu cambio**.
4. Si tu cambio nace de un error real que encontraste, describelo: es justo el
   tipo de aprendizaje que el framework busca capturar.

Para cambios grandes, abre primero un Issue para discutir el enfoque.

---

## Reglas de oro (no negociables)

- **Nada de datos reales.** Sin nombres propios, cifras de dinero, metas,
  IDs de cuentas, tokens ni logica propietaria. Usa placeholders como
  `[tu empresa]`, `[tu meta]`, `[tu producto]`.
- **Sin secretos.** Toda credencial se lee desde variables de entorno via
  `.env` (nunca escrita en el codigo). Si agregas una variable nueva,
  documentala en `.env.example`.
- **Marca-neutral.** Sin colores, logos ni identidad de ninguna marca.
- **Espanol** como idioma principal en docs y comentarios.

---

## Estilo

**Codigo Python**
- Compatible con Python 3.9+.
- Cada tool: shebang, docstring con `Usage:`, `argparse`, carga de `.env` via
  `tools/config.py`, salida JSON a `$WAT_ROOT/.tmp/`, resumen legible por
  consola y codigos de salida claros.
- Si el tool escribe o publica algo, incluye `--dry-run` por defecto y exige
  `--commit` explicito para ejecutar de verdad.
- Comentarios en espanol, nombres de variables claros.

**Markdown (workflows y agentes)**
- Sigue las plantillas: `workflows/_TEMPLATE_workflow.md` y
  `agents/_TEMPLATE_agente.md`.
- Frases cortas, pasos numerados, tablas para errores conocidos.

---

## Que es un buen Tool

- Hace **una** cosa deterministica y la hace bien (una llamada a API, una
  transformacion, un export).
- Es idempotente cuando escribe (correrlo dos veces no duplica).
- Falla ruidosamente y explica el error.
- Se puede probar solo, sin el modelo.

## Que es un buen Agent

- Tiene las **7 secciones** del esqueleto (Activacion, Persona, Al Activar,
  Herramientas, Framework de Analisis, Alertas, Al Finalizar).
- Razona y orquesta; **no** reimplementa lo que ya hace un tool.
- Lee contexto del vault al activar y propone write-back con aprobacion al cerrar.

## Que es un buen Workflow

- Tiene Objetivo, Inputs, Secuencia de ejecucion con los tools nombrados,
  Salvaguardas, Outputs y una tabla de Errores conocidos.
- Es lo bastante claro para que alguien que no escribio el codigo lo ejecute.

---

## Codigo de conducta

Se amable y constructivo. Este proyecto existe para bajar la barrera de entrada
a la automatizacion con IA; trata a cada persona como si fuera su primer dia
programando (porque puede serlo).

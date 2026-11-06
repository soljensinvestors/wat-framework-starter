---
name: cierre-de-sesion
description: Cierra una sesión de trabajo guardando lo aprendido en el vault (segundo cerebro) CON aprobación del humano. Úsala cuando digan "cerremos", "cierre de sesión", "guarda lo que aprendimos", "anota esto en el vault", o al terminar una tarea larga donde se descubrió algo nuevo o algo falló.
---

# Cierre de sesión

**Objetivo:** que lo aprendido hoy quede escrito donde la próxima sesión lo va a leer, sin
escribir nada que el humano no haya aprobado.

## Pasos

1. **Recolecta** de esta conversación (no inventes nada):
   - decisiones tomadas,
   - cifras nuevas, cada una con su fuente,
   - errores, con su causa raíz y la solución que quedó,
   - pendientes, con dueño y fecha.
2. **Clasifica** cada punto en su lugar:

   | Qué | Dónde |
   |---|---|
   | KPI o estado del negocio | `$VAULT_ROOT/00 Dashboard/Home.md` |
   | Error + solución permanente | `$VAULT_ROOT/10 Aprendizajes/Errores-Documentados.md` |
   | Mejora propuesta | `$VAULT_ROOT/10 Aprendizajes/Mejoras-Pendientes.md` |
   | Lo que pasó hoy, en una línea | `$VAULT_ROOT/log.md` (solo se agrega al final) |
   | Cambio en cómo se hace un proceso | el workflow en `workflows/` (pide permiso antes de editarlo) |

3. **Muestra** el texto exacto que vas a escribir, archivo por archivo. Nada de "voy a
   actualizar el dashboard": el texto literal.
4. **Espera el OK.** Si el humano corrige algo, ajústalo y vuelve a mostrarlo.
5. **Escribe solo lo aprobado.** Para una nota nueva a partir de datos, usa
   `tools/write_vault_note.py` (primero con `--dry-run`). Para agregar a un archivo que ya
   existe, edítalo directamente.
6. **Confirma** con la lista de archivos que tocaste.

## Reglas

- **Nada sensible al vault:** ni contraseñas, ni tokens, ni datos personales de clientes
  (identificaciones, teléfonos, correos).
- Si no hubo nada nuevo, dilo y no escribas nada.
- Un error sin causa raíz no se documenta como "resuelto": queda en Mejoras-Pendientes.

# Seguridad y datos delicados

> **Para qué es esto:** reglas cortas para trabajar con Claude Code sin filtrar llaves ni
> datos de tus clientes. Están también, resumidas, al inicio del `CLAUDE.md`, así que
> Claude las lee en cada sesión.

## La verdad de base (no la olvides)

Claude Code corre en tu computadora, **pero el modelo (Claude) corre en la nube.** Todo lo
que Claude lee o recibe viaja cifrado a los servidores de Anthropic para procesarse.
"Trabajar local" **no** significa que los datos se queden en tu computadora. Por eso estas
reglas.

**Revisa tu plan y tu ajuste de privacidad** en claude.ai → Settings → Privacy. En planes
personales, la opción de usar tus conversaciones para mejorar los modelos cambia cuánto
tiempo se guardan (con la opción apagada, 30 días al momento de escribir esto). Los planes
comerciales (Team, Enterprise, API) no entrenan con tus datos por defecto. Verifica siempre
la política vigente.

---

## Las 6 reglas

### 1. Los secretos viven solo en `.env`, nunca en el chat
- Las llaves, tokens y contraseñas los pegas **tú, directamente en `.env`**.
- **Nunca** pegues el valor de un secreto en la conversación: viajaría a la nube y quedaría
  guardado en el historial local en texto plano.
- Claude trabaja **solo con el nombre** de la variable (ej. `META_ACCESS_TOKEN`); los scripts
  leen el valor en tu computadora al momento de correr.
- Claude no debe imprimir, mostrar ni copiar `.env`, `credentials.json`, `token.json` ni
  ningún archivo de credenciales.

### 2. Esos archivos nunca se comparten
`.env`, `credentials.json`, `token.json`, `service_account.json`, `*.pem`, `*.key`, `*.p12`.
Ya están en `.gitignore`: no los saques de ahí.

### 3. Antes de compartir cualquier carpeta, escanéala
```bash
python3 tools/security_scan.py                # escanea este repo
python3 tools/security_scan.py ~/otra/carpeta # o cualquier otra carpeta
python3 tools/security_scan.py --pii          # además cuenta correos e identificaciones
```
Si sale algún 🔴 **crítico**, no se comparte. El escáner muestra lo que encuentra **ya
redactado**, para no volver a filtrarlo en el reporte.

### 4. Lo más delicado se procesa en tu computadora
Cuando se pueda, procesa los datos sensibles **sin mandarlos a la nube**. Ejemplo: transcribir
notas de voz de clientes con un modelo local (Whisper) en vez de pegarlas en el chat.

### 5. Minimiza y redacta
- Dale a Claude **solo lo necesario** para la tarea: una muestra, no la base completa.
- En los entregables, **redacta** lo que no aporte: identificaciones, teléfonos, correos.
- Si una identificación sirve como llave para cruzar datos, mejor conviértela en un código
  (hash) antes de usarla.

### 6. Datos regulados de terceros: otra cuenta, otras reglas
Si los datos son de un banco, de una entidad de gobierno o son datos personales protegidos
por ley (secreto bancario, leyes de protección de datos, GDPR), **no los proceses en una
cuenta personal.** Eso requiere un plan comercial con acuerdo de procesamiento de datos y el
visto bueno de tu asesor legal.

---

## Higiene recomendada en Claude Code

En `~/.claude/settings.json` (afecta a todos tus proyectos):

```json
{
  "cleanupPeriodDays": 7,
  "env": {
    "DISABLE_TELEMETRY": "1",
    "DISABLE_ERROR_REPORTING": "1",
    "CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY": "1"
  }
}
```

- `cleanupPeriodDays`: cuántos días se guardan las conversaciones en tu computadora.
- Las variables de `env` apagan la telemetría, los reportes de error y las encuestas.

Si ese archivo ya existe, **agrega** estas claves; no lo reemplaces completo.

## Si una llave ya se filtró

1. **Rótala** (genera una nueva y revoca la vieja) en el panel del servicio.
2. Pega la nueva en `.env`.
3. Si estuvo en un repo, rotarla es obligatorio: borrar el commit no alcanza, porque la
   historia de git y las copias ya la tienen.

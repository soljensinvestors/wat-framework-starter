#!/usr/bin/env bash
# Instala Órbita en tu Mac en un solo paso:
#   1) compila la app en ~/Applications/Orbita.app (build.sh, sin Xcode),
#   2) la deja arrancando sola al iniciar sesión (LaunchAgent; si se cae, se levanta),
#   3) conecta el sensor a Claude Code (CLAUDE_CODE_PLUGIN_DIRS en ~/.claude/settings.json,
#      con respaldo previo del archivo).
#
# Uso:
#   tools/orbita/install.sh              instala o actualiza
#   tools/orbita/install.sh --uninstall  la quita (app, arranque y sensor)
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$HOME/Applications/Orbita.app"
LABEL="com.wat.orbita"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
DATA="$HOME/.claude/orbita"
SETTINGS="$HOME/.claude/settings.json"
SENSOR="$HERE/sensor"
DOMAIN="gui/$(id -u)"

[[ "$(uname)" == "Darwin" ]] || { echo "Órbita es solo para Mac."; exit 1; }

# Agrega (set) o quita (unset) el sensor de ~/.claude/settings.json sin tocar lo demás.
sensor_setting() {
  python3 - "$1" "$SETTINGS" "$SENSOR" <<'PY'
import json, os, shutil, sys, time
action, path, sensor = sys.argv[1:4]
key = "CLAUDE_CODE_PLUGIN_DIRS"
manual = f'  "env": {{ "{key}": "{sensor}" }}'
data = {}
if os.path.exists(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except ValueError:
        print(f"⚠️  No pude leer {path} (¿JSON con comentarios?). Agregá a mano:\n{manual}")
        sys.exit(0)
env = data.setdefault("env", {})
current = env.get(key)
if action == "set":
    if current == sensor:
        print("✓ El sensor ya estaba conectado a Claude Code.")
        sys.exit(0)
    if current:
        print(f"⚠️  {key} ya apunta a otra carpeta ({current}). No la toqué;")
        print(f"   sumá la del sensor a mano:\n{manual}")
        sys.exit(0)
    env[key] = sensor
else:
    if current != sensor:
        sys.exit(0)
    del env[key]
    if not env:
        del data["env"]
if os.path.exists(path):
    backup = f"{path}.bak-orbita-{time.strftime('%Y%m%d-%H%M%S')}"
    shutil.copy2(path, backup)
    print(f"  respaldo de tu configuración: {backup}")
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "w", encoding="utf-8") as fh:
    json.dump(data, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print("✓ Sensor " + ("conectado a" if action == "set" else "desconectado de") + " Claude Code.")
PY
}

if [[ "${1:-}" == "--uninstall" ]]; then
  launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
  rm -f "$PLIST"
  rm -rf "$APP"
  sensor_setting unset
  echo "✓ Órbita desinstalada. Tus datos locales siguen en $DATA (borralos si querés)."
  exit 0
fi

command -v swiftc >/dev/null || {
  echo "Falta el compilador de Swift. Instalá las Command Line Tools con:"
  echo "  xcode-select --install"
  echo "y volvé a correr este script."
  exit 1
}

echo "→ Compilando Órbita…"
"$HERE/build.sh" "$APP" >/dev/null
echo "✓ App lista en $APP"

mkdir -p "$DATA/sessions" "$(dirname "$PLIST")"
cat > "$PLIST" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<!-- Órbita: la isla del notch que monitorea Claude Code. Arranca al iniciar sesión;
     si se cae se levanta sola, y si la cerrás con ⏻ se queda cerrada hasta el próximo inicio. -->
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>$APP/Contents/MacOS/Orbita</string></array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><dict><key>SuccessfulExit</key><false/></dict>
  <key>ProcessType</key><string>Interactive</string>
  <key>StandardErrorPath</key><string>$DATA/orbita.log</string>
</dict>
</plist>
PLIST
launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
launchctl bootstrap "$DOMAIN" "$PLIST"
echo "✓ Órbita arranca sola al iniciar sesión (y ya está corriendo)."

sensor_setting set

echo
echo "Listo. Abrí una sesión NUEVA de Claude Code: las que ya estaban abiertas no tienen el sensor."
echo "Mientras tanto, la isla dice «esperando datos del sensor»."

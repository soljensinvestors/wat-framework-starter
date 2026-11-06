#!/usr/bin/env bash
# Compila Órbita como app de macOS con las Command Line Tools (no hace falta Xcode).
# Uso: tools/orbita/build.sh [ruta/Orbita.app]   (por defecto ~/Applications/Orbita.app)
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
APP="${1:-$HOME/Applications/Orbita.app}"

rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"

swiftc -O -swift-version 5 "$HERE/Orbita.swift" -o "$APP/Contents/MacOS/Orbita" \
  -framework Cocoa -framework WebKit
cp "$HERE/island.html" "$APP/Contents/Resources/"

cat > "$APP/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleIdentifier</key><string>com.wat.orbita</string>
  <key>CFBundleName</key><string>Órbita</string>
  <key>CFBundleExecutable</key><string>Orbita</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>0.1</string>
  <key>LSMinimumSystemVersion</key><string>14.0</string>
  <key>LSUIElement</key><true/>
  <key>NSHighResolutionCapable</key><true/>
</dict>
</plist>
PLIST

codesign --force --sign - "$APP" >/dev/null 2>&1 || true
echo "$APP"

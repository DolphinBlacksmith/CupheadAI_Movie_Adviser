#!/usr/bin/env bash
# Cuphead Movie Adviser — Linux Masaüstü Uygulaması Kurulum Betiği
# Uygulama menüsü ve Masaüstü kısayolu, GTK3/WebKit2 splash ekranı ve başlatıcıyı kurar.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
APP_DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/CupheadAI"
APPLICATIONS_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
DESKTOP_DIR="${XDG_DESKTOP_DIR:-$HOME/Desktop}"

mkdir -p "$APP_DATA_DIR" "$APPLICATIONS_DIR"

cp "$SCRIPT_DIR/icon.png" "$APP_DATA_DIR/icon.png"
cp "$SCRIPT_DIR/splash.html" "$APP_DATA_DIR/splash.html"
cp "$SCRIPT_DIR/splash_window.py" "$APP_DATA_DIR/splash_window.py"
cp "$SCRIPT_DIR/launch_cuphead.sh" "$APP_DATA_DIR/launch_cuphead.sh"

# Pin detected repository path into installed launcher
sed -i "s|DEFAULT_PROJECT_DIR=\"\$HOME/Desktop/CupheadAI\"|DEFAULT_PROJECT_DIR=\"$PROJECT_DIR\"|g" "$APP_DATA_DIR/launch_cuphead.sh"

chmod +x "$APP_DATA_DIR/launch_cuphead.sh" "$APP_DATA_DIR/splash_window.py"

DESKTOP_FILE_CONTENT="[Desktop Entry]
Version=1.0
Type=Application
Name=Cuphead Movie Adviser
GenericName=AI Movie Recommendation System
GenericName[tr]=Yapay Zeka Film Öneri Sistemi
Comment=1930s Vintage Fleischer Style AI Movie Recommendation System
Comment[tr]=1930'lar Vintage Tarzı Yapay Zeka Film Öneri Sistemi
Icon=${APP_DATA_DIR}/icon.png
Exec=${APP_DATA_DIR}/launch_cuphead.sh --app
Path=${PROJECT_DIR}
Terminal=false
Categories=AudioVideo;Video;
StartupNotify=true
StartupWMClass=cuphead-ai
Actions=OpenBrowser;StopServer;

[Desktop Action OpenBrowser]
Name=Open in Default Browser
Name[tr]=Varsayılan Tarayıcıda Aç
Exec=${APP_DATA_DIR}/launch_cuphead.sh --browser

[Desktop Action StopServer]
Name=Stop Background Server
Name[tr]=Arka Plan Sunucusunu Durdur
Exec=${APP_DATA_DIR}/launch_cuphead.sh --stop
"

printf '%s' "$DESKTOP_FILE_CONTENT" > "$APPLICATIONS_DIR/cuphead-ai.desktop"
chmod +x "$APPLICATIONS_DIR/cuphead-ai.desktop"

if [[ -d "$DESKTOP_DIR" ]]; then
    printf '%s' "$DESKTOP_FILE_CONTENT" > "$DESKTOP_DIR/CupheadAI.desktop"
    chmod +x "$DESKTOP_DIR/CupheadAI.desktop"
fi

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPLICATIONS_DIR" 2>/dev/null || true
fi

echo "Cuphead Movie Adviser masaüstü uygulaması kuruldu!"
echo "  - Proje dizini : $PROJECT_DIR"
echo "  - Başlatıcı    : $APP_DATA_DIR/launch_cuphead.sh"
echo "  - Menü kısayolu: $APPLICATIONS_DIR/cuphead-ai.desktop"

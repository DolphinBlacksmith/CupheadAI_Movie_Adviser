#!/usr/bin/env bash
# Cuphead Movie Adviser — Linux Desktop Application Launcher
# 1) FastAPI + AI motorunu otomatik baslatir (ve baslarken 1930'lar splash penceresi gosterir)
# 2) Hazir oldugu saniye Chrome App modunda (adres cubuksuz klasik pencere) dogrudan acar
# 3) Pencere kapatildiginda arka plandaki ~1.3GB RAM kullanan sunucuyu otomatik temizler

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -f "$SCRIPT_DIR/../server.py" ]]; then
    DEFAULT_PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
else
    DEFAULT_PROJECT_DIR="$HOME/Desktop/CupheadAI"
fi

PROJECT_DIR="${CUPHEAD_PROJECT_DIR:-$DEFAULT_PROJECT_DIR}"
SERVER_SCRIPT="$PROJECT_DIR/server.py"

if [[ -x "$PROJECT_DIR/.venv/bin/python" ]]; then
    VENV_PYTHON="$PROJECT_DIR/.venv/bin/python"
else
    VENV_PYTHON="$(command -v python3 || echo /usr/bin/python3)"
fi

APP_DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/CupheadAI"
CHROME_PROFILE="$APP_DATA_DIR/chrome-profile"
LOG_FILE="$APP_DATA_DIR/cuphead.log"
PID_FILE="$APP_DATA_DIR/server.pid"

if [[ -f "$APP_DATA_DIR/icon.png" ]]; then
    ICON_PATH="$APP_DATA_DIR/icon.png"
else
    ICON_PATH="$SCRIPT_DIR/icon.png"
fi

if [[ -f "$APP_DATA_DIR/splash_window.py" ]]; then
    SPLASH_SCRIPT="$APP_DATA_DIR/splash_window.py"
else
    SPLASH_SCRIPT="$SCRIPT_DIR/splash_window.py"
fi

HOST="127.0.0.1"
PORT="${CUPHEAD_PORT:-8501}"
APP_URL="http://${HOST}:${PORT}/"
HEALTH_URL="http://${HOST}:${PORT}/api/stats"

mkdir -p "$APP_DATA_DIR"

log() {
    printf '[%s] %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" >> "$LOG_FILE"
}

notify() {
    local title="$1"
    local body="$2"
    if command -v notify-send >/dev/null 2>&1; then
        notify-send -i "$ICON_PATH" "$title" "$body" 2>/dev/null || true
    fi
}

show_error() {
    local msg="$1"
    log "ERROR: $msg"
    if command -v zenity >/dev/null 2>&1; then
        zenity --error --title="Cuphead Movie Adviser" --text="$msg" --width=440 2>/dev/null || true
    else
        notify "Cuphead AI Hatası" "$msg"
    fi
}

is_server_healthy() {
    if command -v curl >/dev/null 2>&1; then
        curl -fsS --max-time 1 "$HEALTH_URL" >/dev/null 2>&1
        return $?
    fi
    "$VENV_PYTHON" -c "import urllib.request; urllib.request.urlopen('$HEALTH_URL', timeout=1)" >/dev/null 2>&1
}

get_running_pid() {
    if [[ -f "$PID_FILE" ]]; then
        local pid
        pid="$(cat "$PID_FILE" 2>/dev/null || true)"
        if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
            if ps -p "$pid" -o args= 2>/dev/null | grep -q "server.py"; then
                echo "$pid"
                return 0
            fi
        fi
        rm -f "$PID_FILE"
    fi
    return 1
}

stop_server() {
    local stopped=0
    local pid
    if pid="$(get_running_pid)"; then
        log "Stopping CupheadAI server (PID: $pid)..."
        kill -TERM "$pid" 2>/dev/null || true
        for _ in $(seq 1 25); do
            if ! kill -0 "$pid" 2>/dev/null; then
                break
            fi
            sleep 0.2
        done
        if kill -0 "$pid" 2>/dev/null; then
            kill -KILL "$pid" 2>/dev/null || true
        fi
        rm -f "$PID_FILE"
        stopped=1
    fi

    local stray_pids
    stray_pids="$(pgrep -f "$PROJECT_DIR/.*server.py" 2>/dev/null || true)"
    if [[ -n "$stray_pids" ]]; then
        log "Stopping stray server PIDs: $stray_pids"
        kill -TERM $stray_pids 2>/dev/null || true
        sleep 0.5
        kill -KILL $stray_pids 2>/dev/null || true
        stopped=1
    fi

    return $stopped
}

MODE="${1:---app}"

if [[ "$MODE" == "--stop" ]]; then
    stop_server || true
    notify "Cuphead Movie Adviser" "Arka plan sunucusu durduruldu."
    exit 0
fi

if [[ ! -f "$SERVER_SCRIPT" ]]; then
    show_error "Proje dosyası bulunamadı:\n$SERVER_SCRIPT"
    exit 1
fi

if [[ ! -x "$VENV_PYTHON" ]]; then
    show_error "Python yürütülebilir dosyası bulunamadı:\n$VENV_PYTHON"
    exit 1
fi

# Trim log if larger than 2 MB
if [[ -f "$LOG_FILE" ]] && [[ "$(stat -c%s "$LOG_FILE" 2>/dev/null || echo 0)" -gt 2097152 ]]; then
    tail -n 500 "$LOG_FILE" > "${LOG_FILE}.tmp" && mv "${LOG_FILE}.tmp" "$LOG_FILE"
fi

OWNED_SERVER=0
SERVER_PID=""
SPLASH_PID=""

close_splash() {
    if [[ -n "$SPLASH_PID" ]] && kill -0 "$SPLASH_PID" 2>/dev/null; then
        kill -TERM "$SPLASH_PID" 2>/dev/null || true
        sleep 0.25
        kill -KILL "$SPLASH_PID" 2>/dev/null || true
    fi
    SPLASH_PID=""
}

cleanup() {
    close_splash
    if [[ "$OWNED_SERVER" -eq 1 ]] && [[ -n "$SERVER_PID" ]]; then
        log "App window closed. Cleaning up server (PID: $SERVER_PID)..."
        if kill -0 "$SERVER_PID" 2>/dev/null; then
            kill -TERM "$SERVER_PID" 2>/dev/null || true
            for _ in $(seq 1 25); do
                if ! kill -0 "$SERVER_PID" 2>/dev/null; then
                    break
                fi
                sleep 0.2
            done
            if kill -0 "$SERVER_PID" 2>/dev/null; then
                kill -KILL "$SERVER_PID" 2>/dev/null || true
            fi
        fi
        rm -f "$PID_FILE"
        log "Server stopped cleanly."
    fi
}

show_splash() {
    if [[ -f "$SPLASH_SCRIPT" ]] && [[ -n "${DISPLAY:-}" ]]; then
        /usr/bin/python3 "$SPLASH_SCRIPT" >> "$LOG_FILE" 2>&1 &
        SPLASH_PID=$!
    fi
}

start_and_wait_for_server() {
    if is_server_healthy; then
        log "Server already running and healthy on port $PORT."
        return 0
    fi

    show_splash

    local existing_pid
    if existing_pid="$(get_running_pid)"; then
        log "Server is already booting (PID: $existing_pid). Waiting..."
    else
        log "=== Starting Cuphead Movie Adviser Server ==="
        (
            cd "$PROJECT_DIR"
            HF_CACHE_DIR="$HOME/.cache/huggingface/hub/models--sentence-transformers--paraphrase-multilingual-MiniLM-L12-v2"
            if [[ -d "$HF_CACHE_DIR" ]]; then
                export HF_HUB_OFFLINE=1
                export TRANSFORMERS_OFFLINE=1
            fi
            exec "$VENV_PYTHON" -u "$SERVER_SCRIPT"
        ) >> "$LOG_FILE" 2>&1 &
        SERVER_PID=$!
        echo "$SERVER_PID" > "$PID_FILE"
        OWNED_SERVER=1
        log "Server launched with PID $SERVER_PID."
    fi

    for _ in $(seq 1 200); do
        if is_server_healthy; then
            log "Server is ready on $APP_URL!"
            return 0
        fi
        if [[ "$OWNED_SERVER" -eq 1 ]] && ! kill -0 "$SERVER_PID" 2>/dev/null; then
            close_splash
            show_error "CupheadAI sunucusu başlatılamadı!\n\nDetaylar için log dosyası:\n$LOG_FILE"
            return 1
        fi
        sleep 0.3
    done

    close_splash
    show_error "Sunucu 60 saniye içinde yanıt vermedi.\n\nLog dosyası:\n$LOG_FILE"
    return 1
}

if [[ "$MODE" == "--browser" ]]; then
    if ! start_and_wait_for_server; then
        exit 1
    fi
    close_splash
    xdg-open "$APP_URL" >/dev/null 2>&1 &
    exit 0
fi

trap cleanup EXIT INT TERM

if ! start_and_wait_for_server; then
    exit 1
fi

mkdir -p "$CHROME_PROFILE/Default"
touch "$CHROME_PROFILE/First Run"
if [[ ! -f "$CHROME_PROFILE/Default/Preferences" ]]; then
    cat > "$CHROME_PROFILE/Default/Preferences" <<'PREFS'
{
  "browser": {
    "check_default_browser": false,
    "has_seen_welcome_page": true
  },
  "translate": {
    "enabled": false
  }
}
PREFS
fi

CHROME_BIN=""
for candidate in /usr/bin/google-chrome-stable /usr/bin/google-chrome /usr/bin/chromium /usr/bin/chromium-browser; do
    if [[ -x "$candidate" ]]; then
        CHROME_BIN="$candidate"
        break
    fi
done

if [[ -z "$CHROME_BIN" ]]; then
    log "Chrome/Chromium not found, falling back to default browser."
    OWNED_SERVER=0
    close_splash
    xdg-open "$APP_URL" >/dev/null 2>&1 &
    exit 0
fi

if [[ -n "$SPLASH_PID" ]]; then
    (
        sleep 0.8
        kill -TERM "$SPLASH_PID" 2>/dev/null || true
        sleep 0.35
        kill -KILL "$SPLASH_PID" 2>/dev/null || true
    ) &
fi

log "Launching Chrome App Window ($APP_URL)..."

"$CHROME_BIN" \
    --user-data-dir="$CHROME_PROFILE" \
    --app="$APP_URL" \
    --class="cuphead-ai" \
    --window-size=1360,860 \
    --no-first-run \
    --no-default-browser-check \
    --disable-features=Translate \
    >> "$LOG_FILE" 2>&1

EXIT_CODE=$?
log "Chrome App Window exited with code $EXIT_CODE."
exit 0

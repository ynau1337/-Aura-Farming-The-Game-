#!/usr/bin/env bash
set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPTS_DIR="$SCRIPT_DIR/scripts"
if [ ! -f "$SCRIPTS_DIR/main.py" ]; then
    SCRIPTS_DIR="$SCRIPT_DIR"
fi

VENV_DIR="$SCRIPT_DIR/.venv"

SYS_PY=""
if command -v python3 >/dev/null 2>&1; then
    SYS_PY="python3"
elif command -v python >/dev/null 2>&1; then
    SYS_PY="python"
fi

if [ -z "$SYS_PY" ]; then
    echo "[ERROR] Python 3 is not installed."
    echo "Install it via your package manager (e.g. sudo apt update && sudo apt install -y python3 python3-venv python3-pip)."
    read -r -p "Press Enter to exit..."
    exit 1
fi

if "$SYS_PY" -c "import pygame, cv2" >/dev/null 2>&1; then
    PY_CMD="$SYS_PY"
else
    if [ ! -x "$VENV_DIR/bin/python" ]; then
        echo "[INFO] Creating virtual environment in .venv..."
        if ! "$SYS_PY" -m venv "$VENV_DIR"; then
            echo "[ERROR] Failed to create venv. Try: sudo apt install -y python3-venv python3-full"
            read -r -p "Press Enter to exit..."
            exit 1
        fi
    fi

    PY_CMD="$VENV_DIR/bin/python"

    if ! "$PY_CMD" -c "import pygame, cv2" >/dev/null 2>&1; then
        echo "[INFO] Installing dependencies into .venv (pygame, opencv-python)..."
        "$PY_CMD" -m pip install --upgrade pip
        "$PY_CMD" -m pip install pygame opencv-python
        if [ $? -ne 0 ]; then
            echo "[ERROR] Failed to install packages in .venv."
            echo "You can also try system packages: sudo apt install -y python3-pygame python3-opencv"
            read -r -p "Press Enter to exit..."
            exit 1
        fi
    fi
fi

cd "$SCRIPTS_DIR" || exit 1

echo "[INFO] Launching Aura Farming: The Game..."
"$PY_CMD" main.py
EXIT_CODE=$?

if [ $EXIT_CODE -ne 0 ]; then
    echo ""
    echo "[ERROR] Exited with code $EXIT_CODE."
    read -r -p "Press Enter to exit..."
fi

exit $EXIT_CODE
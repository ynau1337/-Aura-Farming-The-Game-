#!/usr/bin/env bash

cd "$(dirname "$0")"

VENV_DIR="$HOME/.venvs/aura-game"

if [ ! -d "$VENV_DIR" ]; then
    echo "[!] Виртуальное окружение не найдено. Создаем в $VENV_DIR..."
    python3 -m venv "$VENV_DIR"
    if [ $? -ne 0 ]; then
        echo "[ОШИБКА] Не удалось создать виртуальное окружение."
        read -p "Нажмите Enter для выхода..."
        exit 1
    fi
fi

source "$VENV_DIR/bin/activate"

if ! python -c "import pygame" &> /dev/null; then
    echo "[!] Библиотека pygame-ce не найдена в окружении. Устанавливаем..."
    pip install --upgrade pip
    pip install pygame-ce
    if [ $? -ne 0 ]; then
        echo "[ОШИБКА] Не удалось установить pygame-ce."
        read -p "Нажмите Enter для выхода..."
        exit 1
    fi
fi

echo "Запуск Aura Farming: The Game..."
python scripts/main.py

if [ $? -ne 0 ]; then
    echo ""
    echo "[!] Игра завершилась с ошибкой."
    read -p "Нажмите Enter, чтобы закрыть окно..."
fi
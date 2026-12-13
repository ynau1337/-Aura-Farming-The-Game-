@echo off
chcp 65001 >nul
setlocal

set "ROOT_DIR=%~dp0"
set "SCRIPTS_DIR=%ROOT_DIR%scripts"
if not exist "%SCRIPTS_DIR%\main.py" set "SCRIPTS_DIR=%ROOT_DIR%"

cd /d "%SCRIPTS_DIR%"

set "PY_CMD="
where py >nul 2>nul && set "PY_CMD=py -3"
if not defined PY_CMD (
    where python >nul 2>nul && set "PY_CMD=python"
)

if not defined PY_CMD (
    echo [ERROR] Python 3 not found.
    echo Install Python 3 from https://www.python.org/ and check "Add Python to PATH".
    pause
    exit /b 1
)

%PY_CMD% -c "import pygame, cv2" >nul 2>nul
if errorlevel 1 (
    echo [INFO] Installing dependencies: pygame, opencv-python...
    %PY_CMD% -m pip install --upgrade pip
    %PY_CMD% -m pip install pygame opencv-python
    if errorlevel 1 (
        echo [ERROR] Failed to install dependencies.
        pause
        exit /b 1
    )
)

echo [INFO] Launching Aura Farming: The Game...
%PY_CMD% main.py
set "CODE=%errorlevel%"

if not "%CODE%"=="0" (
    echo.
    echo [ERROR] Exited with code %CODE%.
    pause
)

endlocal
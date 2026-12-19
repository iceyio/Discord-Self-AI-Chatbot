@echo off
setlocal

echo ===================================================
echo Discord Self AI Chatbot - Windows Installation Script
echo ===================================================

set "REPO_URL=https://github.com/iceyio/Discord-Self-AI-Chatbot.git"
set "INSTALL_DIR=%USERPROFILE%\discord-ai-chatbot"
set "NEED_RESTART="

REM Python 3.11 or newer is required
python -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if errorlevel 1 (
    echo Installing Python 3.13...
    winget install -e --id Python.Python.3.13 --accept-package-agreements --accept-source-agreements
    set "NEED_RESTART=1"
)

git --version >nul 2>&1
if errorlevel 1 (
    echo Installing Git...
    winget install -e --id Git.Git --accept-package-agreements --accept-source-agreements
    set "NEED_RESTART=1"
)

REM New programs are only on PATH in a new window
if defined NEED_RESTART (
    echo.
    echo Close this window and run install.bat again to finish the installation.
    echo If the installation failed, install Python 3.11+ and Git manually.
    pause
    exit /b 0
)

REM Download or update the project files
if exist "%INSTALL_DIR%\.git" (
    echo Updating project files...
    git -C "%INSTALL_DIR%" pull --ff-only
    if errorlevel 1 goto :failed
) else (
    if exist "%INSTALL_DIR%" (
        echo %INSTALL_DIR% exists but is not a git checkout. Move it away and run this script again.
        pause
        exit /b 1
    )
    echo Downloading project files...
    git clone "%REPO_URL%" "%INSTALL_DIR%"
    if errorlevel 1 goto :failed
)
cd /d "%INSTALL_DIR%"

echo Creating virtual environment...
python -m venv venv
if errorlevel 1 goto :failed

echo Installing project dependencies...
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\python -m pip install -r requirements.txt
if errorlevel 1 goto :failed

REM Never overwrite tokens the user already filled in
if not exist .env copy .env.example .env >nul

echo ===================================================
echo Installation Complete!
echo 1. Open %INSTALL_DIR%\.env and fill in your tokens
echo 2. Activate venv with: venv\Scripts\activate
echo 3. Run the bot with: python main.py
echo ===================================================
pause
exit /b 0

:failed
echo Installation failed. See the error above.
pause
exit /b 1

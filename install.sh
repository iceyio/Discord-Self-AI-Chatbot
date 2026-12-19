#!/bin/bash
set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

REPO_URL="https://github.com/iceyio/Discord-Self-AI-Chatbot.git"
INSTALL_DIR="$HOME/discord-ai-chatbot"

# Print the first Python command that is version 3.11 or newer
find_python() {
    for p in python3.13 python3.12 python3.11 python3; do
        if command -v "$p" &> /dev/null && "$p" -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
            echo "$p"
            return
        fi
    done
}

install_deps() {
    echo -e "${YELLOW}Installing Python 3.11+ and git...${NC}"

    # Ubuntu/Debian
    if [ -x "$(command -v apt-get)" ]; then
        sudo apt-get update
        sudo apt-get install -y python3 python3-venv python3-pip git
        # Older Ubuntu ships Python below 3.11
        if [ -z "$(find_python)" ] && [ -x "$(command -v add-apt-repository)" ]; then
            sudo add-apt-repository -y ppa:deadsnakes/ppa
            sudo apt-get update
            sudo apt-get install -y python3.12 python3.12-venv
        fi

    # Fedora/RHEL
    elif [ -x "$(command -v dnf)" ]; then
        sudo dnf install -y python3 python3-pip git

    # Arch Linux
    elif [ -x "$(command -v pacman)" ]; then
        sudo pacman -S --needed --noconfirm python python-pip git

    else
        echo -e "${RED}Unsupported Linux distribution. Please install Python 3.11+ and git manually.${NC}"
        exit 1
    fi
}

PYTHON=$(find_python)
if [ -z "$PYTHON" ] || ! command -v git &> /dev/null; then
    install_deps
    PYTHON=$(find_python)
fi
if [ -z "$PYTHON" ]; then
    echo -e "${RED}Python 3.11 or newer is required. Please install it manually.${NC}"
    exit 1
fi

# Download or update the project files
if [ -d "$INSTALL_DIR/.git" ]; then
    echo -e "${GREEN}Updating project files...${NC}"
    git -C "$INSTALL_DIR" pull --ff-only
elif [ -e "$INSTALL_DIR" ]; then
    echo -e "${RED}$INSTALL_DIR exists but is not a git checkout. Move it away and run this script again.${NC}"
    exit 1
else
    echo -e "${GREEN}Downloading project files...${NC}"
    git clone "$REPO_URL" "$INSTALL_DIR"
fi
cd "$INSTALL_DIR"

echo -e "${GREEN}Creating virtual environment...${NC}"
"$PYTHON" -m venv venv

echo -e "${GREEN}Installing project dependencies...${NC}"
venv/bin/python -m pip install --upgrade pip
venv/bin/python -m pip install -r requirements.txt

# Never overwrite tokens the user already filled in
if [ ! -f .env ]; then
    echo -e "${GREEN}Creating .env file template...${NC}"
    cp .env.example .env
fi

echo -e "${GREEN}===================================================
Installation Complete!
1. Open $INSTALL_DIR/.env and fill in your tokens
2. Activate venv with: source $INSTALL_DIR/venv/bin/activate
3. Run the bot with: python main.py
===================================================${NC}"

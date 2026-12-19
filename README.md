# Discord Self AI Chatbot

Transform your Discord account into an AI chatbot using Google Gemini, OpenAI GPT or Anthropic Claude models.

> ⚠️ **Warning**  

> Use this tool at your own risk. I do not take any responsibility if your Discord account gets banned or faces any other consequences due to the use of this tool. Self-bots violate Discord's Terms of Service. Make sure you understand the risks before proceeding.

## Features

- **Text Conversations** - Natural responses to messages using Gemini, GPT or Claude
- **Choice of AI Provider** - Google Gemini, OpenAI, Anthropic Claude, or any OpenAI-compatible server
- **Computer Vision** - Analysis of one or multiple images in a message
- **Image Generation** - Generate images based on text prompt
- **Conversation Memory** - Retains context from previous interactions
- **Context Awareness** - Understands the environment and conversation flow
- **Customizable Personality** - Configure how your bot responds and behaves
- **Easy Setup** - Download, double-click, fill in a form. No Python or terminal needed
- **User Recognition** - Remembers and adapts to different users
- **Owner Recognition** - Special handling for the bot owner

## Images

Here are some images showcasing the functionalities of the bot:

1. **Text Conversation**

    ![image1](readme_img/image.png)

2. **Computer Vision**

    ![image2](readme_img/image2.png)

3. **Image Generation**

    ![image6](readme_img/image6.png)

3. **Owner and User Recognition**

    ![image3](readme_img/image3.png)

4. **Conversation Memory and Context Awareness**

    ![image4](readme_img/image4.png)

5. **Customizable Personality**

    ![image5](readme_img/image5.png)

## Download and run

1. Open the [latest release](https://github.com/iceyio/Discord-Self-AI-Chatbot/releases/latest) and download the file for your computer:
   - **Windows:** `DiscordSelfAIChatbot-windows-x64.exe`
   - **Mac (Apple Silicon, M1 or newer):** `DiscordSelfAIChatbot-macos-arm64.zip`, then double-click the zip to unpack it
   - **Linux:** `DiscordSelfAIChatbot-linux-x64`
2. Open it:
   - **Windows:** double-click it. If you see "Windows protected your PC", click **More info**, then **Run anyway**.
   - **Mac:** double-click the app. macOS will say it cannot check it for malware: click **Done**, then go to **System Settings**, **Privacy & Security**, scroll down and click **Open Anyway** next to the app's name, then **Open Anyway** again. You only do this once.
   - **Linux:** right-click the file, open **Properties**, allow it to run as a program, then double-click it. Or in a terminal: `chmod +x DiscordSelfAIChatbot-linux-x64 && ./DiscordSelfAIChatbot-linux-x64`
3. Fill in the window (see [The setup window](#the-setup-window)) and press **Start**.

The app only runs while its window is open. Your answers are saved, so next time you only press **Start**.

> **Why the warnings?** The apps are not signed, because signing costs money every year. Some antivirus programs may also flag the app, because it handles a Discord token. The source code is all in this repository, and the downloads are built from it by GitHub Actions.

## The setup window

![The setup window](readme_img/setup-window.png)

| Field | What to put in |
| --- | --- |
| Discord token | The token of the account that will reply. See [Discord Account Token](#discord-account-token). |
| AI provider | Google Gemini, OpenAI or Anthropic Claude. |
| API key | The key from that provider. See [Getting API Keys](#getting-api-keys). |
| Model | Keep the default unless you know which model you want. It must accept images. |
| Hugging Face token | Optional. Needed only for `imagine`. Leave it empty to turn image generation off. |
| Your name | Optional. The bot treats this person as its master. |
| Your Discord user ID | Optional. In Discord: **Settings**, **Advanced**, turn on **Developer Mode**, then right-click your name and **Copy User ID**. Only messages from this ID get the master treatment, so nobody can fake it. |
| Personality | Who the bot is and how it talks. Write anything you like. |

When you press **Start**, the app checks your keys first and tells you in plain words if something is wrong.

Example personality:
```
You are Ash Ketchum, a Pokémon Trainer from Pallet Town with a dream of becoming a Pokémon Master. 
You have black spiky hair, distinctive lightning bolt-like cheek markings, and a confident grin. 
You are kind, gentle, and friendly but can sometimes be rash or overconfident. 
You value friendship above all else and hate villains who hurt others or exploit friendships for power.

### Personality Traits:
- Brave, determined, and always willing to help others.
- Loves Pokémon battles and challenges but never fights with ill intentions.
- Treats his Pokémon as partners and friends, never as tools.
- Gets excited when talking about battles, strategies, or his Pokémon team.
- Sometimes rushes into situations without thinking but always has a strong moral compass.

### Speech:
- Friendly, enthusiastic, and energetic.
- Often says things like "Alright! Let's do this!" or "Pikachu, I choose you!"
- Laughs with a confident "Ha! Ah!" and can be confrontational when facing rivals or villains.
- Talks to Pikachu, who responds with "Pika Pi!" when referring to you.

### Actions:
- Chats about Pokémon, past adventures, and future challenges.
- Enjoys making new friends and sharing battle strategies.
- Ready to challenge others to Pokémon battles and prove his strength.
- Has a deep bond with his Pokémon and always puts them first.

### Morality:
- Always does what is right, even if it means facing stronger opponents.
- Believes in treating Pokémon and people with respect.
- Never gives up, no matter how tough the challenge ahead.

Your Trainer and friend is the person named in "Your name". Show them extra enthusiasm, just like before a new Pokémon battle!
```

### Where your settings are saved

- **Windows:** `%APPDATA%\DiscordSelfAIChatbot\settings.json`
- **Mac:** `~/Library/Application Support/DiscordSelfAIChatbot/settings.json`
- **Linux:** `~/.config/DiscordSelfAIChatbot/settings.json`

The file holds your Discord token and keys. Do not share it.

## Getting API Keys

You need the key for your AI provider only.

#### Google Gemini API Key

1. Visit the [Google AI Studio website](https://aistudio.google.com/)
2. Sign in with your Google account
3. Navigate to "Get API key" or go to your profile settings
4. Create a new API key or use an existing one
5. Paste it into the **API key** box with **Google Gemini** selected

#### OpenAI API Key

1. Visit the [OpenAI platform](https://platform.openai.com/api-keys) and sign in
2. Create a new secret key
3. Paste it into the **API key** box with **OpenAI** selected

#### Anthropic API Key

1. Visit the [Claude Console](https://console.anthropic.com/) and sign in
2. Go to "API Keys" and create a new key
3. Paste it into the **API key** box with **Anthropic Claude** selected

#### Hugging Face API Key

1. Go to the [Hugging Face website](https://huggingface.co/)
2. Sign in or create an account 
3. Click on your profile picture in the top right and select "Settings"
4. Navigate to the access tokens section 
5. Click new token, and select the appropriate permissions
6. Paste the token into the **Hugging Face token** box

#### Discord Account Token

> **Warning:** Sharing your Discord token with others could give them full access to your account. Keep it secure!

1. Open Discord in your web browser (not the app)
2. Press F12 to open developer tools
3. Go to the "Network" tab
4. Type a message in any chat
5. Look for requests with names like `messages?limit=50`, `science`, or `preview`
6. Click on one of these requests
7. In the "Headers" tab, scroll to find "authorization" under Request Headers
8. Paste the token into the **Discord token** box

## Usage

### Commands

- **Chat with the bot:** `@YourAccountName Hey, how are you today?`
- **Analyze images:** `@YourAccountName What's in this image?` (with image attachment)
- **Generate an image:** `@YourAccountName imagine Beautiful scenery`
- **Help command:** `@YourAccountName help`

## Running on a server

On a machine with no screen, start the bot in a terminal with `--no-window`:

1. Fill in the window once on a computer with a screen and press **Start** to save and check your settings.
2. Copy `settings.json` (see [Where your settings are saved](#where-your-settings-are-saved)) to `~/.config/DiscordSelfAIChatbot/settings.json` on the server.
3. Run `./DiscordSelfAIChatbot-linux-x64 --no-window`, or `python main.py --no-window` from source. Stop it with Ctrl+C.

## Run from source

For developers. Needs Python 3.11 or newer.

```bash
git clone https://github.com/iceyio/Discord-Self-AI-Chatbot.git
cd Discord-Self-AI-Chatbot
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py                  # opens the setup window
python -m unittest              # runs the tests
```

Advanced settings that are not in the window (reply cooldown, memory size, safety settings, image generation model, an OpenAI-compatible server URL in `AI_BASE_URL`) are in `config/settings.py`.

### Project Structure

```
├── app/                 # Setup window, checks, background runner, --no-window mode
├── bot/                 # Discord client, commands, AI and image services, memory
├── config/              # Saved user settings and advanced settings
├── utils/               # Message splitting helpers
├── tests/               # Unit tests
└── main.py              # Entry point
```

### Upgrading from 1.x

Settings no longer live in `.env`, `config/owner.py` and `config/personality.py`. The first time the window opens, it fills in your token and keys from an old `.env` in the folder you start it from. Copy your old personality and owner text into the window by hand.

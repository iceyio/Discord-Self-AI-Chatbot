# Setup app: download, double-click, fill in a form, run

## Intent

Today, running the bot means downloading a script, installing Python and Git,
editing `.env` and three Python files, then typing `python main.py` in a
terminal. A regular person cannot do that. The goal: someone who has never
opened a terminal downloads one file from the GitHub release, double-clicks it,
fills in a small window, presses Start, and the bot runs.

## Goals

- One downloadable file per system, built by CI on every release tag:
  Windows (x64 `.exe`), macOS (Apple Silicon app), Linux (x64 binary).
- A small app window (tkinter, which ships with Python) that:
  - asks for every setting in plain words, with short help next to each field;
  - checks each answer when the user presses Start and shows a plain message
    for anything wrong (bad token, bad key, unknown model) instead of a crash;
  - saves the answers, so the next launch only needs a click on Start;
  - shows a status ("Stopped", "Starting...", "Running as <name>") and a log
    area with readable lines ("Replied to bob in #general", errors in words);
  - stops the bot when the window closes.
- No user ever edits a Python file or `.env`.
- Running from source keeps working for developers: `pip install -r
  requirements.txt` then `python main.py` opens the same window.
- Servers with no screen are supported: `python main.py --no-window` (and the
  downloaded Linux binary with `--no-window`) runs the bot in the terminal
  from the saved settings file.

## Non-goals

- Code signing for Windows or macOS (costs money yearly). The download section
  of the README explains the warnings instead.
- Running in the background, system tray, auto-start on login, auto-update.
- Intel Macs and ARM Linux builds.
- Editing advanced tuning (chunk size, cooldown, memory sizes, safety
  thresholds, image steps) in the window. Those stay in `config/settings.py`.

## Anti-goals

- Any step that needs a terminal, a text editor, or a Python file for a normal
  user. If that happens, the feature failed even when the code works.
- Error output as Python tracebacks in front of the user.
- Silently losing a user's saved settings when they download a newer version.

## Constraints

- Self-bots break Discord's terms of service; the README warning stays at the
  top and the window repeats it in one line.
- The Discord token gives full access to the account. It is stored only on the
  user's machine and never logged or shown in the log area.
- Unsigned apps: Windows shows "Windows protected your PC" (More info, then Run
  anyway). macOS blocks the first open (right-click, then Open, or System
  Settings, Privacy & Security, Open Anyway). Antivirus may flag a packaged
  Python app that handles Discord tokens. These are accepted risks, explained
  in the README.
- Dependencies stay as they are; PyInstaller is a build-time tool installed in
  CI only, not in `requirements.txt`.

## Approaches

1. **Wizard + downloadable app (picked).** CI builds a double-click app per
   system on each tag. Nothing to install. Costs: unsigned-app warnings and
   possible antivirus false positives.
2. **Wizard + one start script.** A start script installs Python packages on
   first run, then opens the wizard. No antivirus problem, but users still have
   to run a script, which is what they cannot do.
3. **Wizard only.** Fixes the editing of Python files, leaves installation as
   hard as today.

For the wizard itself, a **small app window** was picked over a text console
that asks one question at a time: the console looks like the terminal these
users avoid, and pasting a token into it confuses people.

## Decided

- Approach 1 with a tkinter window.
- Some people run the bot on servers with no screen, so a `--no-window` mode
  is kept.

## Design

### Settings

- User settings move from `.env`, `config/owner.py` and `config/personality.py`
  into one JSON file the app writes:
  - Windows: `%APPDATA%\DiscordSelfAIChatbot\settings.json`
  - macOS: `~/Library/Application Support/DiscordSelfAIChatbot/settings.json`
  - Linux: `$XDG_CONFIG_HOME` or `~/.config`, then `DiscordSelfAIChatbot/settings.json`
  On macOS and Linux the file is created with owner-only permissions (0600).
  A per-user folder (not next to the app) means a newer download finds the
  old settings.
- Fields in the window, top to bottom:
  1. Discord token (hidden like a password, with a Show toggle) and a
     "How do I get this?" link to the README section.
  2. AI provider: a dropdown with Google Gemini, OpenAI, Anthropic Claude.
  3. API key for that provider (hidden, Show toggle) and a link to where to get one.
  4. Model: an editable dropdown, filled with a default per provider
     (`gemini-helium`, `gpt-6.2-sol`, `claude-sonnet-5-5`).
  5. Hugging Face token, marked optional: blank turns `imagine` off, and the
     bot then answers `imagine` with "Image generation is not set up."
  6. Owner: your name and your Discord user ID, both optional, with the help
     text "Discord settings, Advanced, Developer Mode on, then right-click your
     name and Copy User ID". Blank ID means nobody is treated as the owner.
  7. Personality: a multi-line text box, prefilled with today's default.
- `OWNER_PROMPT` / `OTHER_USER_PROMPT` are built in code from the owner name;
  flavor text (like the "Trainer" example in the README) goes in the
  personality box. The README example is updated to show that.
- First launch with an existing `.env` (people upgrading from source): the form
  is prefilled from it once. `.env` is not read after that.
- `AI_BASE_URL` stays a developer-only setting in `config/settings.py`.

### Checking answers on Start

All checks run off the window's thread and show results in the log area and
next to the field:

- Discord token: checked by the bot's own login (`discord.py-self`), not a
  separate request, so it looks like the normal client to Discord.
  `LoginFailure` gives "This Discord token is wrong or expired." (Builder's
  call: a plain HTTP request with a user token could look like a bot to
  Discord.)
- API key and model: the provider's free model-list endpoint (Gemini models
  list, OpenAI `/v1/models`, Anthropic `/v1/models`) through the SDKs the
  LangChain packages already install. A bad key gives "This API key was
  rejected." A model missing from the list gives a warning, "This provider lists no
  model named X; starting anyway", but does not block Start, because some
  providers accept aliases they do not list. The model check is skipped when
  `AI_BASE_URL` is set.
- Hugging Face token, only when filled: `GET https://huggingface.co/api/whoami-v2`.
- Settings are saved only after all blocking checks pass.

### Running the bot

- The window owns the main thread. The bot runs in a background thread with
  its own asyncio loop and `client.start(token)`.
- Bot modules currently read settings at import time. They change to read
  from one settings object loaded before the bot starts. The chat model and
  the Discord client are created on each Start, so Stop then Start with new
  settings works without restarting the app.
- Log lines reach the window through a `queue.Queue` the window polls. `print`
  calls in the bot become calls to one log function.
- Stop and window close call `client.close()` on the bot's loop and wait for
  the thread to end.
- Errors while running (lost connection, provider errors) appear in the log in
  plain words; the status changes to "Stopped" if the client exits.

### Running without a window (`--no-window`)

- Reads the same `settings.json` from the same per-user folder. Typical use:
  fill in the window once on a desktop, then copy `settings.json` to the
  server's `~/.config/DiscordSelfAIChatbot/`.
- Runs the same checks as Start and prints the same plain messages; exits
  with code 1 if a blocking check fails or no settings file exists (the
  message says where the file is expected and how to make it).
- Log lines go to the terminal instead of the window. Ctrl+C stops the bot.
- Never imports tkinter, so it works where tkinter is not installed.

### Packaging and release

- A `release` job in CI runs on `v*` tags after tests pass, on
  `windows-latest`, `macos-latest` and `ubuntu-22.04` (older glibc so the
  Linux binary runs on more systems).
- PyInstaller windowed build named `DiscordSelfAIChatbot`, Python 3.13:
  `--onefile --windowed` on Windows and Linux; `--onedir --windowed` on macOS,
  because PyInstaller deprecates one-file `.app` bundles. The macOS `.app` is
  zipped. (Builder's call.)
- Files are attached to the GitHub release for the tag.
- A CI smoke step starts the built app with `--check` (loads modules and
  exits 0) to catch missing hidden imports.

### Removed

- `install.sh` and `install.bat`: replaced by the downloads. The README keeps
  a short "Run from source" section for developers.
- `.env.example`, `config/owner.py`, `config/personality.py`.

### README

- New top section "Download and run": links to the latest release, which file
  to pick per system, the Windows and macOS warnings with exact clicks, and
  the antivirus note.
- Getting a Discord token and API keys stays, rewritten for the window.

## Left to the builder

- Exact layout, spacing and wording in the window, within the field order above.
- How the log function formats lines.
- How `--check` is wired in.
- Users who edited `config/personality.py` or `config/owner.py` while running
  from source paste their text into the window once; the README upgrade note
  says so.
- PyInstaller hidden-import list, found by running the smoke step.

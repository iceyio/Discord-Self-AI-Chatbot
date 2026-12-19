"""
The setup window: fill in the form, press Start, watch the log.
"""
import logging
import queue
import sys
import threading
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import scrolledtext, ttk

from app.checks import check_settings
from app.runner import BotRunner
from config.user_settings import (
    DEFAULT_MODELS,
    PROVIDERS,
    UserSettings,
    from_form,
    import_env,
    load_settings,
    save_settings,
    settings_path,
)

README = "https://github.com/iceyio/Discord-Self-AI-Chatbot"
KEY_HELP = {"google": "#google-gemini-api-key", "openai": "#openai-api-key", "anthropic": "#anthropic-api-key"}
LABEL_TO_PROVIDER = {label: key for key, label in PROVIDERS.items()}
ERROR_COLOR = "#c62828"
WARNING_COLOR = "#a15c00"

log = logging.getLogger("bot")


def model_after_provider_change(model, old_provider, new_provider):
    """Switch to the new provider's default model, unless the user typed their own."""
    if not model or model == DEFAULT_MODELS.get(old_provider):
        return DEFAULT_MODELS[new_provider]
    return model


class QueueHandler(logging.Handler):
    """Hands log lines to the window; tkinter may only be touched from its own thread."""

    def __init__(self, events):
        super().__init__(logging.INFO)
        self.events = events

    def emit(self, record):
        self.events.put(("log", self.format(record)))


class SetupWindow:
    def __init__(self, root):
        self.root = root
        self.events = queue.Queue()
        self.runner = BotRunner(on_status=lambda status: self.events.put(("status", status)))
        self.entries = {}
        self.messages = {}
        self.provider = "google"

        # Log lines go to the window from the start, so messages from load() are not lost
        handler = QueueHandler(self.events)
        handler.setFormatter(logging.Formatter("%(asctime)s  %(message)s", "%H:%M:%S"))
        logging.getLogger().addHandler(handler)
        logging.getLogger().setLevel(logging.WARNING)
        log.setLevel(logging.INFO)

        root.title("Discord Self AI Chatbot")
        root.minsize(640, 600)
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.report_callback_exception = lambda kind, value, tb: log.error(
            f"Something went wrong: {kind.__name__}: {value}")

        self.build()
        self.load()
        root.after(100, self.poll)

    # ----- layout -----

    def build(self):
        frame = ttk.Frame(self.root, padding=12)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(1, weight=1)
        self.form = frame

        ttk.Label(frame, text="Self-bots break Discord's terms of service. Your account can be banned.",
                  foreground=WARNING_COLOR).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 8))

        self.row = 1
        self.add_secret("discord_token", "Discord token", "The login token of the account that will reply.",
                        f"{README}#discord-account-token")

        self.provider_box = ttk.Combobox(frame, values=list(PROVIDERS.values()), state="readonly")
        self.provider_box.bind("<<ComboboxSelected>>", self.provider_changed)
        self.add_field("provider", "AI provider", self.provider_box, "Which company's AI writes the replies.")

        self.add_secret("api_key", "API key", "The key from your AI provider.", None)
        self.model_box = ttk.Combobox(frame)
        self.add_field("model", "Model", self.model_box, "The default is a good choice. It must accept images.")

        self.add_secret("hf_token", "Hugging Face token",
                        "Optional. Needed only for 'imagine'. Leave empty to turn image generation off.",
                        f"{README}#hugging-face-api-key")
        self.add_field("owner_name", "Your name", ttk.Entry(frame),
                       "Optional. The bot treats this person as its master.")
        self.add_field("owner_id", "Your Discord user ID", ttk.Entry(frame),
                       "Optional. Discord settings, Advanced, turn on Developer Mode, "
                       "then right-click your name and Copy User ID.")

        self.personality = scrolledtext.ScrolledText(frame, height=5, wrap="word")
        self.add_field("personality", "Personality", self.personality, "Who the bot is and how it talks.")

        buttons = ttk.Frame(frame)
        buttons.grid(row=self.row, column=0, columnspan=3, sticky="we", pady=(10, 4))
        self.start_button = ttk.Button(buttons, text="Start", command=self.start)
        self.start_button.pack(side="left")
        self.stop_button = ttk.Button(buttons, text="Stop", command=self.stop, state="disabled")
        self.stop_button.pack(side="left", padx=6)
        self.status = ttk.Label(buttons, text="Stopped")
        self.status.pack(side="left", padx=10)
        self.row += 1

        self.log_box = scrolledtext.ScrolledText(frame, height=8, state="disabled", wrap="word")
        self.log_box.grid(row=self.row, column=0, columnspan=3, sticky="nsew")
        frame.rowconfigure(self.row, weight=1)

    def add_field(self, name, label, widget, help_text, link=None):
        ttk.Label(self.form, text=label).grid(row=self.row, column=0, sticky="nw", padx=(0, 10), pady=(6, 0))
        widget.grid(row=self.row, column=1, sticky="we", pady=(6, 0))
        if link is not None:
            link.grid(row=self.row, column=2, sticky="w", padx=(6, 0), pady=(6, 0))
        self.entries[name] = widget
        help_label = ttk.Label(self.form, text=help_text, foreground="gray40", wraplength=440)
        help_label.grid(row=self.row + 1, column=1, sticky="w")
        message = ttk.Label(self.form, text="", foreground=ERROR_COLOR, wraplength=440)
        message.grid(row=self.row + 2, column=1, sticky="w")
        self.messages[name] = message
        self.row += 3

    def add_secret(self, name, label, help_text, url):
        box = ttk.Frame(self.form)
        entry = ttk.Entry(box, show="•")
        entry.pack(side="left", fill="x", expand=True)
        shown = tk.BooleanVar(value=False)
        ttk.Checkbutton(box, text="Show", variable=shown,
                        command=lambda: entry.config(show="" if shown.get() else "•")).pack(side="left", padx=6)
        link = ttk.Label(self.form, text="How do I get this?", foreground="#1a5fb4", cursor="hand2")
        link.bind("<Button-1>", lambda event: webbrowser.open(self.help_url(name, url)))
        self.add_field(name, label, box, help_text, link)
        self.entries[name] = entry

    def help_url(self, name, url):
        return url or f"{README}{KEY_HELP[self.provider]}"

    # ----- form values -----

    def load(self):
        settings = load_settings()
        if settings is None:
            if settings_path().exists():
                log.error("Your settings file could not be read, so the form starts empty.")
                settings = UserSettings()
            else:
                settings = import_env(Path(".env")) or UserSettings()
        self.fill(settings)

    def fill(self, settings):
        for name in ("discord_token", "api_key", "hf_token", "owner_name", "owner_id"):
            self.entries[name].delete(0, "end")
            self.entries[name].insert(0, getattr(settings, name))
        self.provider = settings.provider if settings.provider in PROVIDERS else "google"
        self.provider_box.set(PROVIDERS[self.provider])
        self.model_box.config(values=[DEFAULT_MODELS[self.provider]])
        self.model_box.set(settings.model)
        self.personality.delete("1.0", "end")
        self.personality.insert("1.0", settings.personality)

    def values(self):
        values = {name: self.entries[name].get()
                  for name in ("discord_token", "api_key", "model", "hf_token", "owner_name", "owner_id")}
        values["provider"] = self.provider
        values["personality"] = self.personality.get("1.0", "end-1c")
        return values

    def provider_changed(self, event=None):
        new = LABEL_TO_PROVIDER[self.provider_box.get()]
        self.model_box.config(values=[DEFAULT_MODELS[new]])
        self.model_box.set(model_after_provider_change(self.model_box.get().strip(), self.provider, new))
        self.provider = new

    # ----- start / stop -----

    def start(self):
        settings = from_form(self.values())
        for message in self.messages.values():
            message.config(text="")
        self.start_button.config(state="disabled")
        self.status.config(text="Checking your settings...")
        threading.Thread(target=self.check, args=(settings,), daemon=True).start()

    def check(self, settings):
        try:
            self.events.put(("checked", settings, check_settings(settings)))
        except Exception as e:
            self.events.put(("check_failed", f"Could not check your settings: {type(e).__name__}: {e}"))

    def checked(self, settings, result):
        for name, text in result.warnings.items():
            self.messages[name].config(text=text, foreground=WARNING_COLOR)
            log.warning(text)
        for name, text in result.errors.items():
            self.messages[name].config(text=text, foreground=ERROR_COLOR)
        if not result.ok:
            log.error("Please fix the fields marked in red, then press Start again.")
            self.set_status("Stopped")
            return
        try:
            save_settings(settings)
        except OSError as e:
            log.error(f"Could not save your settings: {e}")
        self.runner.start(settings)

    def stop(self):
        self.stop_button.config(state="disabled")
        self.status.config(text="Stopping...")
        threading.Thread(target=self.runner.stop, daemon=True).start()

    def set_status(self, status):
        self.status.config(text=status)
        stopped = status == "Stopped"
        self.start_button.config(state="normal" if stopped else "disabled")
        self.stop_button.config(state="disabled" if stopped else "normal")

    def poll(self):
        while True:
            try:
                event, *args = self.events.get_nowait()
            except queue.Empty:
                break
            if event == "log":
                self.append_log(args[0])
            elif event == "status":
                self.set_status(args[0])
            elif event == "checked":
                self.checked(*args)
            elif event == "check_failed":
                log.error(args[0])
                self.set_status("Stopped")
        self.root.after(100, self.poll)

    def append_log(self, line):
        self.log_box.config(state="normal")
        self.log_box.insert("end", line + "\n")
        self.log_box.see("end")
        self.log_box.config(state="disabled")

    def close(self):
        self.runner.stop()
        self.root.destroy()


def run_window():
    if sys.platform == "win32":
        try:  # sharp text on high-resolution Windows screens
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    root = tk.Tk()
    SetupWindow(root)
    root.mainloop()

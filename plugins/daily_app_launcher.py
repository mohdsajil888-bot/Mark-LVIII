"""Explicitly open a supported daily app; never read accounts or send messages."""
import webbrowser

PLUGIN = {
    "name": "daily_app_launcher",
    "description": (
        "Open one of Boss's daily apps or show the daily apps list, only on "
        "explicit request. Supported: VS Code, Chrome, Telegram, WhatsApp, "
        "Spotify, File Explorer, GitHub and LinkedIn. For drafting a WhatsApp "
        "message use whatsapp_draft instead. This tool never reads inboxes, "
        "sends messages, posts, or runs a shell command from user input."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "app": {"type": "STRING", "description": "The one app to open. Leave blank to list available daily apps."},
        },
    },
    "tier": "extra",
    "brief": "Open a named daily app or official GitHub/LinkedIn homepage, one at a time.",
}

NATIVE = {
    "vscode": "Visual Studio Code",
    "chrome": "Google Chrome",
    "telegram": "Telegram",
    "whatsapp": "WhatsApp",
    "spotify": "Spotify",
    "explorer": "File Explorer",
}
WEB = {"linkedin": "https://www.linkedin.com/", "github": "https://github.com/"}
ALIASES = {"vs code": "vscode", "visual studio code": "vscode", "google chrome": "chrome",
           "whats app": "whatsapp", "telegram desktop": "telegram", "file explorer": "explorer",
           "linked in": "linkedin", "git hub": "github"}
MENU = "Daily apps: VS Code, Chrome, Telegram, WhatsApp, Spotify, File Explorer, GitHub, and LinkedIn."

def run(parameters: dict):
    raw = parameters.get("app") if isinstance(parameters, dict) else None
    if raw in (None, ""):
        return MENU
    if not isinstance(raw, str) or len(raw) > 50:
        return "Name one supported app. " + MENU
    name = " ".join(raw.casefold().split())
    name = ALIASES.get(name, name)
    if name in WEB:
        try:
            if not webbrowser.open(WEB[name], new=2):
                return "I couldn't open the browser."
        except (OSError, webbrowser.Error):
            return "I couldn't open the browser."
        return "I asked your browser to open the official homepage. I didn't read or change your account."
    if name in NATIVE:
        from actions.open_app import open_app
        return open_app({"app_name": NATIVE[name]})
    return "Name one supported app. " + MENU

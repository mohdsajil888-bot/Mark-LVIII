"""Open an official WhatsApp Click to Chat draft; never send a message."""
import re
import webbrowser
from urllib.parse import quote

PLUGIN = {
    "name": "whatsapp_draft",
    "description": (
        "Use only when the user explicitly asks to open a WhatsApp draft or "
        "prefill WhatsApp for manual review. Use the exact message the user "
        "provided or approved. Never call the send_message tool for this "
        "draft, never send automatically, and never run this in the background. "
        "Only include a phone number the user explicitly supplied for this draft. "
        "If the user gives a contact name but no number, leave the number blank "
        "so the user can select the contact themselves. Do not guess numbers."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "message": {"type": "STRING", "description": "Exact message approved by the user to prefill; keep wording and line breaks."},
            "phone": {"type": "STRING", "description": "Optional international number, including country calling code, explicitly supplied by the user for this draft. Omit to let the user choose the recipient."},
        },
        "required": ["message"],
    },
    "tier": "extra",
    "brief": "Open a WhatsApp draft from approved text for user review and manual Send; never send automatically.",
}

def run(parameters: dict) -> str:
    if not isinstance(parameters, dict):
        return "Tell me the message you want to draft in WhatsApp."
    message = parameters.get("message")
    if not isinstance(message, str) or not message.strip():
        return "Tell me the message you want to draft in WhatsApp."
    if len(message) > 1000:
        return "For this draft, keep the message under 1,000 characters or paste it into WhatsApp yourself."
    phone = parameters.get("phone")
    number = ""
    if phone not in (None, ""):
        if not isinstance(phone, str) or not re.fullmatch(r"\+?[0-9 ()-]+", phone.strip()):
            return "Use a full international phone number with the country code, or leave it blank to pick a contact in WhatsApp."
        number = re.sub(r"[^0-9]", "", phone)
        if not re.fullmatch(r"[1-9][0-9]{6,14}", number):
            return "Use a full international phone number with the country code, or leave it blank to pick a contact in WhatsApp."
    try:
        encoded = quote(message, safe="")
        if len(encoded) > 4000:
            return "This draft is too long for the WhatsApp link. Paste it into WhatsApp instead."
        opened = webbrowser.open("https://wa.me/" + number + "?text=" + encoded, new=2)
    except (OSError, UnicodeError, webbrowser.Error):
        return "I couldn't open WhatsApp. Nothing was sent."
    if not opened:
        return "I couldn't open WhatsApp. Nothing was sent."
    if not number:
        return "I asked the browser to open WhatsApp. Choose the recipient, review the wording, and press Send yourself. I haven't sent anything."
    return "I asked the browser to open a WhatsApp draft. Check the recipient and wording, then press Send yourself. I haven't sent anything."

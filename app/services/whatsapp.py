"""WhatsApp link generation."""
from urllib.parse import quote


def whatsapp_link(phone: str, message: str = "") -> str:
    """Generate a wa.me link for a phone number and optional message."""
    digits = "".join(ch for ch in phone if ch.isdigit())
    if not digits:
        return ""
    url = f"https://wa.me/{digits}"
    if message:
        url += f"?text={quote(message)}"
    return url
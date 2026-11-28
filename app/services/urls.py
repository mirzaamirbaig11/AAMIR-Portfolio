"""URL validation for external links."""
from urllib.parse import urlparse


def is_safe_url(url: str | None) -> bool:
    """Return True if the URL is an http/https link with a valid host."""
    if not url:
        return True
    url = url.strip()
    if not url:
        return True
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False
    if not parsed.hostname:
        return False
    # Block local/private hosts that could be used for SSRF
    hostname = parsed.hostname.lower()
    if hostname in ("localhost", "127.0.0.1", "::1", "0.0.0.0"):
        return False
    if hostname.startswith("192.168.") or hostname.startswith("10.") or hostname.startswith("172.16."):
        return False
    return True
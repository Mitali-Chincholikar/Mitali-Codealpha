"""Finding email addresses in text.

The regex is deliberately conservative: it only accepts addresses that look
like real ones, which means fewer false positives from things like version
strings (``python3.11@`` style junk) and file paths.
"""

import re
from pathlib import Path

# Local part: letters, digits and . _ % + -   Domain: labels and a real TLD.
EMAIL_RE = re.compile(
    r"(?<![\w.%+-])"
    r"[A-Za-z0-9](?:[A-Za-z0-9._%+-]{0,62}[A-Za-z0-9])?"
    r"@"
    r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+"
    r"[A-Za-z]{2,24}"
    r"(?![\w-])(?!\.\w)"
)

# Obvious non-addresses that still match the pattern.
_FAKE_TLDS = {"png", "jpg", "jpeg", "gif", "svg", "pdf", "txt", "py", "js", "css"}


def extract_emails(text):
    """Return sorted, de-duplicated, lowercased addresses from text."""
    if not text:
        return []

    found = set()
    for match in EMAIL_RE.finditer(text):
        address = match.group(0).strip().strip(".,;:").lower()
        local, _, domain = address.partition("@")
        tld = domain.rsplit(".", 1)[-1]

        if len(local) > 64 or len(address) > 254:
            continue                      # RFC limits
        if tld in _FAKE_TLDS:
            continue                      # "logo@2x.png" is not an email
        if ".." in address:
            continue

        found.add(address)

    return sorted(found)


def scan_file(path):
    """Extract addresses from a text file, tolerating odd encodings."""
    path = Path(path)
    raw = path.read_bytes()

    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        # UTF-16 only when the byte order mark says so - guessing otherwise
        # turns Latin-1 text into noise that silently matches nothing.
        try:
            return extract_emails(raw.decode("utf-16"))
        except UnicodeDecodeError:
            pass

    try:
        return extract_emails(raw.decode("utf-8"))
    except UnicodeDecodeError:
        return extract_emails(raw.decode("latin-1"))


def write_emails(path, addresses):
    """Write one address per line. Returns the path written."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(addresses) + ("\n" if addresses else ""),
                    encoding="utf-8")
    return path

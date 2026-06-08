import re

_CREDENTIAL_URL_RE = re.compile(r"(https?://)([^/@:\s]+)(?::([^/@\s]*))?@")


def redact_credentials(text: str) -> str:
    return _CREDENTIAL_URL_RE.sub(r"\1***@", text)

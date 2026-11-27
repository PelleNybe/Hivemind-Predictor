# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

import re


def is_safe_id(id_str: str) -> bool:
    """Check if the provided ID consists only of alphanumeric characters and hyphens."""
    if not id_str or not isinstance(id_str, str):
        return False
    return bool(re.match(r"^[\w\-]+$", id_str))


def sanitize_csv_field(value):
    """
    Sanitize CSV field to prevent CSV Injection (DDE Injection).
    Prepend dangerous starting characters with a single quote.
    """
    if not isinstance(value, str):
        return value
    if value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return f"'{value}"
    return value


SENSITIVE_KEYS = {
    "password",
    "token",
    "api_key",
    "secret",
    "authorization",
    "secret_key",
}


def redact_sensitive_data(data):
    """
    Recursively remove or redact sensitive data from dictionaries and lists.
    """
    if isinstance(data, dict):
        redacted = {}
        for k, v in data.items():
            if isinstance(k, str) and any(sk in k.lower() for sk in SENSITIVE_KEYS):
                redacted[k] = "***REDACTED***"
            else:
                redacted[k] = redact_sensitive_data(v)
        return redacted
    elif isinstance(data, list):
        return [redact_sensitive_data(item) for item in data]
    else:
        return data

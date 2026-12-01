"""Parsing of user-entered memory addresses (decimal and hexadecimal)."""
import re

_SPLIT = re.compile(r"[,\s;]+")


def parse_address(token, default_base=10):
    """Convert one text token to a non-negative integer address.

    Rules
    -----
    * "0x1A"  -> always hexadecimal
    * "1Ah"   -> always hexadecimal (trailing h)
    * anything else uses ``default_base`` (10 or 16)
    """
    if isinstance(token, int):
        if token < 0:
            raise ValueError(f"Address cannot be negative: {token}")
        return token
    if default_base not in (10, 16):
        raise ValueError("default_base must be 10 or 16")
    t = str(token).strip().lower().replace("_", "")
    if not t:
        raise ValueError("Empty address")
    if t.startswith("0x"):
        base, digits = 16, t[2:]
    elif t.endswith("h") and len(t) > 1:
        base, digits = 16, t[:-1]
    else:
        base, digits = default_base, t
    if not re.fullmatch(r"[0-9a-f]+", digits) or (
            base == 10 and not digits.isdigit()):
        kind = "hexadecimal" if base == 16 else "decimal"
        raise ValueError(f"Invalid {kind} address: '{token}'")
    return int(digits, base)


def parse_address_list(text, default_base=10):
    """Parse many addresses separated by commas, spaces, semicolons or newlines.

    Raises ValueError listing every bad token.
    """
    tokens = [t for t in _SPLIT.split(text.strip()) if t]
    if not tokens:
        raise ValueError("No addresses entered")
    values, bad = [], []
    for tok in tokens:
        try:
            values.append(parse_address(tok, default_base))
        except ValueError:
            bad.append(tok)
    if bad:
        raise ValueError("Invalid address(es): " + ", ".join(bad))
    return values

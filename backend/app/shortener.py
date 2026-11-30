"""Base62 encoding of an integer id into a short code.

A monotonically increasing counter in Redis gives each URL a unique integer id;
base62 keeps the code compact (62^4 ~= 14.7M codes in 4 chars).
"""

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
BASE = len(ALPHABET)


def encode(n: int) -> str:
    """Encode a non-negative integer to a base62 string."""
    if n < 0:
        raise ValueError("id must be non-negative")
    if n == 0:
        return ALPHABET[0]
    out = []
    while n > 0:
        n, rem = divmod(n, BASE)
        out.append(ALPHABET[rem])
    return "".join(reversed(out))


def decode(code: str) -> int:
    """Inverse of encode (handy for tests / debugging)."""
    n = 0
    for ch in code:
        n = n * BASE + ALPHABET.index(ch)
    return n

"""Base58 and Base58Check — the Bitcoin/Dogecoin address encoding.

Self-contained (stdlib `hashlib` only). The first ported brick: it has no
elliptic-curve dependency, so it can be tested directly against known on-chain
Dogecoin addresses.
"""

import hashlib

ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_INDEX = {c: i for i, c in enumerate(ALPHABET)}


def b58encode(data: bytes) -> str:
    """Encode bytes as base58 (no checksum). Leading zero bytes → leading '1's."""
    n = int.from_bytes(data, "big")
    out = []
    while n > 0:
        n, r = divmod(n, 58)
        out.append(ALPHABET[r])
    pad = len(data) - len(data.lstrip(b"\x00"))
    return "1" * pad + "".join(reversed(out))


def b58decode(s: str) -> bytes:
    """Decode a base58 string to bytes. Leading '1's → leading zero bytes."""
    n = 0
    for c in s:
        try:
            n = n * 58 + _INDEX[c]
        except KeyError:
            raise ValueError(f"invalid base58 character: {c!r}")
    body = n.to_bytes((n.bit_length() + 7) // 8, "big") if n else b""
    pad = len(s) - len(s.lstrip("1"))
    return b"\x00" * pad + body


def _double_sha256(b: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def b58check_encode(version: int, payload: bytes) -> str:
    """version byte + payload + 4-byte double-SHA256 checksum, base58-encoded."""
    data = bytes([version]) + payload
    return b58encode(data + _double_sha256(data)[:4])


def b58check_decode(s: str) -> "tuple[int, bytes]":
    """Inverse of b58check_encode → (version, payload). Raises on bad checksum."""
    raw = b58decode(s)
    if len(raw) < 5:
        raise ValueError("base58check string too short")
    data, checksum = raw[:-4], raw[-4:]
    if _double_sha256(data)[:4] != checksum:
        raise ValueError("bad base58check checksum")
    return data[0], data[1:]

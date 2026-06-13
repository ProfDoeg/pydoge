"""Keys and addresses — Dogecoin key derivation and P2PKH addressing.

Elliptic-curve work is delegated to coincurve (libsecp256k1); this module is the
thin Dogecoin-flavored layer on top: pubkey compression, hash160, base58check
addressing with Dogecoin's version bytes, and WIF.

Default pubkey form is UNCOMPRESSED (04…) to match the apocrypha-era keys whose
addresses are already on chain. Pass compressed=True for the 33-byte form — note
it derives a DIFFERENT address, which is exactly why the default is explicit.
"""

import hashlib

import coincurve

from . import params
from .base58 import b58check_encode, b58check_decode


def hash160(b: bytes) -> bytes:
    """RIPEMD160(SHA256(b)) — the standard pubkey/script hash."""
    return hashlib.new("ripemd160", hashlib.sha256(b).digest()).digest()


def _priv_bytes(priv) -> bytes:
    """Normalize a private key (int, bytes, hex str, or short hex like '01') to 32 B."""
    if isinstance(priv, int):
        b = priv.to_bytes(32, "big")
    elif isinstance(priv, (bytes, bytearray)):
        b = bytes(priv)
    else:
        s = priv[2:] if priv.startswith("0x") else priv
        b = bytes.fromhex(s)
    if len(b) > 32:
        raise ValueError("private key longer than 32 bytes")
    return b.rjust(32, b"\x00")


def privtopub(priv, compressed: bool = False) -> str:
    """Private key → public key (hex). Uncompressed (04…) by default."""
    pk = coincurve.PublicKey.from_valid_secret(_priv_bytes(priv))
    return pk.format(compressed=compressed).hex()


def compress(pubkey_hex: str) -> str:
    """Any pubkey form → compressed (02…/03…) hex."""
    return coincurve.PublicKey(bytes.fromhex(pubkey_hex)).format(compressed=True).hex()


def decompress(pubkey_hex: str) -> str:
    """Any pubkey form → uncompressed (04…) hex."""
    return coincurve.PublicKey(bytes.fromhex(pubkey_hex)).format(compressed=False).hex()


def pubtoaddr(pubkey_hex: str, version: int = None) -> str:
    """Public key (hex) → Dogecoin P2PKH address."""
    version = params.PUBKEY_ADDRESS if version is None else version
    return b58check_encode(version, hash160(bytes.fromhex(pubkey_hex)))


def privtoaddr(priv, compressed: bool = False, version: int = None) -> str:
    """Private key → Dogecoin P2PKH address (via the matching pubkey form)."""
    return pubtoaddr(privtopub(priv, compressed=compressed), version=version)


def random_key() -> str:
    """A fresh random 32-byte private key, hex."""
    return coincurve.PrivateKey().secret.hex()


def encode_wif(priv, compressed: bool = False) -> str:
    """Private key → Dogecoin WIF (version 0x9e; +0x01 suffix if compressed)."""
    payload = _priv_bytes(priv)
    if compressed:
        payload = payload + b"\x01"
    return b58check_encode(params.SECRET_KEY, payload)


def decode_wif(wif: str) -> "tuple[str, bool]":
    """Dogecoin WIF → (privkey hex, compressed flag)."""
    version, payload = b58check_decode(wif)
    if version != params.SECRET_KEY:
        raise ValueError("not a Dogecoin WIF (wrong version byte)")
    if len(payload) == 33 and payload[-1] == 0x01:
        return payload[:32].hex(), True
    if len(payload) == 32:
        return payload.hex(), False
    raise ValueError("malformed WIF payload")

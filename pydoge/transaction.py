"""Transaction serialization — Dogecoin (Bitcoin-legacy) raw tx <-> dict.

The dict shape matches pybitcointools/cryptos so the quipu toolkit's tx-building
code is a drop-in: outpoint hashes are stored in DISPLAY (big-endian) form and
reversed to little-endian on the wire. Round-trip and txid are verified
byte-identical against real on-chain Dogecoin transactions (see tests).
"""

import hashlib
import struct

import coincurve

from . import params
from .base58 import b58check_decode
from .keys import privtopub, hash160, _priv_bytes

OP_RETURN = 0x6A
SIGHASH_ALL = 0x01


def _dsha(b: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def _varint(n: int) -> bytes:
    if n < 0xFD:
        return bytes([n])
    if n <= 0xFFFF:
        return b"\xfd" + n.to_bytes(2, "little")
    if n <= 0xFFFFFFFF:
        return b"\xfe" + n.to_bytes(4, "little")
    return b"\xff" + n.to_bytes(8, "little")


class _Reader:
    def __init__(self, b: bytes):
        self.b, self.i = b, 0

    def take(self, n: int) -> bytes:
        v = self.b[self.i:self.i + n]
        if len(v) != n:
            raise ValueError("unexpected end of transaction")
        self.i += n
        return v

    def u(self, n: int) -> int:
        return int.from_bytes(self.take(n), "little")

    def varint(self) -> int:
        x = self.u(1)
        return x if x < 0xFD else self.u(2 if x == 0xFD else 4 if x == 0xFE else 8)


def deserialize(txhex) -> dict:
    """Raw tx (hex str or bytes) → dict {version, ins, outs, locktime}."""
    raw = bytes.fromhex(txhex) if isinstance(txhex, str) else bytes(txhex)
    r = _Reader(raw)
    tx = {"version": r.u(4), "ins": [], "outs": [], "locktime": 0}
    for _ in range(r.varint()):
        prev = r.take(32)[::-1].hex()          # little-endian on wire → display
        index = r.u(4)
        script = r.take(r.varint()).hex()
        tx["ins"].append({"outpoint": {"hash": prev, "index": index},
                          "script": script, "sequence": r.u(4)})
    for _ in range(r.varint()):
        value = r.u(8)
        tx["outs"].append({"value": value, "script": r.take(r.varint()).hex()})
    tx["locktime"] = r.u(4)
    if r.i != len(raw):
        raise ValueError("trailing bytes after transaction")
    return tx


def serialize(tx: dict) -> str:
    """Dict → raw tx hex. Inverse of deserialize, byte-exact."""
    out = bytearray(struct.pack("<I", tx["version"]))
    out += _varint(len(tx["ins"]))
    for i in tx["ins"]:
        out += bytes.fromhex(i["outpoint"]["hash"])[::-1]   # display → little-endian
        out += struct.pack("<I", i["outpoint"]["index"])
        s = bytes.fromhex(i["script"])
        out += _varint(len(s)) + s
        out += struct.pack("<I", i["sequence"])
    out += _varint(len(tx["outs"]))
    for o in tx["outs"]:
        out += struct.pack("<Q", o["value"])
        s = bytes.fromhex(o["script"])
        out += _varint(len(s)) + s
    out += struct.pack("<I", tx["locktime"])
    return out.hex()


def txhash(txhex) -> str:
    """txid = reversed double-SHA256 of the serialized tx (display hex)."""
    raw = bytes.fromhex(txhex) if isinstance(txhex, str) else bytes(txhex)
    return _dsha(raw)[::-1].hex()


def _pushdata(data: bytes) -> bytes:
    n = len(data)
    if n < 0x4C:
        return bytes([n]) + data
    if n <= 0xFF:
        return bytes([0x4C, n]) + data
    if n <= 0xFFFF:
        return bytes([0x4D]) + n.to_bytes(2, "little") + data
    return bytes([0x4E]) + n.to_bytes(4, "little") + data


def mk_opreturn(data: bytes) -> str:
    """An OP_RETURN scriptPubKey (hex) carrying `data` (≤ 80 bytes by policy)."""
    return (bytes([OP_RETURN]) + _pushdata(data)).hex()


# --- building & signing -----------------------------------------------------

def addr_to_scriptpubkey(addr: str) -> str:
    """Dogecoin address → scriptPubKey hex (P2PKH for 'D', P2SH for '9'/'A')."""
    ver, h = b58check_decode(addr)
    if ver == params.PUBKEY_ADDRESS:
        return "76a914" + h.hex() + "88ac"          # OP_DUP OP_HASH160 .. OP_EQUALVERIFY OP_CHECKSIG
    if ver == params.SCRIPT_ADDRESS:
        return "a914" + h.hex() + "87"              # OP_HASH160 .. OP_EQUAL
    raise ValueError(f"unknown address version 0x{ver:02x}")


def mktx(ins, outs, version: int = 1, locktime: int = 0) -> dict:
    """Build an unsigned tx dict from inputs and outputs.

    ins: "txid:vout" strings, or dicts with "output"/"outpoint".
    outs: dicts with "value" and either "address" or "script".
    """
    tx = {"version": version, "ins": [], "outs": [], "locktime": locktime}
    for i in ins:
        if isinstance(i, str):
            h, idx = i.rsplit(":", 1)
        else:
            op = i.get("output", i.get("outpoint"))
            if isinstance(op, str):
                h, idx = op.rsplit(":", 1)
            else:
                h, idx = op["hash"], op["index"]
        tx["ins"].append({"outpoint": {"hash": h, "index": int(idx)},
                          "script": "", "sequence": 0xFFFFFFFF})
    for o in outs:
        spk = o["script"] if "script" in o else addr_to_scriptpubkey(o["address"])
        tx["outs"].append({"value": int(o["value"]), "script": spk})
    return tx


def sighash(tx: dict, index: int, subscript: str, hashcode: int = SIGHASH_ALL) -> bytes:
    """Legacy SIGHASH_ALL digest (32 B) for input `index`. `subscript` is the
    script being signed — the prevout scriptPubKey for P2PKH, or the redeem
    script for P2SH multisig. All other input scripts are blanked."""
    t = {"version": tx["version"], "locktime": tx["locktime"],
         "ins": [{"outpoint": x["outpoint"], "script": "", "sequence": x["sequence"]}
                 for x in tx["ins"]],
         "outs": [dict(o) for o in tx["outs"]]}
    t["ins"][index]["script"] = subscript
    preimage = bytes.fromhex(serialize(t)) + struct.pack("<I", hashcode)
    return _dsha(preimage)


def ecdsa_sign_digest(priv, digest32: bytes, hashcode: int = SIGHASH_ALL) -> bytes:
    """DER signature over a 32-byte digest (RFC 6979, low-S, via coincurve),
    with the 1-byte hashcode appended — ready to push into a scriptSig."""
    sk = coincurve.PrivateKey(_priv_bytes(priv))
    return sk.sign(digest32, hasher=None) + bytes([hashcode])


def sign(tx: dict, index: int, priv, compressed: bool = False) -> dict:
    """Sign input `index` as P2PKH with `priv`. Mutates and returns tx."""
    pub = bytes.fromhex(privtopub(priv, compressed=compressed))
    subscript = "76a914" + hash160(pub).hex() + "88ac"
    sig = ecdsa_sign_digest(priv, sighash(tx, index, subscript))
    tx["ins"][index]["script"] = (_pushdata(sig) + _pushdata(pub)).hex()
    return tx


def signall(tx: dict, priv, compressed: bool = False) -> dict:
    """Sign every input as P2PKH with the same key."""
    for i in range(len(tx["ins"])):
        sign(tx, i, priv, compressed=compressed)
    return tx

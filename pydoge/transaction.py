"""Transaction serialization — Dogecoin (Bitcoin-legacy) raw tx <-> dict.

The dict shape matches pybitcointools/cryptos so the quipu toolkit's tx-building
code is a drop-in: outpoint hashes are stored in DISPLAY (big-endian) form and
reversed to little-endian on the wire. Round-trip and txid are verified
byte-identical against real on-chain Dogecoin transactions (see tests).
"""

import hashlib
import struct

OP_RETURN = 0x6A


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

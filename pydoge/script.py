"""Scripts — multisig (the bordado) and the P2SH machinery.

Redeem-script construction, P2SH addressing, and multisig signing/assembly.
Digest signing is delegated to transaction.ecdsa_sign_digest (coincurve).
"""

from . import params
from .base58 import b58check_encode
from .keys import hash160
from .transaction import _pushdata, sighash, ecdsa_sign_digest

OP_CHECKMULTISIG = 0xAE


def _op_n(n: int) -> bytes:
    if not 1 <= n <= 16:
        raise ValueError("multisig m/n must be in 1..16")
    return bytes([0x50 + n])  # OP_1 = 0x51 … OP_16 = 0x60


def mk_multisig_script(pubkeys, m: int) -> str:
    """m-of-n redeem script (hex): OP_m <pub1>…<pubN> OP_n OP_CHECKMULTISIG."""
    s = _op_n(m)
    for p in pubkeys:
        s += _pushdata(bytes.fromhex(p))
    s += _op_n(len(pubkeys)) + bytes([OP_CHECKMULTISIG])
    return s.hex()


def mk_multisig_address(pubkeys, m: int, version: int = None) -> str:
    """m-of-n P2SH address (Dogecoin SCRIPT_ADDRESS version 0x16 → '9'/'A')."""
    version = params.SCRIPT_ADDRESS if version is None else version
    return b58check_encode(version, hash160(bytes.fromhex(mk_multisig_script(pubkeys, m))))


def multisign(tx, index, redeem_script: str, priv) -> str:
    """One witness's signature (DER + hashcode, hex) over a P2SH multisig input."""
    return ecdsa_sign_digest(priv, sighash(tx, index, redeem_script)).hex()


def apply_multisignatures(tx, index, redeem_script: str, sigs) -> dict:
    """Assemble the P2SH multisig scriptSig: OP_0 <sig…> <redeemScript>.

    The leading OP_0 is the well-known CHECKMULTISIG off-by-one dummy. Signatures
    must be in the same order as the pubkeys in the redeem script. Mutates and
    returns tx.
    """
    s = bytes([0x00])  # OP_0
    for sig in sigs:
        s += _pushdata(bytes.fromhex(sig))
    s += _pushdata(bytes.fromhex(redeem_script))
    tx["ins"][index]["script"] = s.hex()
    return tx

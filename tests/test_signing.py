"""Signing — the strongest test possible without a private key: every signature
already on chain must validate against the sighash we compute. If our sighash
matches Dogecoin consensus, the on-chain signatures verify against it; if it's
off by a byte, they won't.
"""

import coincurve
import pytest

from pydoge import transaction as tx, keys
from onchain_vectors import JOIN_HEX, read_pushes


def test_sighash_verifies_against_onchain_signatures():
    """For each input of the on-chain join, pull its (sig, pubkey) from the
    scriptSig, recompute the P2PKH sighash, and verify — no private key needed."""
    d = tx.deserialize(JOIN_HEX)
    checked = 0
    for i, inp in enumerate(d["ins"]):
        sig_full, pub = read_pushes(inp["script"])
        assert sig_full[-1] == tx.SIGHASH_ALL          # hashcode byte
        der = sig_full[:-1]
        subscript = "76a914" + keys.hash160(pub).hex() + "88ac"
        digest = tx.sighash(d, i, subscript)
        assert coincurve.PublicKey(pub).verify(der, digest, hasher=None)
        checked += 1
    assert checked == 2


def test_sign_produces_valid_signature():
    priv = keys.random_key()
    funder = keys.privtoaddr(priv)                      # P2PKH 'D…'
    spk = tx.addr_to_scriptpubkey(funder)
    t = tx.mktx(
        [{"output": "00" * 32 + ":0", "value": 100000}],
        [{"value": 90000, "address": funder}],
    )
    tx.sign(t, 0, priv)
    sig_full, pub = read_pushes(t["ins"][0]["script"])
    digest = tx.sighash(t, 0, spk)                      # subscript = prevout spk
    assert coincurve.PublicKey(pub).verify(sig_full[:-1], digest, hasher=None)
    assert tx.serialize(tx.deserialize(tx.serialize(t))) == tx.serialize(t)


def test_signing_is_deterministic_rfc6979():
    priv = keys.random_key()
    addr = keys.privtoaddr(priv)
    a = tx.mktx(["%s:0" % ("11" * 32)], [{"value": 1, "address": addr}])
    b = tx.mktx(["%s:0" % ("11" * 32)], [{"value": 1, "address": addr}])
    tx.sign(a, 0, priv)
    tx.sign(b, 0, priv)
    assert a["ins"][0]["script"] == b["ins"][0]["script"]

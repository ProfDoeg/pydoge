"""Multisig (the bordado) — script/address construction and sign→apply round-trip.

The round-trip is the key proof, and needs no external reference: build a 2-of-2
P2SH input, have both witnesses sign, assemble the scriptSig, then verify each
signature validates against the redeem-script sighash. That is exactly what a
validating node checks.
"""

import coincurve
import pytest

from pydoge import keys, transaction as tx, script
from onchain_vectors import read_pushes


def _two_keys():
    p1, p2 = keys.random_key(), keys.random_key()
    return (p1, keys.privtopub(p1)), (p2, keys.privtopub(p2))


def test_multisig_script_structure():
    (_, pub1), (_, pub2) = _two_keys()
    redeem = script.mk_multisig_script([pub1, pub2], 2)
    assert redeem[:2] == "52"                # OP_2 (m)
    assert redeem[-4:] == "52ae"             # OP_2 (n) OP_CHECKMULTISIG
    addr = script.mk_multisig_address([pub1, pub2], 2)
    assert addr[0] in ("9", "A")             # Dogecoin P2SH


def test_multisig_sign_apply_roundtrip_validates():
    (priv1, pub1), (priv2, pub2) = _two_keys()
    redeem = script.mk_multisig_script([pub1, pub2], 2)
    p2sh_spk = tx.addr_to_scriptpubkey(script.mk_multisig_address([pub1, pub2], 2))

    t = tx.mktx(
        [{"output": "00" * 32 + ":0", "value": 100000}],
        [{"value": 90000, "script": p2sh_spk}],
    )
    sig1 = script.multisign(t, 0, redeem, priv1)
    sig2 = script.multisign(t, 0, redeem, priv2)
    script.apply_multisignatures(t, 0, redeem, [sig1, sig2])

    # the assembled scriptSig: OP_0, two sigs, the redeem script
    assert t["ins"][0]["script"].startswith("00")        # leading OP_0 dummy
    items = [x for x in read_pushes(t["ins"][0]["script"]) if x]  # drop OP_0's empty
    assert items[-1].hex() == redeem         # redeem script is last
    assert len(items) == 3                   # 2 sigs + redeem

    # each signature validates against the redeem-script sighash
    digest = tx.sighash(t, 0, redeem)
    for sig_hex, pub in ((sig1, pub1), (sig2, pub2)):
        sig = bytes.fromhex(sig_hex)
        assert sig[-1] == tx.SIGHASH_ALL
        assert coincurve.PublicKey(bytes.fromhex(pub)).verify(sig[:-1], digest, hasher=None)


def test_multisig_address_matches_cryptos_if_present():
    """Cross-check against the library we're replacing, when it's installed."""
    cryptos = pytest.importorskip("cryptos")
    (_, pub1), (_, pub2) = _two_keys()
    ref = cryptos.Doge().mk_multisig_address([pub1, pub2], 2)
    if isinstance(ref, (tuple, list)):       # cryptos returns (redeem_script, address)
        ref = ref[-1]
    assert script.mk_multisig_address([pub1, pub2], 2) == ref

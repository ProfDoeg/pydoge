"""Key/address derivation, tested against an on-chain pubkey and a known vector.

The strongest vector needs no private key: apocrypha's public key is revealed in
the scriptSig of every tx it has signed on chain, and its address is published —
so pubtoaddr(that pubkey) must equal that address, exactly. The apocrypha key is
UNCOMPRESSED (04…), which is the case that matters for the corpus's txids.
"""

import pytest

from pydoge import keys

# apocrypha — uncompressed pubkey (from an on-chain scriptSig) → its Doge address
APOCRYPHA_PUB = (
    "047c88e9a4df6e9f45656c10bf66f28e28be235a15b64820b254f1b9eb2738314e"
    "6769f5c94da0c7640ffe76dcffca053b07a0804cd53a1c51ad03bfe0133ce8c5"
)
APOCRYPHA_ADDR = "D6zKNnkupqRbkB9p5rwix8QiobQWJazjyX"

# secp256k1 generator point (private key = 1) — a universal known-answer vector
G_COMPRESSED = "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798"
G_UNCOMPRESSED = (
    "0479be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798"
    "483ada7726a3c4655da4fbfc0e1108a8fd17b448a68554199c47d08ffb10d4b8"
)


def test_pubtoaddr_apocrypha_onchain():
    # the load-bearing real vector: on-chain pubkey → published address
    assert keys.pubtoaddr(APOCRYPHA_PUB) == APOCRYPHA_ADDR


def test_privtopub_generator_vector():
    assert keys.privtopub(1, compressed=True) == G_COMPRESSED
    assert keys.privtopub(1, compressed=False) == G_UNCOMPRESSED


def test_compress_decompress_roundtrip():
    assert keys.decompress(keys.compress(APOCRYPHA_PUB)) == APOCRYPHA_PUB.lower()
    assert keys.compress(keys.decompress(G_COMPRESSED)) == G_COMPRESSED


def test_compression_changes_the_address():
    # uncompressed vs compressed are DIFFERENT keys → DIFFERENT addresses.
    # This is why the apocrypha-era default is uncompressed (matches its txids).
    compressed_addr = keys.pubtoaddr(keys.compress(APOCRYPHA_PUB))
    assert compressed_addr != APOCRYPHA_ADDR


def test_privtoaddr_is_a_dogecoin_address():
    addr = keys.privtoaddr(keys.random_key())
    assert addr[0] == "D"  # Dogecoin P2PKH always leads with 'D'


def test_wif_roundtrip():
    priv = keys.random_key()
    assert keys.decode_wif(keys.encode_wif(priv, compressed=False)) == (priv, False)
    assert keys.decode_wif(keys.encode_wif(priv, compressed=True)) == (priv, True)


def test_wif_rejects_non_dogecoin():
    # a Bitcoin WIF (version 0x80) must be rejected
    from pydoge.base58 import b58check_encode
    btc_wif = b58check_encode(0x80, bytes(range(32)))
    with pytest.raises(ValueError):
        keys.decode_wif(btc_wif)

"""base58check tested against real on-chain Dogecoin addresses.

These are live mainnet addresses from the Colegio Invisible corpus — the
on-chain oracle in miniature. A P2PKH address ('D…') must decode to version
0x1e; P2SH ('9…'/'A…') to 0x16; and every address must round-trip exactly.
"""

import pytest

from pydoge import params
from pydoge.base58 import b58check_encode, b58check_decode, b58encode, b58decode

# (address, expected version byte) — real Dogecoin mainnet addresses
KNOWN = [
    ("D6zKNnkupqRbkB9p5rwix8QiobQWJazjyX", params.PUBKEY_ADDRESS),  # apocrypha (P2PKH 'D')
    ("9xth7DcLGb1nACScMBeSfDCfghhLKF7yqs", params.SCRIPT_ADDRESS),  # P2SH '9'
    ("A7pfCe2Cw9JD2C4vEZbpDmUZJy7B2TaefV", params.SCRIPT_ADDRESS),  # P2SH 'A'
    ("AD28bxzxyrd3a4Qgad2VNQ2eN5Leg8ozuw", params.SCRIPT_ADDRESS),  # P2SH 'A'
]


@pytest.mark.parametrize("addr,version", KNOWN)
def test_decode_version_and_hash_length(addr, version):
    v, payload = b58check_decode(addr)
    assert v == version
    assert len(payload) == 20  # hash160


@pytest.mark.parametrize("addr,version", KNOWN)
def test_roundtrip(addr, version):
    v, payload = b58check_decode(addr)
    assert b58check_encode(v, payload) == addr


def test_bad_checksum_rejected():
    bad = "D6zKNnkupqRbkB9p5rwix8QiobQWJazjyY"  # last char flipped
    with pytest.raises(ValueError):
        b58check_decode(bad)


def test_invalid_char_rejected():
    with pytest.raises(ValueError):
        b58decode("0OIl")  # none of these are in the base58 alphabet


def test_leading_zero_bytes_preserve_as_ones():
    assert b58decode(b58encode(b"\x00\x00\x05")) == b"\x00\x00\x05"

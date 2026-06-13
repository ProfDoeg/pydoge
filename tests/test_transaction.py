"""Transaction serialization, verified byte-identical against real on-chain txs.

Two live mainnet Dogecoin transactions (see onchain_vectors) are the oracle:
a clean 2-in/1-out P2PKH (the heal diamond's final join) and a knot bearing an
OP_RETURN (the combined quipu's root knot, payload beginning `c1dd 0001 ce …`).
For each: deserialize → serialize must reproduce the exact hex, and txhash must
reproduce the known txid.
"""

from pydoge import transaction as tx
from onchain_vectors import JOIN_TXID, JOIN_HEX, KNOT_TXID, KNOT_HEX

VECTORS = [(JOIN_TXID, JOIN_HEX), (KNOT_TXID, KNOT_HEX)]


def test_roundtrip_byte_identical():
    for _txid, hexstr in VECTORS:
        assert tx.serialize(tx.deserialize(hexstr)) == hexstr


def test_txhash_matches_chain():
    for txid, hexstr in VECTORS:
        assert tx.txhash(hexstr) == txid


def test_join_structure():
    d = tx.deserialize(JOIN_HEX)
    assert len(d["ins"]) == 2 and len(d["outs"]) == 1
    # the prevout display-hash is the sub-join txid (reversed from the wire)
    assert d["ins"][0]["outpoint"]["hash"] == (
        "6c6e4b0bbc241d1b112ff289246abd4373422d94754da683d3499d1794518119"
    )


def test_knot_opreturn_roundtrips_through_mk_opreturn():
    d = tx.deserialize(KNOT_HEX)
    opret = next(o["script"] for o in d["outs"] if o["script"].startswith("6a"))
    assert opret[:4] == "6a4b"                       # OP_RETURN + 75-byte push
    payload = bytes.fromhex(opret[4:])
    assert payload[:2].hex() == "c1dd"               # the quipu magic
    assert tx.mk_opreturn(payload) == opret          # rebuild it exactly

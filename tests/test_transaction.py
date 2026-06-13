"""Transaction serialization, verified byte-identical against real on-chain txs.

Two live mainnet Dogecoin transactions from the Colegio corpus serve as the
oracle: a clean 2-in/1-out P2PKH (the heal diamond's final join) and a knot
bearing an OP_RETURN (the combined quipu's root knot, whose payload literally
begins `c1dd 0001 ce …`). For each: deserialize → serialize must reproduce the
exact hex, and txhash must reproduce the known txid.
"""

from pydoge import transaction as tx

# the heal diamond's final join — 2 inputs, 1 P2PKH output
JOIN_TXID = "75a5bfd469ec2c82dc53d59c1c44665aa6271e260ccbb2946d2374f4a6506cd4"
JOIN_HEX = (
    "010000000219815194179d49d383a64d75942d427343bd6a2489f22f111b1d24bc0b4b6e6c"
    "000000008b483045022100eb973972a519d16e359ca3474d50ba3813299a535056ea39e398"
    "acafb592d35102203f61feda0a29f847685339e3528b69ff78fa50d9ff48199841e7fec277"
    "22baff0141047c88e9a4df6e9f45656c10bf66f28e28be235a15b64820b254f1b9eb273831"
    "4e6769f5c94da0c7640ffe76dcffca053b07a0804cd53a1c51ad03bfe0133ce8c5ffffffff"
    "87539a5918c05ac6dcf6b68120cd57a38e558cf22db274fad5d31c70187cb9b4000000008a"
    "473044022038c5fbdaf9aeada04f92ab93b48a6257ea362e11cb5604f5b2e326555891086a"
    "02205626838e90cdd19cbdf7ba58bb54705f53801da112dd1a2aac2cd3d04ba819ca014104"
    "7c88e9a4df6e9f45656c10bf66f28e28be235a15b64820b254f1b9eb2738314e6769f5c94da"
    "0c7640ffe76dcffca053b07a0804cd53a1c51ad03bfe0133ce8c5ffffffff012adf3832060"
    "000001976a914144739367df0ff8d1c61d03704298d49cf93ef3f88ac00000000"
)

# the combined quipu's root knot — 1 input, P2PKH change + OP_RETURN(c1dd…)
KNOT_TXID = "8390eb861cfb6035683d163c8dfcfbc1500550a7f5c96eddfdaff6624ca02e7f"
KNOT_HEX = (
    "010000000125800f5db361f7f4ee12350166849009daa47971b63e47fe2288b571b56e3597"
    "000000008a47304402205553b00275bf8a4d703c1c9ccc9765be3c22bfe6438dcf2306e090e"
    "813d2c7180220396f25e3c5c6b1de797b220fdca1ea4df2bdb22bd27ecffd182815eb4f9dd3"
    "740141047c88e9a4df6e9f45656c10bf66f28e28be235a15b64820b254f1b9eb2738314e676"
    "9f5c94da0c7640ffe76dcffca053b07a0804cd53a1c51ad03bfe0133ce8c5ffffffff020d48"
    "de02000000001976a914144739367df0ff8d1c61d03704298d49cf93ef3f88ac0000000000"
    "0000004d6a4bc1dd0001ce02000102e8ad3f456172746820e2809420746865204974616c69"
    "616e204a6f75726e65792075706f6e2074686520776f726c64277320636f6173747320616e"
    "64206c616b657300000000"
)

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
    # strip OP_RETURN (6a) + single-byte push (4b = 75) → the 75-byte payload
    assert opret[:4] == "6a4b"
    payload = bytes.fromhex(opret[4:])
    assert payload[:4].hex() == "c1dd0001"[:8]           # the quipu magic + version
    assert tx.mk_opreturn(payload) == opret              # rebuild it exactly

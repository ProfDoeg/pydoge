"""Real on-chain Dogecoin transactions from the Colegio corpus — the test oracle.

Shared by the transaction and signing tests. Public chain data; no secrets.
"""

# the heal diamond's final join — 2 inputs, 1 P2PKH output (apocrypha)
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


def read_pushes(script_hex):
    """Parse a script's pushed data items → list of bytes (skips bare opcodes)."""
    b = bytes.fromhex(script_hex)
    i, out = 0, []
    while i < len(b):
        op = b[i]; i += 1
        if op < 0x4C:
            n = op
        elif op == 0x4C:
            n = b[i]; i += 1
        elif op == 0x4D:
            n = int.from_bytes(b[i:i + 2], "little"); i += 2
        elif op == 0x4E:
            n = int.from_bytes(b[i:i + 4], "little"); i += 4
        else:
            continue  # a bare opcode (OP_0, OP_m, …) — no pushed data
        out.append(b[i:i + n]); i += n
    return out

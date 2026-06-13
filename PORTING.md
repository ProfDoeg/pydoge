# Porting map — `cryptos` → `pydoge`

The surface the quipu toolkit actually uses, mapped from a grep of every
`cryptos`/`dogecs` call across the codebase. **The tests define what we need:**
anything no test exercises gets cut. Each item is ported only when it has a test
that passes byte-identical against the on-chain corpus.

## The test oracle (free and enormous)

Every Dogecoin transaction the old `cryptos` ever built sits on chain — tens of
thousands of them across the quipu corpus. The contract for every ported
function:

> rebuild / re-derive with `pydoge`, assert **byte-identical** output
> (serialized tx, txid, address string) against the on-chain reference.

This is the same rigor as the coincurve determinism proof, applied to
construction. A single-byte divergence is a stop, not a warning — this is money
code. Pull reference txs with `dogecoin-cli getrawtransaction` into
`tests/vectors/` (gitignored; regenerable).

## Surface checklist

### foundations  ✅ done
- [x] `base58` — base58check encode / decode  (`pydoge/base58.py`)
- [x] Dogecoin params — address/key version bytes  (`pydoge/params.py`)

### keys & addresses  ✅ done  (`pydoge/keys.py`)
- [x] `privtopub` — privkey → pubkey (coincurve)
- [x] `compress` / `decompress` — pubkey form
- [x] `pubtoaddr` — pubkey → P2PKH address (hash160 + base58check, version 0x1e)
      — verified against apocrypha's on-chain pubkey → published address
- [x] `privtoaddr` — privkey → address
- [x] `random_key`
- [x] `encode_wif` / `decode_wif` (version 0x9e)

### transactions  — serialization core ✅  (`pydoge/transaction.py`)
- [x] `deserialize` — raw hex → tx dict (pybitcointools-compatible shape)
- [x] `serialize` — tx dict → raw hex  (round-trip byte-identical vs 2 on-chain txs)
- [x] `txhash` — txid (reversed double-SHA256)  (matches both on-chain txids)
- [x] `mk_opreturn` — OP_RETURN output  (rebuilds the c1dd knot's script exactly)
- [ ] `mktx` — build a tx from inputs + outputs
- [ ] sighash — the signing-form serialization (SIGHASH_ALL)
- [ ] `signall` / `sign` — sign each input (ECDSA via coincurve; RFC 6979, low-S)

### multisig (the bordado)
- [ ] `mk_multisig_script` / `mk_multisig_address` — P2SH multisig (version 0x16)
- [ ] `multisign` — sign one multisig input
- [ ] `apply_multisignatures` — assemble the multisig scriptSig

### cut (do NOT port)
- other coins (Bitcoin, Litecoin, …)  ·  network/API clients (`pushtx`,
  `fetchtx` → use the node's RPC)  ·  HD / BIP32 / BIP39  ·  the pure-Python
  ECDSA (coincurve replaces it)  ·  everything else in pybitcointools.

# pydoge

A small, owned, tested **Dogecoin transaction library** for Python — build,
serialize, sign, and address Dogecoin transactions, and nothing else.

```
  colegio   (quipu toolkit)
     │ imports
     ▼
  pydoge    ← you are here:  build · serialize · address · multisig
     │ imports
     ▼
  coincurve (libsecp256k1 ECDSA)
```

## Why this exists

The quipu toolkit ([Colegio Invisible](https://github.com/ProfDoeg/Colegio_Invisible))
has long depended on **`cryptos`** (the `primal100/pybitcointools` fork, itself
descended from Vitalik Buterin's *pybitcointools*) for transaction construction
and signing. It works, but it's fragile: unmaintained upstream, a sprawling
surface covering dozens of coins and features we never touch, pinned to one exact
version because anything else breaks, with a quirky API that has bitten us more
than once.

`pydoge` is the fix — not by living with the fragility, and not by rewriting in
C++, but by **owning a clean slice**:

- **gutted** — only the ~18 functions actually used (tx build/serialize,
  address/key derivation, multisig, base58/hash). Everything else — the other
  coins, the network/API clients, the BIP wallet machinery, the slow pure-Python
  ECDSA — is *cut*.
- **tested** — and the test oracle is free and enormous: every Dogecoin
  transaction the old code ever built sits on chain. The contract is "rebuild it
  with `pydoge`, assert byte-identical." A single-byte divergence is a stop.
- **fast** — ECDSA is delegated to [`coincurve`](https://github.com/ofek/coincurve)
  (the libsecp256k1 bindings), ~30× faster than the pure-Python signer it replaces.
- **ours** — maintained, scoped, and quipu-agnostic. It knows nothing about
  quipu; it just speaks Dogecoin.

## Scope

**In:** raw transaction build / serialize / deserialize · P2PKH and P2SH address
and key derivation · multisig script construction · base58check · sighashing ·
deterministic (RFC 6979) signing via coincurve.

**Out (by design):** other coins · network/blockchain API clients · HD/BIP32/39
wallets · the pure-Python EC math (use coincurve).

## Status

**Early.** The package is being ported function-by-function from `cryptos`, each
verified byte-identical against the on-chain corpus. See [`PORTING.md`](PORTING.md)
for the surface map and progress.

## License

MIT. Portions derived from `cryptos` (`primal100/pybitcointools`) and
*pybitcointools* (Vitalik Buterin), used under the MIT License. See
[`LICENSE`](LICENSE).

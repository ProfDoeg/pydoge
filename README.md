# pydoge

A Dogecoin transaction library. Build, serialize, sign, address. Nothing else.

```
colegio → pydoge → coincurve
```

Owned, gutted, tested. ECDSA via coincurve (libsecp256k1). The oracle is the
chain: every operation is byte-identical to its on-chain corpus, or it is wrong.

**In** — raw tx build / serialize / deserialize · P2PKH + P2SH keys and
addresses · multisig · base58check · sighash · RFC-6979 signing.

**Out** — other coins · network clients · HD wallets · pure-Python EC math.

See [`PORTING.md`](PORTING.md) for the surface.

## License

MIT. Portions derived from `cryptos` (primal100/pybitcointools) and
*pybitcointools* (Vitalik Buterin), under MIT. See [`LICENSE`](LICENSE).

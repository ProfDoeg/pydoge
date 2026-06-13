"""pydoge — a small, owned, tested Dogecoin transaction library.

Build, serialize, sign, and address Dogecoin transactions, and nothing else.
Forked and gutted from `cryptos` (primal100/pybitcointools); ECDSA delegated to
coincurve. Quipu-agnostic — it just speaks Dogecoin.

See PORTING.md for the surface map and progress.
"""

__version__ = "0.0.1"

from . import params, keys, transaction, script
from .base58 import b58check_encode, b58check_decode, b58encode, b58decode
from .keys import (
    privtopub, privtoaddr, pubtoaddr, compress, decompress,
    random_key, hash160, encode_wif, decode_wif,
)
from .transaction import (
    deserialize, serialize, txhash, mk_opreturn,
    mktx, sighash, sign, signall, addr_to_scriptpubkey,
)
from .script import (
    mk_multisig_script, mk_multisig_address, multisign, apply_multisignatures,
)

__all__ = [
    "params", "keys", "transaction", "script",
    "b58check_encode", "b58check_decode", "b58encode", "b58decode",
    "privtopub", "privtoaddr", "pubtoaddr", "compress", "decompress",
    "random_key", "hash160", "encode_wif", "decode_wif",
    "deserialize", "serialize", "txhash", "mk_opreturn",
    "mktx", "sighash", "sign", "signall", "addr_to_scriptpubkey",
    "mk_multisig_script", "mk_multisig_address", "multisign", "apply_multisignatures",
]

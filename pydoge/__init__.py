"""pydoge — a small, owned, tested Dogecoin transaction library.

Build, serialize, sign, and address Dogecoin transactions, and nothing else.
Forked and gutted from `cryptos` (primal100/pybitcointools); ECDSA delegated to
coincurve. Quipu-agnostic — it just speaks Dogecoin.

See PORTING.md for the surface map and progress.
"""

__version__ = "0.0.1"

from . import params, keys
from .base58 import b58check_encode, b58check_decode, b58encode, b58decode
from .keys import (
    privtopub, privtoaddr, pubtoaddr, compress, decompress,
    random_key, hash160, encode_wif, decode_wif,
)

__all__ = [
    "params", "keys",
    "b58check_encode", "b58check_decode", "b58encode", "b58decode",
    "privtopub", "privtoaddr", "pubtoaddr", "compress", "decompress",
    "random_key", "hash160", "encode_wif", "decode_wif",
]

"""pydoge — a small, owned, tested Dogecoin transaction library.

Build, serialize, sign, and address Dogecoin transactions, and nothing else.
Forked and gutted from `cryptos` (primal100/pybitcointools); ECDSA delegated to
coincurve. Quipu-agnostic — it just speaks Dogecoin.

See PORTING.md for the surface map and progress.
"""

__version__ = "0.0.1"

from . import params
from .base58 import b58check_encode, b58check_decode, b58encode, b58decode

__all__ = [
    "params",
    "b58check_encode",
    "b58check_decode",
    "b58encode",
    "b58decode",
]

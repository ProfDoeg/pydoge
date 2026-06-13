"""Dogecoin mainnet parameters.

Address and key version bytes, from Dogecoin Core's chainparams.cpp
(CMainParams base58Prefixes). These determine the leading character of an
address: P2PKH 'D', P2SH '9'/'A'.
"""

PUBKEY_ADDRESS = 0x1E  # 30  — P2PKH address; encodes to a leading 'D'
SCRIPT_ADDRESS = 0x16  # 22  — P2SH address; encodes to a leading '9' or 'A'
SECRET_KEY = 0x9E      # 158 — WIF private-key prefix

# Sanity: P2PKH version is one below the WIF/script values people often confuse.
assert PUBKEY_ADDRESS == 30 and SCRIPT_ADDRESS == 22 and SECRET_KEY == 158

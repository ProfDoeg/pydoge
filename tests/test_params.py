from pydoge import params


def test_dogecoin_version_bytes():
    assert params.PUBKEY_ADDRESS == 0x1E
    assert params.SCRIPT_ADDRESS == 0x16
    assert params.SECRET_KEY == 0x9E

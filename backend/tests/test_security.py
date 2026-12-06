from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_hash_is_not_the_plain_password():
    hashed = hash_password("Password@123")
    assert hashed != "Password@123"


def test_correct_password_is_accepted():
    hashed = hash_password("Password@123")
    assert verify_password("Password@123", hashed) is True


def test_wrong_password_is_rejected():
    hashed = hash_password("Password@123")
    assert verify_password("wrong-password", hashed) is False


def test_password_longer_than_72_bytes_is_rejected():
    hashed = hash_password("a" * 72)
    assert verify_password("a" * 73, hashed) is False


def test_token_contains_user_and_role():
    token = create_access_token(user_id=3, role="doctor", clinic_id=1)
    payload = decode_access_token(token)
    assert payload["sub"] == "3"
    assert payload["role"] == "doctor"
    assert payload["clinic_id"] == 1


def test_garbage_token_is_rejected():
    assert decode_access_token("not-a-real-token") is None


def test_tampered_token_is_rejected():
    token = create_access_token(user_id=3, role="doctor", clinic_id=1)
    assert decode_access_token(token + "x") is None
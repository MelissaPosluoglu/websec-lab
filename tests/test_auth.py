from websec_lab.lab.auth import (
    hash_password,
    verify_password,
)

PASSWORD = "synthetic-lab-passphrase"

def test_password_hash_uses_argon2id():
    hashed_password = hash_password(PASSWORD)

    assert hashed_password.startswith("$argon2id$")
    assert hashed_password != PASSWORD

def test_identical_passwords_produce_different_hashes():
    first_hash = hash_password(PASSWORD)
    second_hash = hash_password(PASSWORD)

    assert first_hash != second_hash

def test_correct_password_is_verified():
    hashed_password = hash_password(PASSWORD)

    assert verify_password(PASSWORD, hashed_password) is True

def test_incorrect_password_is_rejected():
    hashed_password = hash_password(PASSWORD)

    assert verify_password(
        "incorrect-password",
        hashed_password,
    ) is False

def test_invalid_hash_is_rejected():
    assert verify_password(
        PASSWORD,
        "invalid-hash",
    ) is False
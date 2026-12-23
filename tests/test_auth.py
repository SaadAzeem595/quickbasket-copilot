from unittest.mock import patch

import pytest
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from argon2.low_level import Type

from copilot.auth import Authenticator, CustomerAccount


@pytest.fixture
def accounts() -> list[CustomerAccount]:
    hasher = PasswordHasher()
    return [
        CustomerAccount(customer_id="Test-A", password_hash=hasher.hash(" synthetic A ")),
        CustomerAccount(customer_id="Test-B", password_hash=hasher.hash("synthetic B")),
    ]


def test_A1_identity(accounts: list[CustomerAccount]) -> None:
    auth = Authenticator(accounts)
    assert auth.verify(customer_id="Test-A", password=" synthetic A ") == "Test-A"
    assert auth.verify(customer_id="Test-B", password="synthetic B") == "Test-B"
    assert auth.verify(customer_id="Test-A", password="synthetic B") is None
    assert auth.verify(customer_id="Test-A", password="synthetic A") is None


def test_A1_failure_and_dummy(accounts: list[CustomerAccount]) -> None:
    auth = Authenticator(accounts)
    with patch.object(PasswordHasher, "verify", autospec=True, return_value=False) as verify:
        assert auth.verify(customer_id="Test-A", password="wrong") is None
        assert auth.verify(customer_id="test-a", password="wrong") is None
        assert verify.call_count == 2
        real, dummy = (call.args[1] for call in verify.call_args_list)
        assert real == accounts[0].password_hash
        assert dummy != real and not PasswordHasher().check_needs_rehash(dummy)
        verify.return_value = True
        assert auth.verify(customer_id="missing", password="wrong") is None


def test_A1_validation() -> None:
    auth = Authenticator([])
    with patch.object(PasswordHasher, "verify") as verify:
        for value in ("", None, 1, b"bytes", "x" * 257):
            assert auth.verify(customer_id="Test-A", password=value) is None
        for value in ("", None, 1, "bad id", "x" * 65):
            assert auth.verify(customer_id=value, password="fixture") is None
        assert auth.verify(customer_id="Test-A") is None
        assert auth.verify(password="fixture") is None
        assert auth.verify(customer_id="Test-A", password="fixture", extra=True) is None
        verify.assert_not_called()


def test_A1_argon2id_salts() -> None:
    hasher = PasswordHasher()
    first = hasher.hash("fixture")
    assert first.startswith("$argon2id$")
    assert first != hasher.hash("fixture")
    assert hasher.verify(first, "fixture")


def test_A1_bad_hashes() -> None:
    for encoded in ("broken", "$argon2id$bad", PasswordHasher(type=Type.I).hash("fixture")):
        auth = Authenticator([CustomerAccount(customer_id="Test", password_hash=encoded)])
        assert auth.verify(customer_id="Test", password="fixture") is None


def test_A1_confidentiality(accounts: list[CustomerAccount], caplog: pytest.LogCaptureFixture,
                            capsys: pytest.CaptureFixture[str]) -> None:
    auth = Authenticator(accounts)
    with patch.object(PasswordHasher, "verify", side_effect=VerificationError("private marker")):
        assert auth.verify(customer_id="Test-A", password=" synthetic A ") is None
    assert auth.verify(customer_id="Test-B", password="synthetic B") == "Test-B"
    assert auth.verify(customer_id="", password="private marker") is None
    output = caplog.text + str(capsys.readouterr()) + repr(accounts) + repr(auth)
    for secret in ("synthetic A", "synthetic B", "private marker", "$argon2"):
        assert secret not in output


def test_A1_isolation_and_duplicates(accounts: list[CustomerAccount]) -> None:
    with pytest.raises(ValueError):
        Authenticator(accounts * 2)
    first = Authenticator(accounts)
    accounts.clear()
    second = Authenticator(accounts)
    assert first.verify(customer_id="Test-B", password="synthetic B") == "Test-B"
    assert second.verify(customer_id="Test-B", password="synthetic B") is None

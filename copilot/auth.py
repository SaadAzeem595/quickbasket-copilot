"""Internal credential checks for injected accounts. No session or HTTP state."""

from collections.abc import Iterable
from secrets import token_urlsafe
from typing import Annotated

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError

CustomerId = Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")]


class CustomerAccount(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True, extra="forbid", hide_input_in_errors=True)

    customer_id: CustomerId
    password_hash: str = Field(repr=False, exclude=True)


class _Credentials(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    customer_id: CustomerId
    password: SecretStr = Field(min_length=1, max_length=256, exclude=True)


class Authenticator:
    def __init__(self, accounts: Iterable[CustomerAccount]) -> None:
        self._accounts: dict[str, CustomerAccount] = {}
        for account in accounts:
            if account.customer_id in self._accounts:
                raise ValueError("Duplicate customer ID")
            self._accounts[account.customer_id] = account
        self._hasher = PasswordHasher()
        self._dummy = self._hasher.hash(token_urlsafe(32))

    def verify(self, **fields: object) -> str | None:
        """Return only the stored ID, or None for any rejected credentials."""
        try:
            credentials = _Credentials.model_validate(fields)
        except ValidationError:
            return None

        account = self._accounts.get(credentials.customer_id)
        encoded = account.password_hash if account else self._dummy
        # Accept only this profile before allowing a stored hash to set resource costs.
        try:
            if not encoded.isascii() or self._hasher.check_needs_rehash(encoded):
                return None
            valid = self._hasher.verify(encoded, credentials.password.get_secret_value())
        except (InvalidHashError, VerificationError, ValueError, OverflowError):
            return None
        return account.customer_id if valid and account else None

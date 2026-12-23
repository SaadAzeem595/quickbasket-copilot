"""Process-local sessions and bounded login limits."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from hashlib import sha256
import re
import secrets
from threading import Lock

from copilot.auth import Authenticator, Credentials

Clock = Callable[[], datetime]


def utc_now() -> datetime:
    return datetime.now(UTC)


class Sessions:
    def __init__(self, lifetime: int, clock: Clock) -> None:
        if type(lifetime) is not int or lifetime <= 0:
            raise ValueError("Expected a positive lifetime in seconds")
        self._ttl = timedelta(seconds=lifetime)
        self._clock = clock
        self._lock = Lock()
        self._entries: dict[bytes, tuple[str, datetime]] = {}

    def _clean(self) -> datetime:
        now = self._clock()
        for digest, (_, expiry) in list(self._entries.items()):
            if expiry <= now:
                del self._entries[digest]
        return now

    def issue(self, customer_id: str) -> str:
        with self._lock:
            now = self._clean()
            token = secrets.token_urlsafe(32)
            self._entries[sha256(token.encode()).digest()] = (customer_id, now + self._ttl)
            return token

    def resolve(self, token: str, *, revoke: bool = False) -> str | None:
        if not isinstance(token, str) or not re.fullmatch(r"[A-Za-z0-9_-]{43}", token):
            return None
        digest = sha256(token.encode()).digest()
        with self._lock:
            self._clean()
            entry = self._entries.pop(digest, None) if revoke else self._entries.get(digest)
            return entry[0] if entry else None

    def revoke(self, token: str) -> bool:
        return self.resolve(token, revoke=True) is not None


@dataclass(frozen=True)
class Limits:
    failures: int = 5
    window: int = 900
    lockout: int = 600
    client: int = 30
    capacity: int = 4096

    def __post_init__(self) -> None:
        if any(type(n) is not int or n <= 0 for n in vars(self).values()):
            raise ValueError("Login limits must be positive integers")


class Limited(Exception):
    """The peer or account limit has been reached."""


def _prune(records: dict[str, list[datetime]], now: datetime, window: int) -> None:
    cutoff = now - timedelta(seconds=window)
    for key, times in list(records.items()):
        if times[0] <= cutoff:
            recent = [stamp for stamp in times if stamp > cutoff]
            if recent:
                records[key] = recent
            else:
                del records[key]


class RequestWindow:
    """Bounded sliding window per client or authenticated customer."""

    def __init__(self, requests: int, seconds: int, clock: Clock, capacity: int = 4096) -> None:
        if any(type(n) is not int or n <= 0 for n in (requests, seconds, capacity)):
            raise ValueError("Positive rate limits required")
        self._requests, self._seconds, self._capacity = requests, seconds, capacity
        self._clock = clock
        self._lock = Lock()
        self._records: dict[str, list[datetime]] = {}

    def check(self, key: str) -> None:
        with self._lock:
            now = self._clock()
            _prune(self._records, now, self._seconds)
            if key not in self._records and len(self._records) >= self._capacity:
                raise Limited
            times = self._records.setdefault(key, [])
            if len(times) >= self._requests:
                raise Limited
            times.append(now)


class LoginGuard:
    def __init__(self, auth: Authenticator, limits: Limits, clock: Clock) -> None:
        self._auth = auth
        self._limits = limits
        self._clock = clock
        self._lock = Lock()
        self._peers = RequestWindow(limits.client, limits.window, clock, limits.capacity)
        self._failed: dict[str, list[datetime]] = {}
        self._locked: dict[str, datetime] = {}

    def check_peer(self, peer: str) -> None:
        self._peers.check(peer)

    def authenticate(self, credentials: Credentials) -> str | None:
        # Serialize check, Argon2 and update so simultaneous requests cannot bypass a lock.
        key = credentials.customer_id
        with self._lock:
            now = self._clock()
            _prune(self._failed, now, self._limits.window)
            self._locked = {k: end for k, end in self._locked.items() if end > now}
            if key in self._locked:
                raise Limited
            if key not in self._failed and len(self._failed) + len(self._locked) >= self._limits.capacity:
                raise Limited
            verified = self._auth.verify(customer_id=key, password=credentials.password.get_secret_value())
            if verified is not None:
                self._failed.pop(key, None)
                return verified
            now = self._clock()
            times = self._failed.setdefault(key, [])
            times.append(now)
            if len(times) >= self._limits.failures:
                del self._failed[key]
                self._locked[key] = now + timedelta(seconds=self._limits.lockout)
            return None

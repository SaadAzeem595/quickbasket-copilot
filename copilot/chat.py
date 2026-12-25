"""Process-local chat admission and worker deadlines."""

import asyncio
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from threading import Lock

from pydantic import BaseModel, ConfigDict, PositiveFloat, PositiveInt

from copilot.customer_agent import CustomerReply
from copilot.sessions import Clock, Limited, RequestWindow, Sessions

ChatAgent = Callable[[Sessions, str, str], CustomerReply]


class ChatLimits(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True, allow_inf_nan=False)

    message_length: PositiveInt = 4000
    requests: PositiveInt = 10
    window: PositiveInt = 60
    concurrent: PositiveInt = 1
    timeout: PositiveFloat = 30
    capacity: PositiveInt = 4096
    workers: PositiveInt = 16


class ChatGuard:
    """Keep admission atomic across sessions, including after HTTP cancellation."""

    def __init__(self, limits: ChatLimits, clock: Clock) -> None:
        self.limits = limits
        self.clock = clock
        self._lock = Lock()
        self._ten_minutes = RequestWindow(20, 600, clock)
        self._starts: dict[str, list[datetime]] = {}
        self._active: dict[str, int] = {}
        self._pool = ThreadPoolExecutor(max_workers=limits.workers, thread_name_prefix="chat")

    def close(self) -> None:
        self._pool.shutdown(wait=False, cancel_futures=True)

    def _reserve(self, customer: str) -> None:
        with self._lock:
            now = self.clock()
            cutoff = now - timedelta(seconds=self.limits.window)
            for key, times in list(self._starts.items()):
                if times[0] <= cutoff:
                    recent = [t for t in times if t > cutoff]
                    if recent:
                        self._starts[key] = recent
                    else:
                        del self._starts[key]
            if customer not in self._starts and len(self._starts) >= self.limits.capacity:
                raise Limited
            if (len(self._starts.get(customer, ())) >= self.limits.requests
                    or self._active.get(customer, 0) >= self.limits.concurrent
                    or sum(self._active.values()) >= self.limits.workers):
                raise Limited
            self._ten_minutes.check(customer)
            self._starts.setdefault(customer, []).append(now)
            self._active[customer] = self._active.get(customer, 0) + 1

    def _release(self, customer: str) -> None:
        with self._lock:
            self._active[customer] -= 1
            if not self._active[customer]:
                del self._active[customer]

    async def run(self, customer: str, work: Callable[[], CustomerReply]) -> CustomerReply:
        self._reserve(customer)
        try:
            future = self._pool.submit(work)
        except Exception:
            self._release(customer)
            raise
        # The underlying concurrent future stays running after an HTTP timeout.
        future.add_done_callback(lambda _: self._release(customer))
        return await asyncio.wait_for(asyncio.wrap_future(future), self.limits.timeout)

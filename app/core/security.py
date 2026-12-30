import asyncio
import hashlib
import hmac
import secrets
import time

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotAuthenticated
from app.models import Setting

SESSION_SECONDS = 24 * 3600

_admin_password = ""
_signing_key = b""


async def init_auth(session: AsyncSession, password: str) -> None:
    if len(password) < 8:
        raise ValueError("ADMIN_PASSWORD must be set to at least 8 characters")
    row = await session.get(Setting, "session_secret")
    if row is None:
        row = Setting(key="session_secret", value=secrets.token_hex(32))
        session.add(row)
        await session.commit()
    global _admin_password, _signing_key
    _admin_password = password
    _signing_key = hashlib.sha256(f"{row.value}|{password}".encode()).digest()


def _sign(payload: str) -> str:
    return hmac.new(_signing_key, payload.encode(), hashlib.sha256).hexdigest()


def login(password: str) -> str | None:
    given = hashlib.sha256(password.encode()).digest()
    want = hashlib.sha256(_admin_password.encode()).digest()
    if not hmac.compare_digest(given, want):
        return None
    expiry = str(int(time.time()) + SESSION_SECONDS)
    return f"{expiry}.{_sign(expiry)}"


def valid_token(token: str) -> bool:
    expiry, sep, signature = token.partition(".")
    if not sep or not hmac.compare_digest(signature, _sign(expiry)):
        return False
    try:
        return time.time() < int(expiry)
    except ValueError:
        return False


def is_admin(request: Request) -> bool:
    header = request.headers.get("authorization", "")
    if not header.startswith("Bearer "):
        return False
    return valid_token(header[len("Bearer "):])


async def require_admin(request: Request) -> None:
    if not is_admin(request):
        raise NotAuthenticated()


class RateLimiter:
    def __init__(self, rate: float, burst: int):
        self.rate = rate
        self.burst = burst
        self.tokens = float(burst)
        self.updated = time.monotonic()
        self.lock = asyncio.Lock()

    async def allow(self) -> bool:
        async with self.lock:
            now = time.monotonic()
            self.tokens = min(self.burst, self.tokens + (now - self.updated) * self.rate)
            self.updated = now
            if self.tokens >= 1:
                self.tokens -= 1
                return True
            return False


login_limiter = RateLimiter(rate=2.0, burst=20)

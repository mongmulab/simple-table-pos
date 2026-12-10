"""관리자 인증 (PRD 13장).

로컬 단일 매장용이라 계정은 관리자 하나뿐이다.

- 비밀번호는 PBKDF2-SHA256 해시로만 저장한다. 평문은 어디에도 남기지 않는다.
- 초기 비밀번호가 없다. 처음 실행하면 프로그램이 돌아가는 PC 에서 직접 정해야 한다.
- 로그인에 성공하면 토큰을 발급해 메모리에 두고 X-Admin-Token 헤더로 확인한다.
  프로그램을 다시 시작하면 토큰은 모두 무효가 된다.
- 비밀번호를 연달아 틀리면 잠시 로그인을 막는다.
"""
from __future__ import annotations

import hashlib
import hmac
import logging
import secrets
import time

from fastapi import Header, HTTPException, Request, status

from .config import load_settings, save_settings

logger = logging.getLogger("pos")

PBKDF2_ITERATIONS = 240_000
MIN_PASSWORD_LENGTH = 6
# 누구나 먼저 눌러 보는 값은 받지 않는다.
WEAK_PASSWORDS = {"1234", "0000", "1111", "12345", "123456", "password"}

TOKEN_TTL_SEC = 12 * 60 * 60
MAX_FAILURES = 5
LOCK_SEC = 60

_active_tokens: dict[str, float] = {}
# 접속 기기(IP)별로 센다. 한 기기가 일부러 틀려서 다른 기기의 로그인을 막지 못하게 한다.
_failures: dict[str, int] = {}
_locked_until: dict[str, float] = {}


# ---------- 비밀번호 ----------
def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def _check_hash(password: str, stored: str) -> bool:
    try:
        algo, iterations, salt_hex, digest_hex = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            int(iterations),
        )
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False


def validate_new_password(password: str) -> None:
    if len(password) < MIN_PASSWORD_LENGTH:
        raise HTTPException(
            400, f"비밀번호는 {MIN_PASSWORD_LENGTH}자 이상으로 정해 주세요."
        )
    if password in WEAK_PASSWORDS:
        raise HTTPException(400, "너무 쉬운 비밀번호입니다. 다른 값으로 정해 주세요.")


def is_password_set() -> bool:
    return bool(load_settings().get("admin_password_hash"))


def set_password(password: str) -> None:
    validate_new_password(password)
    settings = load_settings()
    settings["admin_password_hash"] = hash_password(password)
    settings.pop("admin_password", None)
    save_settings(settings)
    # 비밀번호가 바뀌면 이전에 발급한 토큰은 모두 버린다.
    _active_tokens.clear()


def verify_password(password: str) -> bool:
    stored = load_settings().get("admin_password_hash")
    if not stored:
        return False
    return _check_hash(password, stored)


# ---------- 로그인 시도 제한 ----------
def client_key(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def check_not_locked(key: str) -> None:
    remain = _locked_until.get(key, 0.0) - time.monotonic()
    if remain > 0:
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            f"비밀번호를 여러 번 틀렸습니다. {int(remain) + 1}초 뒤에 다시 시도해 주세요.",
        )


def record_failure(key: str) -> None:
    if len(_failures) > 1000:  # 주소를 바꿔 가며 표를 불리는 일을 막는다.
        _failures.clear()
    _failures[key] = _failures.get(key, 0) + 1
    if _failures[key] >= MAX_FAILURES:
        _failures.pop(key, None)
        _locked_until[key] = time.monotonic() + LOCK_SEC
        logger.warning("관리자 로그인 연속 실패로 잠금: %s", key)


def record_success(key: str) -> None:
    _failures.pop(key, None)
    _locked_until.pop(key, None)


# ---------- 토큰 ----------
def issue_token() -> str:
    token = secrets.token_urlsafe(24)
    _active_tokens[token] = time.monotonic() + TOKEN_TTL_SEC
    return token


def revoke_token(token: str) -> None:
    _active_tokens.pop(token, None)


def require_admin(x_admin_token: str = Header(default="")) -> str:
    expires = _active_tokens.get(x_admin_token)
    if expires is None or expires < time.monotonic():
        _active_tokens.pop(x_admin_token, None)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="관리자 인증이 필요합니다.",
        )
    return x_admin_token


# ---------- 최초 설정은 이 PC 에서만 ----------
def is_local_request(request: Request) -> bool:
    """프로그램을 띄운 PC 의 브라우저가 localhost 주소로 연 요청인지.

    접속 주소뿐 아니라 Host 헤더도 본다. 다른 사이트가 이름만 바꿔 이 PC 의
    브라우저로 요청을 흘려보내는 수법(DNS 리바인딩)을 막는다.
    """
    client = request.client.host if request.client else ""
    if client not in ("127.0.0.1", "::1"):
        return False
    host = (request.headers.get("host") or "").rsplit(":", 1)[0].strip("[]").lower()
    return host in ("localhost", "127.0.0.1", "::1", "testserver")


def reset_state_for_tests() -> None:
    _active_tokens.clear()
    _failures.clear()
    _locked_until.clear()

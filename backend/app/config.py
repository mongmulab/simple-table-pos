"""애플리케이션 설정 및 경로 관리.

PyInstaller 로 패키징되어도 EXE 옆의 data/backup/logs/config 폴더를 사용하도록
실행 파일 기준 경로를 계산한다.
"""
from __future__ import annotations

import json
import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path


def _base_dir() -> Path:
    """실행 기준 디렉토리.

    - 환경변수 POS_BASE_DIR 이 있으면 그 폴더 (시험·별도 데이터 폴더용)
    - PyInstaller 패키징(frozen): 실행 EXE 가 위치한 폴더
    - 개발 환경: backend/ 의 상위(프로젝트 루트)
    """
    override = os.environ.get("POS_BASE_DIR")
    if override:
        return Path(override).resolve()
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    # backend/app/config.py -> backend -> project root
    return Path(__file__).resolve().parent.parent.parent


BASE_DIR = _base_dir()
DATA_DIR = BASE_DIR / "data"
BACKUP_DIR = BASE_DIR / "backup"
LOGS_DIR = BASE_DIR / "logs"
CONFIG_DIR = BASE_DIR / "config"

for _d in (DATA_DIR, BACKUP_DIR, LOGS_DIR, CONFIG_DIR):
    _d.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "pos.db"
DB_URL = f"sqlite:///{DB_PATH.as_posix()}"

SETTINGS_FILE = CONFIG_DIR / "settings.json"

DEFAULT_SETTINGS = {
    "store_name": "우리가게",
    # 관리자 비밀번호는 기본값이 없다. 처음 실행할 때 정하며 해시로만 저장한다.
    "admin_password_hash": "",
    "refresh_interval_sec": 10,
    "high_amount_threshold": 50000,
    "server_port": 8000,
    # 꺼 두면 이 PC 에서만 접속된다(태블릿 접속 불가).
    "lan_access": True,
    # 꺼 두면 로그인하지 않은 화면에 오늘 매출을 보여 주지 않는다.
    "show_today_sales": True,
    # 마감·수동 백업을 한 벌 더 복사할 폴더(USB, 클라우드 동기화 폴더). 비우면 쓰지 않는다.
    "extra_backup_dir": "",
}


def load_settings() -> dict:
    """config/settings.json 을 읽고, 없으면 기본값으로 생성한다."""
    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            merged = {**DEFAULT_SETTINGS, **data}
            if "admin_password" in merged:
                # 예전 판은 비밀번호를 평문으로 저장했다. 읽는 즉시 해시로 바꾼다.
                merged = _migrate_plain_password(merged)
            return merged
        except (json.JSONDecodeError, OSError):
            logging.getLogger("pos").warning("settings.json 파싱 실패, 기본값 사용")
    save_settings(DEFAULT_SETTINGS)
    return dict(DEFAULT_SETTINGS)


def _migrate_plain_password(settings: dict) -> dict:
    """평문 admin_password 를 해시로 옮기고 평문을 지운다.

    예전 초기값(1234)처럼 쉬운 값은 옮기지 않고 버린다. 그러면 다음 실행 때
    비밀번호를 새로 정하게 된다.
    """
    from . import auth  # 순환 참조를 피하려고 여기서 불러온다.

    plain = str(settings.pop("admin_password") or "")
    if (
        not settings.get("admin_password_hash")
        and len(plain) >= auth.MIN_PASSWORD_LENGTH
        and plain not in auth.WEAK_PASSWORDS
    ):
        settings["admin_password_hash"] = auth.hash_password(plain)
    save_settings(settings)
    return settings


def save_settings(settings: dict) -> None:
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)


def setup_logging() -> logging.Logger:
    logger = logging.getLogger("pos")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)

    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = RotatingFileHandler(
        LOGS_DIR / "app.log", maxBytes=5 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    file_handler.setFormatter(fmt)
    logger.addHandler(file_handler)

    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(fmt)
    logger.addHandler(console)

    return logger

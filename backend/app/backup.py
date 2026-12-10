"""SQLite DB 백업 / 복원 유틸리티 (PRD 20장)."""
from __future__ import annotations

import logging
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List

from .config import BACKUP_DIR, DB_PATH, load_settings

logger = logging.getLogger("pos")


def create_backup(prefix: str = "pos") -> Path:
    """현재 DB 를 backup/ 폴더로 복사한다. 파일명: pos_YYYYMMDD_HHMMSS.db"""
    if not DB_PATH.exists():
        raise FileNotFoundError("DB 파일이 존재하지 않습니다.")
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = BACKUP_DIR / f"{prefix}_{ts}.db"
    # WAL 모드 데이터까지 반영되도록 sqlite backup API 사용
    src_conn = sqlite3.connect(str(DB_PATH))
    dst_conn = sqlite3.connect(str(dest))
    with dst_conn:
        src_conn.backup(dst_conn)
    src_conn.close()
    dst_conn.close()
    logger.info("백업 생성: %s", dest.name)
    _prune_auto_backups()
    return dest


# 자동 백업(시작·마감·복원 직전)은 최근 것만 남긴다. 직접 만든 백업(pos_manual)은 지우지 않는다.
MAX_AUTO_BACKUPS = 60


def copy_to_extra_folder(backup_file: Path) -> dict | None:
    """설정한 추가 백업 폴더(USB, 클라우드 동기화 폴더 등)에도 백업을 복사한다.

    매장 PC 디스크가 고장 나면 원본과 백업이 함께 사라지므로, 다른 곳에 한 벌 더 둔다.
    폴더를 정하지 않았으면 None, 정했으면 {"ok": bool, "message": str} 을 돌려준다.
    복사에 실패해도 백업 자체는 실패로 보지 않는다. 화면에 경고로 알린다.
    """
    folder = str(load_settings().get("extra_backup_dir") or "").strip()
    if not folder:
        return None
    target = Path(folder)
    try:
        if not target.is_dir():
            raise OSError("폴더를 찾을 수 없습니다")
        shutil.copyfile(backup_file, target / backup_file.name)
        _prune_auto_backups(target)
    except OSError as e:
        logger.warning("추가 백업 폴더 복사 실패: %s (%s)", folder, e)
        return {
            "ok": False,
            "message": f"추가 백업 폴더({folder})에 복사하지 못했습니다. USB 가 꽂혀 있는지, 폴더가 있는지 확인해 주세요.",
        }
    logger.info("추가 백업 폴더 복사: %s", target / backup_file.name)
    return {"ok": True, "message": f"추가 백업 폴더({folder})에도 복사했습니다."}


def _prune_auto_backups(folder: Path = BACKUP_DIR) -> None:
    autos = sorted(
        (
            p for p in folder.glob("pos*.db")
            if not p.name.startswith("pos_manual")
        ),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    for old in autos[MAX_AUTO_BACKUPS:]:
        try:
            old.unlink()
        except OSError as e:
            logger.warning("오래된 백업 삭제 실패: %s (%s)", old.name, e)


def list_backups() -> List[dict]:
    files = sorted(
        BACKUP_DIR.glob("*.db"), key=lambda p: p.stat().st_mtime, reverse=True
    )
    result = []
    for f in files:
        stat = f.stat()
        result.append(
            {
                "filename": f.name,
                "size": stat.st_size,
                "created_at": datetime.fromtimestamp(stat.st_mtime).strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
            }
        )
    return result


class RestoreError(Exception):
    """복원을 끝내지 못했을 때. 화면에 그대로 보여 줄 수 있는 문장을 담는다."""


def restore_backup(filename: str) -> None:
    """복원 전 현재 DB 를 자동 백업한 후, 선택한 백업 파일로 교체한다."""
    # 목록에 나온 이름과 정확히 같을 때만 받는다. 경로가 섞인 이름은 여기서 걸린다.
    if filename not in {b["filename"] for b in list_backups()}:
        raise FileNotFoundError("백업 파일을 찾을 수 없습니다.")
    src = BACKUP_DIR / filename
    with open(src, "rb") as f:
        if f.read(16) != b"SQLite format 3\x00":
            raise ValueError("백업 파일이 아니거나 손상된 파일입니다.")

    # 복원 직전 현재 DB 보호 백업
    if DB_PATH.exists():
        create_backup(prefix="pos_before_restore")

    # 파일을 지우고 덮어쓰지 않는다. 영업 중에는 다른 화면이 DB 를 열고 있어서
    # 파일 교체가 실패하거나(Windows) 열린 연결이 옛 내용을 들고 있다가 DB 를 깰 수 있다.
    # SQLite 의 backup API 로 백업 파일 내용을 지금 DB 에 써 넣으면 열린 연결과 함께 써도 안전하다.
    from .database import engine

    engine.dispose()
    src_conn = sqlite3.connect(str(src))
    dst_conn = sqlite3.connect(str(DB_PATH), timeout=15)
    try:
        with dst_conn:
            src_conn.backup(dst_conn)
        row = dst_conn.execute("PRAGMA integrity_check").fetchone()
        if not row or row[0] != "ok":
            raise RestoreError("복원한 DB 가 온전하지 않습니다. 복원 직전 백업(pos_before_restore)으로 되돌려 주세요.")
    except sqlite3.Error as e:
        logger.error("DB 복원 실패: %s (%s)", filename, e)
        raise RestoreError("복원하지 못했습니다. 다른 화면의 작업이 끝난 뒤 다시 시도해 주세요.") from e
    finally:
        src_conn.close()
        dst_conn.close()
    engine.dispose()
    logger.info("DB 복원 완료: %s", filename)

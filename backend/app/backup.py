"""SQLite DB 백업 / 복원 유틸리티 (PRD 20장)."""
from __future__ import annotations

import logging
import shutil
from datetime import datetime
from pathlib import Path
from typing import List

from .config import BACKUP_DIR, DB_PATH

logger = logging.getLogger("pos")


def create_backup(prefix: str = "pos") -> Path:
    """현재 DB 를 backup/ 폴더로 복사한다. 파일명: pos_YYYYMMDD_HHMMSS.db"""
    if not DB_PATH.exists():
        raise FileNotFoundError("DB 파일이 존재하지 않습니다.")
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = BACKUP_DIR / f"{prefix}_{ts}.db"
    # WAL 모드 데이터까지 반영되도록 sqlite backup API 사용
    import sqlite3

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


def _prune_auto_backups() -> None:
    autos = sorted(
        (p for p in BACKUP_DIR.glob("*.db") if not p.name.startswith("pos_manual")),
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

    # WAL/SHM 잔여 파일 정리
    for suffix in ("-wal", "-shm"):
        p = Path(str(DB_PATH) + suffix)
        if p.exists():
            p.unlink()

    shutil.copyfile(src, DB_PATH)
    logger.info("DB 복원 완료: %s", filename)

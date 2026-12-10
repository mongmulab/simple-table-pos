"""FastAPI 앱 진입점 — API + React 정적 파일 서빙."""
from __future__ import annotations

import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse

from . import backup as backup_mod
from . import models  # noqa: F401  (ensure models are registered)
from .config import BASE_DIR, DB_PATH, setup_logging
from .database import Base, SessionLocal, engine
from .routers import (
    admin,
    categories,
    layout,
    menus,
    orders,
    sales,
    settings,
    tables,
)
from .seed import seed_if_empty

logger = setup_logging()


def _frontend_dir() -> Path | None:
    """React 빌드 결과(dist) 경로 탐색.

    - frozen(PyInstaller): _MEIPASS/frontend_dist
    - 개발: project_root/frontend/dist
    """
    if getattr(sys, "frozen", False):
        cand = Path(getattr(sys, "_MEIPASS", BASE_DIR)) / "frontend_dist"
        if cand.exists():
            return cand
    # 데이터 폴더(POS_BASE_DIR)를 따로 지정해도 화면 파일은 소스 위치에서 찾는다.
    for root in (Path(__file__).resolve().parents[2], BASE_DIR):
        cand = root / "frontend" / "dist"
        if cand.exists():
            return cand
    return None


def resolve_static(root: Path, full_path: str) -> Path | None:
    """요청 경로가 화면 파일 폴더 안의 실제 파일일 때만 그 경로를 돌려준다.

    "../" 나 "C:/..." 같은 경로로 폴더 밖의 파일(DB, 설정 등)을 읽지 못하게 한다.
    """
    if not full_path:
        return None
    # 경로를 실제로 열어 보기 전에 글자만 보고 거른다. 역슬래시·콜론·맨 앞 슬래시가
    # 있으면 윈도우에서 드라이브(C:/)나 네트워크 경로(\\\\서버\\공유)로 읽히고, 그런 경로는
    # 확인하는 것만으로 이 PC 가 다른 서버에 접속을 시도하게 된다.
    if (
        "\\" in full_path
        or ":" in full_path
        or "\x00" in full_path
        or full_path.startswith("/")
        or ".." in full_path.split("/")
    ):
        return None
    try:
        root_resolved = root.resolve()
        target = (root_resolved / full_path).resolve()
    except (OSError, ValueError):
        return None
    if target == root_resolved or root_resolved not in target.parents:
        return None
    return target if target.is_file() else None


@asynccontextmanager
async def lifespan(_: FastAPI):
    # 프로그램 시작 시 백업. 표를 만들기 전에 확인해야 처음 실행할 때 빈 백업이 생기지 않는다.
    try:
        if DB_PATH.exists():
            backup_mod.create_backup(prefix="pos_startup")
    except Exception as e:  # noqa: BLE001
        logger.warning("시작 시 백업 실패: %s", e)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        seed_if_empty(db)
    finally:
        db.close()
    logger.info("Simple Table POS 서버 시작 완료")
    yield


app = FastAPI(title="Simple Table POS", version="1.1.0", lifespan=lifespan)

MAX_BODY_BYTES = 1024 * 1024  # 주문 한 건은 몇 KB 면 충분하다.


@app.middleware("http")
async def limit_body_size(request: Request, call_next):
    """지나치게 큰 요청은 읽기 전에 돌려보낸다."""
    if request.method in ("POST", "PUT", "PATCH", "DELETE"):
        length = request.headers.get("content-length")
        if length is None:
            if request.headers.get("transfer-encoding"):
                return JSONResponse({"detail": "요청 형식이 올바르지 않습니다."}, status_code=411)
        elif not length.isdigit() or int(length) > MAX_BODY_BYTES:
            return JSONResponse({"detail": "요청이 너무 큽니다."}, status_code=413)
    return await call_next(request)


# CORS 는 열지 않는다. 화면과 API 가 같은 주소에서 나가고(배포), 개발 중에는
# Vite 프록시를 거치므로 다른 출처의 요청을 받을 일이 없다.

# API 라우터 등록
for r in (
    tables.router,
    layout.router,
    categories.router,
    menus.router,
    orders.router,
    sales.router,
    admin.router,
    settings.router,
):
    app.include_router(r)


@app.get("/api/health")
def health():
    return {"status": "ok"}


# ---- React 정적 파일 서빙 (API 경로 이후에 마운트) ----
_FRONT = _frontend_dir()
if _FRONT:
    # /assets 도 아래 라우트 하나로 내준다. 경로 검사를 한 곳(resolve_static)에만 둔다.
    @app.get("/{full_path:path}")
    def spa(full_path: str):
        # API 가 아닌 모든 경로는 index.html 로 (SPA 라우팅)
        if full_path.startswith("api/"):
            raise HTTPException(404, "없는 주소입니다.")
        target = resolve_static(_FRONT, full_path)
        if target is not None:
            return FileResponse(str(target))
        return FileResponse(str(_FRONT / "index.html"))
else:
    @app.get("/")
    def no_frontend():
        return {
            "message": "프론트엔드 빌드가 없습니다. frontend 에서 'npm run build' 를 실행하세요.",
            "api_docs": "/docs",
        }

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request

from .. import auth, schemas
from ..auth import require_admin
from ..config import load_settings, save_settings

router = APIRouter(prefix="/api", tags=["settings"])

# 일반 화면에서도 필요한 공개 설정 키
PUBLIC_KEYS = (
    "store_name",
    "refresh_interval_sec",
    "high_amount_threshold",
    "show_today_sales",
)

# 화면으로 내보내지 않는 키
SECRET_KEYS = ("admin_password_hash", "admin_password")


def _safe(settings: dict) -> dict:
    return {k: v for k, v in settings.items() if k not in SECRET_KEYS}


@router.get("/settings/public")
def public_settings():
    s = load_settings()
    return {k: s.get(k) for k in PUBLIC_KEYS}


@router.get("/admin/settings")
def get_settings(_: str = Depends(require_admin)):
    return _safe(load_settings())


@router.put("/admin/settings")
def update_settings(
    payload: schemas.SettingsUpdate,
    request: Request,
    _: str = Depends(require_admin),
):
    data = payload.model_dump(exclude_unset=True)
    new_password = data.pop("admin_password", None)

    s = load_settings()
    if "extra_backup_dir" in data and data["extra_backup_dir"] is not None:
        folder = data["extra_backup_dir"].strip()
        data["extra_backup_dir"] = folder
        if folder != str(s.get("extra_backup_dir") or ""):
            # 백업에는 매출 전체가 들어 있다. 어디로 복사할지는 매장 PC 에서만 정한다.
            if not auth.is_local_request(request):
                raise HTTPException(403, "추가 백업 폴더는 프로그램을 실행한 PC 에서만 바꿀 수 있습니다.")
            if folder and not (Path(folder).is_absolute() and Path(folder).is_dir()):
                raise HTTPException(400, "추가 백업 폴더를 찾을 수 없습니다. 이미 있는 폴더의 전체 경로를 적어 주세요. (예: E:\\pos_backup)")
    s.update({k: v for k, v in data.items() if v is not None})
    save_settings(s)

    # 비밀번호는 입력했을 때만 바꾼다. 바꾸면 기존 로그인은 모두 풀린다.
    password_changed = False
    if new_password:
        auth.set_password(new_password)
        password_changed = True

    result = _safe(load_settings())
    result["password_changed"] = password_changed
    return result

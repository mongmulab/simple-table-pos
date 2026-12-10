"""시험 공통 준비.

앱은 불러올 때 데이터 폴더 위치를 정하므로, 앱을 불러오기 전에 POS_BASE_DIR 을
임시 폴더로 돌려 둔다. 시험은 실제 data/ 폴더를 건드리지 않는다.
"""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

_TMP = tempfile.mkdtemp(prefix="pos_test_")
os.environ["POS_BASE_DIR"] = _TMP

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import auth, config  # noqa: E402
from app.database import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.seed import seed_if_empty  # noqa: E402

ADMIN_PW = "open-sesame-77"


@pytest.fixture(autouse=True)
def clean_state():
    """시험마다 DB·설정·백업·로그인 상태를 처음으로 되돌린다."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_if_empty(db)
    finally:
        db.close()
    if config.SETTINGS_FILE.exists():
        config.SETTINGS_FILE.unlink()
    for f in config.BACKUP_DIR.glob("*.db"):
        f.unlink()
    auth.reset_state_for_tests()
    yield


@pytest.fixture
def client():
    """프로그램을 띄운 PC 에서 접속한 화면."""
    return TestClient(app, client=("127.0.0.1", 50000))


@pytest.fixture
def tablet():
    """같은 와이파이의 다른 기기."""
    return TestClient(app, client=("192.168.0.55", 50001))


@pytest.fixture
def admin(client):
    """관리자 비밀번호를 정하고 로그인 헤더를 돌려준다."""
    res = client.post("/api/admin/setup", json={"password": ADMIN_PW})
    assert res.status_code == 200, res.text
    return {"X-Admin-Token": res.json()["token"]}


@pytest.fixture
def base_dir() -> Path:
    return Path(_TMP)


def first_menus(client, n=2):
    menus = client.get("/api/menus").json()
    return menus[:n]


def open_order(client, table_id, lines):
    """lines: [(menu dict, 수량), ...]"""
    items = [
        {
            "menu_id": m["id"],
            "menu_name": m["name"],
            "unit_price": m["price"],
            "quantity": q,
        }
        for m, q in lines
    ]
    res = client.post("/api/orders", json={"table_id": table_id, "items": items})
    assert res.status_code == 200, res.text
    return res.json()

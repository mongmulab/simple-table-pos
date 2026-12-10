"""영업 마감·백업 복원·화면 파일 경로."""
from datetime import date
from pathlib import Path

from app import config
from app.main import resolve_static

from .conftest import first_menus, open_order

TODAY = date.today().strftime("%Y-%m-%d")


def test_closing_totals_and_backup(client, admin):
    a, b = first_menus(client)
    o1 = open_order(client, 1, [(a, 1)])
    o2 = open_order(client, 2, [(b, 2)])
    open_order(client, 3, [(a, 1)])  # 미결제로 남김
    client.post(f"/api/orders/{o1['id']}/pay", json={"payment_method": "CASH"})
    client.post(f"/api/orders/{o2['id']}/pay", json={"payment_method": "CARD"})

    preview = client.get("/api/admin/closing/preview", headers=admin).json()
    assert preview["has_unpaid"] is True and len(preview["unpaid_tables"]) == 1
    assert preview["total_sales"] == a["price"] + b["price"] * 2

    done = client.post("/api/admin/closing", headers=admin, json={"memo": "시험"}).json()
    assert done["total_sales"] == a["price"] + b["price"] * 2 and done["order_count"] == 2
    assert (config.BACKUP_DIR / done["backup_file"]).is_file()

    # 같은 날 다시 마감해도 줄이 늘지 않는다.
    client.post("/api/admin/closing", headers=admin, json={"memo": "다시"})
    from app import models
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        assert db.query(models.DailyClosing).filter_by(closing_date=TODAY).count() == 1
    finally:
        db.close()


def test_backup_and_restore_roundtrip(client, admin):
    (a,) = first_menus(client, 1)
    backup = client.post("/api/admin/backups", headers=admin).json()["filename"]

    order = open_order(client, 1, [(a, 1)])
    client.post(f"/api/orders/{order['id']}/pay", json={"payment_method": "CASH"})
    assert client.get("/api/today-sales").json()["total_sales"] == a["price"]

    from app.database import engine
    engine.dispose()
    res = client.post("/api/admin/backups/restore", headers=admin, json={"filename": backup})
    assert res.status_code == 200
    engine.dispose()

    # 백업 뒤에 한 결제는 사라지고, 복원 직전 상태가 따로 남는다.
    assert client.get("/api/today-sales").json()["total_sales"] == 0
    names = [b["filename"] for b in client.get("/api/admin/backups", headers=admin).json()]
    assert any(n.startswith("pos_before_restore") for n in names)


def test_restore_rejects_paths_outside_backup_folder(client, admin):
    for name in ("../data/pos.db", "..\\data\\pos.db", str(config.DB_PATH), "nope.db"):
        res = client.post("/api/admin/backups/restore", headers=admin, json={"filename": name})
        assert res.status_code == 404, name


def test_restore_rejects_non_sqlite_file(client, admin):
    fake = config.BACKUP_DIR / "pos_manual_20260101_000000.db"
    fake.write_text("이것은 DB 가 아니다", encoding="utf-8")
    res = client.post("/api/admin/backups/restore", headers=admin, json={"filename": fake.name})
    assert res.status_code == 400
    assert config.DB_PATH.read_bytes()[:15] == b"SQLite format 3"


def test_old_auto_backups_are_pruned_but_manual_kept(client, admin, monkeypatch):
    from app import backup
    monkeypatch.setattr(backup, "MAX_AUTO_BACKUPS", 3)
    manual = client.post("/api/admin/backups", headers=admin).json()["filename"]
    import os, time
    for i in range(6):
        f = config.BACKUP_DIR / f"pos_startup_2026010{i}_000000.db"
        f.write_bytes(b"SQLite format 3\x00")
        os.utime(f, (time.time() - 1000 + i, time.time() - 1000 + i))
    backup.create_backup(prefix="pos_closing")
    names = [p.name for p in config.BACKUP_DIR.glob("*.db")]
    assert manual in names
    assert len([n for n in names if not n.startswith("pos_manual")]) == 3


def test_static_files_stay_inside_frontend_folder(tmp_path: Path):
    root = tmp_path / "frontend_dist"
    (root / "assets").mkdir(parents=True)
    (root / "index.html").write_text("<html></html>", encoding="utf-8")
    (root / "assets" / "app.js").write_text("1", encoding="utf-8")
    secret = tmp_path / "pos.db"
    secret.write_text("secret", encoding="utf-8")

    assert resolve_static(root, "assets/app.js") == (root / "assets" / "app.js").resolve()
    assert resolve_static(root, "index.html") is not None

    assert resolve_static(root, "../pos.db") is None
    assert resolve_static(root, "assets/../../pos.db") is None
    assert resolve_static(root, str(secret)) is None            # C:\...\pos.db 같은 절대 경로
    assert resolve_static(root, secret.as_posix()) is None
    assert resolve_static(root, "") is None
    assert resolve_static(root, "assets") is None               # 폴더는 주지 않는다
    assert resolve_static(root, "admin/sales") is None          # 화면 주소는 index.html 로 넘긴다
    # 네트워크 경로·드라이브·역슬래시는 열어 보기 전에 거른다.
    for bad in ("\\\\attacker\\share\\x", "//attacker/share/x", "/etc/passwd", "C:/Windows/win.ini",
                "assets\\app.js", "index.html::$DATA", "assets/..", "a\x00b"):
        assert resolve_static(root, bad) is None, bad


def test_startup_creates_tables_and_backup(base_dir):
    """프로그램이 뜰 때 DB 가 이미 있으면 백업부터 만든다."""
    from fastapi.testclient import TestClient

    from app.main import app

    before = len(list(config.BACKUP_DIR.glob("pos_startup_*.db")))
    with TestClient(app) as c:
        assert c.get("/api/health").json() == {"status": "ok"}
        assert len(c.get("/api/menus").json()) > 0
    assert len(list(config.BACKUP_DIR.glob("pos_startup_*.db"))) == before + 1

"""관리자 비밀번호·로그인."""
import json

from app import auth, config

from .conftest import ADMIN_PW


def test_no_default_password(client):
    assert client.get("/api/admin/status").json()["password_set"] is False
    # 예전 초기 비밀번호로는 들어갈 수 없다.
    assert client.post("/api/admin/login", json={"password": "1234"}).status_code == 409


def test_setup_only_from_this_pc(client, tablet):
    res = tablet.post("/api/admin/setup", json={"password": ADMIN_PW})
    assert res.status_code == 403
    assert client.get("/api/admin/status").json()["password_set"] is False

    assert client.post("/api/admin/setup", json={"password": ADMIN_PW}).status_code == 200
    # 한 번 정한 뒤에는 다시 정할 수 없다.
    assert client.post("/api/admin/setup", json={"password": "another-pw"}).status_code == 400


def test_weak_password_rejected(client):
    for pw in ("1234", "0000", "abc", "12345", "123456"):
        assert client.post("/api/admin/setup", json={"password": pw}).status_code == 400
    assert client.get("/api/admin/status").json()["password_set"] is False


def test_password_is_not_stored_in_plain_text(client, admin):
    raw = config.SETTINGS_FILE.read_text(encoding="utf-8")
    assert ADMIN_PW not in raw
    saved = json.loads(raw)
    assert "admin_password" not in saved
    assert saved["admin_password_hash"].startswith("pbkdf2_sha256$")


def test_login_from_tablet_after_setup(client, tablet, admin):
    assert tablet.post("/api/admin/login", json={"password": "wrong-pw"}).status_code == 401
    res = tablet.post("/api/admin/login", json={"password": ADMIN_PW})
    assert res.status_code == 200
    headers = {"X-Admin-Token": res.json()["token"]}
    assert tablet.get("/api/admin/settings", headers=headers).status_code == 200


def test_lock_after_repeated_failures(client, tablet, admin):
    for _ in range(auth.MAX_FAILURES):
        assert tablet.post("/api/admin/login", json={"password": "wrong-pw"}).status_code == 401
    # 잠긴 기기는 맞는 비밀번호도 받지 않는다.
    assert tablet.post("/api/admin/login", json={"password": ADMIN_PW}).status_code == 429
    # 다른 기기(매장 PC)의 로그인은 막히지 않는다.
    assert client.post("/api/admin/login", json={"password": ADMIN_PW}).status_code == 200


def test_setup_rejects_foreign_host_header(client):
    """이 PC 의 브라우저를 거쳐 온 요청이라도 주소가 localhost 가 아니면 받지 않는다."""
    res = client.post("/api/admin/setup", json={"password": ADMIN_PW}, headers={"Host": "evil.example:8000"})
    assert res.status_code == 403


def test_settings_never_return_password(client, admin):
    body = client.get("/api/admin/settings", headers=admin).json()
    assert "admin_password" not in body
    assert "admin_password_hash" not in body


def test_change_password_logs_out_old_sessions(client, admin):
    res = client.put("/api/admin/settings", headers=admin, json={"admin_password": "new-pass-88"})
    assert res.status_code == 200 and res.json()["password_changed"] is True
    assert client.get("/api/admin/settings", headers=admin).status_code == 401
    assert client.post("/api/admin/login", json={"password": ADMIN_PW}).status_code == 401
    assert client.post("/api/admin/login", json={"password": "new-pass-88"}).status_code == 200


def test_legacy_plain_password_is_migrated(client):
    config.save_settings({"store_name": "옛 가게", "admin_password": "my-old-pass"})
    assert client.get("/api/admin/status").json()["password_set"] is True
    assert "my-old-pass" not in config.SETTINGS_FILE.read_text(encoding="utf-8")
    assert client.post("/api/admin/login", json={"password": "my-old-pass"}).status_code == 200


def test_legacy_default_password_is_dropped(client):
    config.save_settings({"store_name": "옛 가게", "admin_password": "1234"})
    assert client.get("/api/admin/status").json()["password_set"] is False
    assert client.post("/api/admin/login", json={"password": "1234"}).status_code == 409


def test_admin_api_needs_token(client):
    assert client.post("/api/admin/menus", json={"name": "새 메뉴", "price": 1000}).status_code == 401
    assert client.get("/api/admin/backups").status_code == 401
    assert client.put("/api/admin/settings", json={"store_name": "x"}).status_code == 401

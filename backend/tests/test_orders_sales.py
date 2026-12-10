"""주문 → 결제 → 매출 집계. 돈이 맞는지 본다."""
from datetime import date

from .conftest import first_menus, open_order

TODAY = date.today().strftime("%Y-%m-%d")
RANGE = f"start_date={TODAY}&end_date={TODAY}"


def test_order_total_and_payment(client, admin):
    a, b = first_menus(client)
    order = open_order(client, 1, [(a, 2), (b, 1)])
    expected = a["price"] * 2 + b["price"]
    assert order["total_amount"] == expected and order["status"] == "OPEN"

    paid = client.post(f"/api/orders/{order['id']}/pay", json={"payment_method": "CARD"}).json()
    assert paid["status"] == "PAID" and paid["final_amount"] == expected

    s = client.get(f"/api/sales/summary?{RANGE}", headers=admin).json()
    assert s["total_sales"] == expected
    assert s["card_sales"] == expected and s["cash_sales"] == 0
    assert s["order_count"] == 1


def test_discount_and_methods_add_up(client, admin):
    a, b = first_menus(client)
    o1 = open_order(client, 1, [(a, 1)])
    o2 = open_order(client, 2, [(b, 3)])
    client.post(f"/api/orders/{o1['id']}/pay", json={"payment_method": "CASH"})
    client.post(f"/api/orders/{o2['id']}/pay", json={"payment_method": "TRANSFER", "discount_amount": 1000})

    s = client.get(f"/api/sales/summary?{RANGE}", headers=admin).json()
    assert s["cash_sales"] == a["price"]
    assert s["transfer_sales"] == b["price"] * 3 - 1000
    assert s["total_sales"] == s["cash_sales"] + s["card_sales"] + s["transfer_sales"] + s["service_sales"]


def test_unpaid_and_canceled_are_not_sales(client, admin):
    a, b = first_menus(client)
    open_order(client, 1, [(a, 1)])                      # 미결제
    o2 = open_order(client, 2, [(b, 1)])
    client.post(f"/api/orders/{o2['id']}/cancel")        # 취소

    s = client.get(f"/api/sales/summary?{RANGE}", headers=admin).json()
    assert s["total_sales"] == 0 and s["order_count"] == 0
    assert s["cancel_count"] == 1


def test_table_is_free_after_payment(client):
    (a,) = first_menus(client, 1)
    order = open_order(client, 3, [(a, 1)])
    busy = {t["table_id"]: t for t in client.get("/api/tables/status").json()}
    assert busy[3]["status"] == "OPEN" and busy[3]["total_amount"] == a["price"]

    client.post(f"/api/orders/{order['id']}/pay", json={"payment_method": "CASH"})
    free = {t["table_id"]: t for t in client.get("/api/tables/status").json()}
    assert free[3]["status"] == "EMPTY"
    assert client.get("/api/tables/3/active-order").json() is None


def test_cannot_pay_twice_or_edit_paid_order(client):
    (a,) = first_menus(client, 1)
    order = open_order(client, 1, [(a, 1)])
    assert client.post(f"/api/orders/{order['id']}/pay", json={"payment_method": "CASH"}).status_code == 200
    assert client.post(f"/api/orders/{order['id']}/pay", json={"payment_method": "CASH"}).status_code == 400
    assert client.put(f"/api/orders/{order['id']}", json={"memo": "x"}).status_code == 400
    assert client.post(f"/api/orders/{order['id']}/cancel").status_code == 400


def test_one_open_order_per_table(client):
    (a,) = first_menus(client, 1)
    open_order(client, 1, [(a, 1)])
    res = client.post("/api/orders", json={"table_id": 1, "items": []})
    assert res.status_code == 400


def test_price_change_keeps_past_order_amount(client, admin):
    (a,) = first_menus(client, 1)
    order = open_order(client, 1, [(a, 2)])
    client.post(f"/api/orders/{order['id']}/pay", json={"payment_method": "CASH"})
    client.put(f"/api/admin/menus/{a['id']}", headers=admin, json={"price": a["price"] + 5000})

    s = client.get(f"/api/sales/summary?{RANGE}", headers=admin).json()
    assert s["total_sales"] == a["price"] * 2


def test_bad_amounts_are_rejected(client):
    (a,) = first_menus(client, 1)
    def item(**kw):
        base = {"menu_id": a["id"], "menu_name": a["name"], "unit_price": a["price"], "quantity": 1}
        return {**base, **kw}

    assert client.post("/api/orders", json={"table_id": 1, "items": [item(quantity=-3)]}).status_code == 422
    assert client.post("/api/orders", json={"table_id": 1, "items": [item(quantity=0)]}).status_code == 422
    assert client.post("/api/orders", json={"table_id": 1, "items": [item(unit_price=-1000)]}).status_code == 422

    order = open_order(client, 1, [(a, 1)])
    pay = f"/api/orders/{order['id']}/pay"
    assert client.post(pay, json={"payment_method": "CASH", "discount_amount": -500}).status_code == 422
    assert client.post(pay, json={"payment_method": "CASH", "discount_amount": a["price"] + 1}).status_code == 400
    assert client.post(pay, json={"payment_method": "CASH", "payment_amount": 1}).status_code == 400
    assert client.post(pay, json={"payment_method": "BITCOIN"}).status_code == 400
    # 거절된 뒤에도 주문은 그대로 열려 있고 할인도 남지 않는다.
    still = client.get(f"/api/orders/{order['id']}").json()
    assert still["status"] == "OPEN" and still["discount_amount"] == 0


def test_sales_need_admin(client, tablet):
    for c in (client, tablet):
        assert c.get(f"/api/sales/summary?{RANGE}").status_code == 401
        assert c.get(f"/api/sales/orders?{RANGE}").status_code == 401
        assert c.get(f"/api/sales/menu-summary?{RANGE}").status_code == 401
        assert c.get(f"/api/sales/export/excel?{RANGE}").status_code == 401


def test_today_sales_public_and_switch(client, tablet, admin):
    (a,) = first_menus(client, 1)
    order = open_order(client, 1, [(a, 1)])
    client.post(f"/api/orders/{order['id']}/pay", json={"payment_method": "CASH"})
    assert tablet.get("/api/today-sales").json() == {"visible": True, "total_sales": a["price"]}

    client.put("/api/admin/settings", headers=admin, json={"show_today_sales": False})
    assert tablet.get("/api/today-sales").json() == {"visible": False, "total_sales": None}


def test_excel_export_and_range_limit(client, admin):
    (a,) = first_menus(client, 1)
    order = open_order(client, 1, [(a, 1)])
    client.post(f"/api/orders/{order['id']}/pay", json={"payment_method": "CARD"})

    res = client.get(f"/api/sales/export/excel?{RANGE}", headers=admin)
    assert res.status_code == 200
    assert res.content[:2] == b"PK"  # xlsx 는 zip 이다

    import io
    from openpyxl import load_workbook
    wb = load_workbook(io.BytesIO(res.content))
    assert len(wb.sheetnames) == 3

    too_long = client.get("/api/sales/summary?start_date=2026-01-01&end_date=2026-06-30", headers=admin)
    assert too_long.status_code == 400


def test_past_orders_are_not_readable_without_admin(client, tablet):
    (a,) = first_menus(client, 1)
    order = open_order(client, 1, [(a, 1)])
    assert tablet.get(f"/api/orders/{order['id']}").status_code == 200  # 진행 중에는 보인다
    client.post(f"/api/orders/{order['id']}/pay", json={"payment_method": "CASH"})
    assert tablet.get(f"/api/orders/{order['id']}").status_code == 404  # 결제 뒤에는 매출 기록이다

    o2 = open_order(client, 1, [(a, 1)])
    client.post(f"/api/orders/{o2['id']}/cancel")
    assert tablet.get(f"/api/orders/{o2['id']}").status_code == 404


def test_excel_does_not_run_formulas(client, admin):
    """로그인 없이 넣은 메뉴명·메모가 엑셀에서 수식으로 실행되면 안 된다."""
    import io
    from openpyxl import load_workbook

    evil_name = "=HYPERLINK(\"http://evil.example\",\"click\")"
    res = client.post("/api/orders", json={
        "table_id": 1,
        "memo": "@SUM(1+1)",
        "items": [{"menu_name": evil_name, "unit_price": 1000, "quantity": 1}],
    })
    client.post(f"/api/orders/{res.json()['id']}/pay", json={"payment_method": "CASH"})

    xlsx = client.get(f"/api/sales/export/excel?{RANGE}", headers=admin).content
    wb = load_workbook(io.BytesIO(xlsx))
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                assert cell.data_type != "f", f"{ws.title}!{cell.coordinate} 가 수식이다: {cell.value}"
    detail = wb["매출 상세"]
    assert detail["D2"].value.startswith("'=HYPERLINK")
    assert detail["K2"].value == "'@SUM(1+1)"


def test_oversized_requests_are_rejected(client):
    (a,) = first_menus(client, 1)
    line = {"menu_id": a["id"], "menu_name": a["name"], "unit_price": a["price"], "quantity": 1}
    assert client.post("/api/orders", json={"table_id": 1, "items": [line] * 201}).status_code == 422
    assert client.post("/api/orders", json={"table_id": 1, "memo": "가" * 201, "items": []}).status_code == 422
    big = {"table_id": 1, "items": [], "memo": "x" * (1024 * 1024 + 10)}
    assert client.post("/api/orders", json=big).status_code == 413
    assert client.get("/api/tables/1/active-order").json() is None

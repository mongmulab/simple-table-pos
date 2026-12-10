import React, { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  Box,
  Button,
  Dialog,
  DialogContent,
  DialogTitle,
  IconButton,
  Paper,
  Stack,
  Tab,
  Tabs,
  TextField,
  Typography,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import RemoveIcon from "@mui/icons-material/Remove";
import DeleteIcon from "@mui/icons-material/Delete";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import { api, comma, won } from "../api.js";
import { useUI } from "../components/ui.jsx";

const PAY_METHODS = [
  { code: "CASH", label: "현금", color: "success" },
  { code: "CARD", label: "카드", color: "primary" },
  { code: "TRANSFER", label: "계좌이체", color: "warning" },
  { code: "SERVICE", label: "서비스", color: "inherit" },
];

export default function OrderPage() {
  const { tableId } = useParams();
  const tid = Number(tableId);
  const nav = useNavigate();
  const { toast, confirm } = useUI();

  const [tableName, setTableName] = useState("");
  const [categories, setCategories] = useState([]);
  const [menus, setMenus] = useState([]);
  const [activeCat, setActiveCat] = useState(null);
  const [orderId, setOrderId] = useState(null);
  const [items, setItems] = useState([]);
  const [guestCount, setGuestCount] = useState(0);
  const [memo, setMemo] = useState("");
  const [showPay, setShowPay] = useState(false);
  const [discount, setDiscount] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const [tabs, cats, ms, active] = await Promise.all([
          api.get("/api/tables"),
          api.get("/api/categories"),
          api.get("/api/menus"),
          api.get(`/api/tables/${tid}/active-order`),
        ]);
        const t = tabs.find((x) => x.id === tid);
        setTableName(t ? t.table_name : `#${tid}`);
        setCategories(cats);
        setMenus(ms);
        if (cats.length) setActiveCat(cats[0].id);
        if (active) {
          setOrderId(active.id);
          setGuestCount(active.guest_count || 0);
          setMemo(active.memo || "");
          setItems(
            active.items.map((it) => ({
              menu_id: it.menu_id,
              menu_name: it.menu_name,
              unit_price: it.unit_price,
              quantity: it.quantity,
            }))
          );
        }
      } catch (e) {
        toast(e.message, "error");
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [tid]);

  const total = useMemo(
    () => items.reduce((s, it) => s + it.unit_price * it.quantity, 0),
    [items]
  );
  const shownMenus = menus.filter((m) => !activeCat || m.category_id === activeCat);

  const addMenu = (m) => {
    setItems((prev) => {
      const idx = prev.findIndex((it) => it.menu_id === m.id);
      if (idx >= 0) {
        const next = [...prev];
        next[idx] = { ...next[idx], quantity: next[idx].quantity + 1 };
        return next;
      }
      return [...prev, { menu_id: m.id, menu_name: m.name, unit_price: m.price, quantity: 1 }];
    });
  };
  const changeQty = (idx, delta) => {
    setItems((prev) => {
      const next = [...prev];
      const q = next[idx].quantity + delta;
      if (q <= 0) next.splice(idx, 1);
      else next[idx] = { ...next[idx], quantity: q };
      return next;
    });
  };
  const removeItem = (idx) => setItems((prev) => prev.filter((_, i) => i !== idx));

  const payloadOf = () => ({
    guest_count: Number(guestCount) || 0,
    memo,
    items: items.map((it) => ({
      menu_id: it.menu_id,
      menu_name: it.menu_name,
      unit_price: it.unit_price,
      quantity: it.quantity,
    })),
  });

  const persist = async () => {
    if (orderId) {
      await api.put(`/api/orders/${orderId}`, payloadOf());
      return orderId;
    }
    const o = await api.post("/api/orders", { table_id: tid, ...payloadOf() });
    setOrderId(o.id);
    return o.id;
  };

  const save = async () => {
    if (items.length === 0) return toast("메뉴를 먼저 추가해주세요.", "warning");
    try {
      await persist();
      toast("주문이 저장되었습니다.", "success");
    } catch (e) {
      toast(e.message, "error");
    }
  };

  const callPay = () => {
    if (items.length === 0) return toast("결제할 주문이 없습니다.", "warning");
    setDiscount(0);
    setShowPay(true);
  };

  const doPay = async (method) => {
    try {
      const oid = await persist();
      await api.post(`/api/orders/${oid}/pay`, {
        payment_method: method,
        discount_amount: Number(discount) || 0,
      });
      toast("결제가 완료되었습니다.", "success");
      setShowPay(false);
      nav("/");
    } catch (e) {
      toast(e.message, "error");
    }
  };

  const cancelOrder = async () => {
    if (!orderId) return nav("/");
    const ok = await confirm("이 주문을 취소하시겠습니까?", { danger: true, okText: "주문 취소" });
    if (!ok) return;
    try {
      await api.post(`/api/orders/${orderId}/cancel`);
      toast("주문이 취소되었습니다.", "success");
      nav("/");
    } catch (e) {
      toast(e.message, "error");
    }
  };

  if (loading) return <Typography sx={{ textAlign: "center", mt: 6 }}>불러오는 중...</Typography>;

  const finalAmount = Math.max(total - (Number(discount) || 0), 0);

  return (
    <Box sx={{ height: "100%" }}>
      <Stack direction="row" alignItems="center" spacing={2} sx={{ mb: 2 }}>
        <Button variant="outlined" color="inherit" startIcon={<ArrowBackIcon />} onClick={() => nav(-1)}>
          뒤로
        </Button>
        <Typography variant="h5">{tableName} 주문</Typography>
        <Typography color="text.secondary">{orderId ? `주문번호 ${orderId}` : "신규 주문"}</Typography>
      </Stack>

      <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", md: "1fr 440px" }, gap: 2 }}>
        {/* 메뉴 패널 */}
        <Paper sx={{ p: 2, display: "flex", flexDirection: "column" }}>
          <Tabs
            value={activeCat ?? false}
            onChange={(e, v) => setActiveCat(v)}
            variant="scrollable"
            scrollButtons="auto"
            sx={{ mb: 2, borderBottom: 1, borderColor: "divider" }}
          >
            {categories.map((c) => (
              <Tab key={c.id} value={c.id} label={c.name} />
            ))}
          </Tabs>
          <Box
            sx={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fill, minmax(150px, 1fr))",
              gap: 1.5,
              alignContent: "start",
            }}
          >
            {shownMenus.map((m) => (
              <Button
                key={m.id}
                onClick={() => addMenu(m)}
                sx={{
                  minHeight: 92,
                  flexDirection: "column",
                  bgcolor: "#eef4ff",
                  color: "text.primary",
                  border: "2px solid #cfe0ff",
                  "&:hover": { bgcolor: "#dde9ff" },
                }}
              >
                <Typography sx={{ fontWeight: 700, fontSize: "1.1rem" }}>{m.name}</Typography>
                <Typography sx={{ color: "primary.dark", fontWeight: 700 }}>{comma(m.price)}원</Typography>
              </Button>
            ))}
            {shownMenus.length === 0 && <Typography color="text.secondary">메뉴가 없습니다.</Typography>}
          </Box>
        </Paper>

        {/* 장바구니 패널 */}
        <Paper sx={{ p: 2, display: "flex", flexDirection: "column" }}>
          <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
            <Typography sx={{ fontWeight: 700 }}>인원</Typography>
            <TextField
              type="number"
              size="small"
              value={guestCount}
              onChange={(e) => setGuestCount(e.target.value)}
              sx={{ width: 110 }}
              inputProps={{ min: 0 }}
            />
            <Typography color="text.secondary">명</Typography>
          </Stack>

          <Box sx={{ flex: 1, overflow: "auto", my: 1, minHeight: 200 }}>
            {items.length === 0 && <Typography color="text.secondary">메뉴를 선택해주세요.</Typography>}
            {items.map((it, idx) => (
              <Box
                key={idx}
                sx={{ display: "flex", alignItems: "center", gap: 1, py: 1, borderBottom: 1, borderColor: "divider" }}
              >
                <Typography sx={{ flex: 1, fontSize: "1.05rem" }}>{it.menu_name}</Typography>
                <IconButton color="primary" onClick={() => changeQty(idx, -1)} sx={{ border: 1, borderColor: "divider" }}>
                  <RemoveIcon />
                </IconButton>
                <Typography sx={{ width: 32, textAlign: "center", fontWeight: 800, fontSize: "1.2rem" }}>
                  {it.quantity}
                </Typography>
                <IconButton color="primary" onClick={() => changeQty(idx, 1)} sx={{ border: 1, borderColor: "divider" }}>
                  <AddIcon />
                </IconButton>
                <Typography sx={{ width: 90, textAlign: "right", fontWeight: 700 }}>
                  {comma(it.unit_price * it.quantity)}
                </Typography>
                <IconButton color="error" onClick={() => removeItem(idx)}>
                  <DeleteIcon />
                </IconButton>
              </Box>
            ))}
          </Box>

          <TextField
            placeholder="주문 메모 (예: 덜 맵게)"
            value={memo}
            onChange={(e) => setMemo(e.target.value)}
            fullWidth
            sx={{ mb: 1.5 }}
          />

          <Box
            sx={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              borderTop: "3px solid",
              borderColor: "text.primary",
              py: 1.5,
            }}
          >
            <Typography variant="h6">합계</Typography>
            <Typography variant="h4" sx={{ fontWeight: 800, color: "primary.dark" }}>
              {won(total)}
            </Typography>
          </Box>

          <Stack direction="row" spacing={1.5} sx={{ mb: 1.5 }}>
            <Button fullWidth onClick={save}>주문 저장</Button>
            <Button fullWidth color="success" onClick={callPay}>결제하기</Button>
          </Stack>
          <Button fullWidth variant="outlined" color="error" onClick={cancelOrder}>
            주문 취소
          </Button>
        </Paper>
      </Box>

      <Dialog open={showPay} onClose={() => setShowPay(false)} maxWidth="xs" fullWidth>
        <DialogTitle sx={{ fontWeight: 800 }}>결제</DialogTitle>
        <DialogContent>
          <TextField
            label="할인 금액"
            type="number"
            fullWidth
            value={discount}
            onChange={(e) => setDiscount(e.target.value)}
            sx={{ mt: 1, mb: 2 }}
            inputProps={{ min: 0 }}
          />
          <Box
            sx={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              borderTop: "3px solid",
              borderColor: "text.primary",
              py: 1.5,
              mb: 1,
            }}
          >
            <Typography variant="h6">결제 금액</Typography>
            <Typography variant="h4" sx={{ fontWeight: 800, color: "primary.dark" }}>
              {won(finalAmount)}
            </Typography>
          </Box>
          <Typography color="text.secondary" sx={{ mb: 1.5 }}>
            결제 수단을 선택하세요.
          </Typography>
          <Box sx={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 1.5, mb: 1.5 }}>
            {PAY_METHODS.map((m) => (
              <Button
                key={m.code}
                color={m.color}
                variant={m.color === "inherit" ? "outlined" : "contained"}
                size="large"
                onClick={() => doPay(m.code)}
              >
                {m.label}
              </Button>
            ))}
          </Box>
          <Button fullWidth variant="text" color="inherit" onClick={() => setShowPay(false)}>
            닫기
          </Button>
        </DialogContent>
      </Dialog>
    </Box>
  );
}

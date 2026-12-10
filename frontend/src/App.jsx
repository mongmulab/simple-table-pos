import React, { useEffect, useState } from "react";
import { Navigate, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import {
  AppBar,
  Box,
  Button,
  Stack,
  Toolbar,
  Typography,
} from "@mui/material";
import RestaurantIcon from "@mui/icons-material/Restaurant";
import { api, isAdmin, won } from "./api.js";

import LayoutView from "./pages/LayoutView.jsx";
import StatusBoard from "./pages/StatusBoard.jsx";
import OrderPage from "./pages/OrderPage.jsx";
import AdminLogin from "./pages/AdminLogin.jsx";
import AdminHome from "./pages/AdminHome.jsx";
import MenuManage from "./pages/MenuManage.jsx";
import CategoryManage from "./pages/CategoryManage.jsx";
import TableManage from "./pages/TableManage.jsx";
import LayoutEdit from "./pages/LayoutEdit.jsx";
import SalesView from "./pages/SalesView.jsx";
import Closing from "./pages/Closing.jsx";
import Backup from "./pages/Backup.jsx";
import Settings from "./pages/Settings.jsx";

function Clock() {
  const [now, setNow] = useState(new Date());
  useEffect(() => {
    const t = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(t);
  }, []);
  const pad = (n) => String(n).padStart(2, "0");
  const d = now;
  return (
    <Typography variant="body1" sx={{ color: "rgba(255,255,255,0.85)", fontWeight: 600, whiteSpace: "nowrap" }}>
      {d.getFullYear()}-{pad(d.getMonth() + 1)}-{pad(d.getDate())} {pad(d.getHours())}:{pad(d.getMinutes())}:{pad(d.getSeconds())}
    </Typography>
  );
}

function NavBtn({ to, children }) {
  const nav = useNavigate();
  const loc = useLocation();
  const active = to === "/" ? loc.pathname === "/" : loc.pathname.startsWith(to);
  return (
    <Button
      onClick={() => nav(to)}
      sx={{
        color: "#fff",
        bgcolor: active ? "rgba(255,255,255,0.22)" : "transparent",
        "&:hover": { bgcolor: "rgba(255,255,255,0.3)" },
        minHeight: 48,
      }}
    >
      {children}
    </Button>
  );
}

function TopBar({ storeName }) {
  const [todaySales, setTodaySales] = useState(null);
  const loc = useLocation();

  useEffect(() => {
    let alive = true;
    const load = async () => {
      try {
        const s = await api.get("/api/today-sales");
        if (alive) setTodaySales(s.visible ? s.total_sales : null);
      } catch (_) {}
    };
    load();
    const t = setInterval(load, 15000);
    return () => {
      alive = false;
      clearInterval(t);
    };
  }, [loc.pathname]);

  return (
    <AppBar position="static" elevation={3}>
      <Toolbar sx={{ gap: 1.2, flexWrap: "wrap", py: 1 }}>
        <RestaurantIcon />
        <Typography variant="h6" sx={{ fontWeight: 800, mr: 1 }}>
          {storeName}
        </Typography>
        <NavBtn to="/">테이블 배치도</NavBtn>
        <NavBtn to="/board">현황판</NavBtn>
        <NavBtn to="/admin">관리자</NavBtn>
        <Box sx={{ flex: 1 }} />
        <Stack direction="row" spacing={2} alignItems="center">
          {todaySales !== null && (
            <Typography variant="h6" sx={{ fontWeight: 800, color: "#bbf7d0" }}>
              오늘 매출 {won(todaySales)}
            </Typography>
          )}
          <Clock />
        </Stack>
      </Toolbar>
    </AppBar>
  );
}

function RequireAdmin({ children }) {
  if (!isAdmin()) return <Navigate to="/admin/login" replace />;
  return children;
}

export default function App() {
  const [storeName, setStoreName] = useState("우리가게");

  useEffect(() => {
    api
      .get("/api/settings/public")
      .then((s) => s.store_name && setStoreName(s.store_name))
      .catch(() => {});
  }, []);

  return (
    <Box sx={{ display: "flex", flexDirection: "column", height: "100%" }}>
      <TopBar storeName={storeName} />
      <Box sx={{ flex: 1, overflow: "auto", p: 2.5 }}>
        <Routes>
          <Route path="/" element={<LayoutView />} />
          <Route path="/board" element={<StatusBoard />} />
          <Route path="/order/:tableId" element={<OrderPage />} />

          <Route path="/admin/login" element={<AdminLogin />} />
          <Route path="/admin" element={<RequireAdmin><AdminHome /></RequireAdmin>} />
          <Route path="/admin/menus" element={<RequireAdmin><MenuManage /></RequireAdmin>} />
          <Route path="/admin/categories" element={<RequireAdmin><CategoryManage /></RequireAdmin>} />
          <Route path="/admin/tables" element={<RequireAdmin><TableManage /></RequireAdmin>} />
          <Route path="/admin/layout" element={<RequireAdmin><LayoutEdit /></RequireAdmin>} />
          <Route path="/admin/sales" element={<RequireAdmin><SalesView /></RequireAdmin>} />
          <Route path="/admin/closing" element={<RequireAdmin><Closing /></RequireAdmin>} />
          <Route path="/admin/backup" element={<RequireAdmin><Backup /></RequireAdmin>} />
          <Route path="/admin/settings" element={<RequireAdmin><Settings /></RequireAdmin>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Box>
    </Box>
  );
}

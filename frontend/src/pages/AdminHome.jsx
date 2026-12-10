import React from "react";
import { useNavigate } from "react-router-dom";
import { Box, Button, Card, CardActionArea, Stack, Typography } from "@mui/material";
import RestaurantMenuIcon from "@mui/icons-material/RestaurantMenu";
import CategoryIcon from "@mui/icons-material/Category";
import TableRestaurantIcon from "@mui/icons-material/TableRestaurant";
import EditLocationAltIcon from "@mui/icons-material/EditLocationAlt";
import BarChartIcon from "@mui/icons-material/BarChart";
import NightlightIcon from "@mui/icons-material/Nightlight";
import BackupIcon from "@mui/icons-material/Backup";
import SettingsIcon from "@mui/icons-material/Settings";
import LogoutIcon from "@mui/icons-material/Logout";
import { api, setToken } from "../api.js";

const MENUS = [
  { to: "/admin/menus", label: "메뉴 관리", Icon: RestaurantMenuIcon },
  { to: "/admin/categories", label: "카테고리 관리", Icon: CategoryIcon },
  { to: "/admin/tables", label: "테이블 관리", Icon: TableRestaurantIcon },
  { to: "/admin/layout", label: "테이블 배치 편집", Icon: EditLocationAltIcon },
  { to: "/admin/sales", label: "매출 조회 / 엑셀", Icon: BarChartIcon },
  { to: "/admin/closing", label: "영업 마감", Icon: NightlightIcon },
  { to: "/admin/backup", label: "백업 / 복원", Icon: BackupIcon },
  { to: "/admin/settings", label: "환경 설정", Icon: SettingsIcon },
];

export default function AdminHome() {
  const nav = useNavigate();

  const logout = async () => {
    try {
      await api.post("/api/admin/logout");
    } catch (_) {}
    setToken("");
    nav("/");
  };

  return (
    <Box>
      <Stack direction="row" alignItems="center" sx={{ mb: 2.5 }}>
        <Typography variant="h5">관리자 메뉴</Typography>
        <Box sx={{ flex: 1 }} />
        <Button variant="outlined" color="inherit" startIcon={<LogoutIcon />} onClick={logout}>
          로그아웃
        </Button>
      </Stack>

      <Box sx={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(230px, 1fr))", gap: 2 }}>
        {MENUS.map(({ to, label, Icon }) => (
          <Card key={to}>
            <CardActionArea onClick={() => nav(to)} sx={{ minHeight: 140, display: "flex", flexDirection: "column", gap: 1 }}>
              <Icon sx={{ fontSize: 48, color: "primary.main" }} />
              <Typography variant="h6">{label}</Typography>
            </CardActionArea>
          </Card>
        ))}
      </Box>
    </Box>
  );
}

import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Box, Button, Dialog, DialogActions, DialogContent, DialogTitle, MenuItem,
  Paper, Stack, Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
  TextField, Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import AddIcon from "@mui/icons-material/Add";
import { api, comma } from "../api.js";
import { useUI } from "../components/ui.jsx";

const EMPTY = { name: "", price: 0, category_id: "", sort_order: 0, is_active: 1 };

export default function MenuManage() {
  const [menus, setMenus] = useState([]);
  const [cats, setCats] = useState([]);
  const [editing, setEditing] = useState(null);
  const nav = useNavigate();
  const { toast, confirm } = useUI();

  const load = async () => {
    const [m, c] = await Promise.all([
      api.get("/api/menus?include_inactive=true"),
      api.get("/api/categories?include_inactive=true"),
    ]);
    setMenus(m);
    setCats(c);
  };
  useEffect(() => {
    load().catch((e) => toast(e.message, "error"));
  }, []);

  const catName = (id) => cats.find((c) => c.id === id)?.name || "-";
  const openNew = () => setEditing({ ...EMPTY, category_id: cats[0]?.id ?? "" });

  const save = async () => {
    if (!editing.name.trim()) return toast("메뉴명을 입력하세요.", "warning");
    const payload = {
      name: editing.name.trim(),
      price: Number(editing.price) || 0,
      category_id: editing.category_id ? Number(editing.category_id) : null,
      sort_order: Number(editing.sort_order) || 0,
      is_active: Number(editing.is_active),
    };
    try {
      if (editing.id) await api.put(`/api/admin/menus/${editing.id}`, payload);
      else await api.post("/api/admin/menus", payload);
      setEditing(null);
      toast("저장되었습니다.", "success");
      load();
    } catch (e) {
      toast(e.message, "error");
    }
  };

  const del = async (m) => {
    const ok = await confirm(`'${m.name}' 메뉴를 삭제하시겠습니까?\n(주문 이력이 있으면 판매중지 처리됩니다)`, { danger: true, okText: "삭제" });
    if (!ok) return;
    try {
      await api.del(`/api/admin/menus/${m.id}`);
      toast("처리되었습니다.", "success");
      load();
    } catch (e) {
      toast(e.message, "error");
    }
  };

  return (
    <Box>
      <Stack direction="row" alignItems="center" spacing={2} sx={{ mb: 2 }}>
        <Button variant="outlined" color="inherit" startIcon={<ArrowBackIcon />} onClick={() => nav("/admin")}>관리자</Button>
        <Typography variant="h5">메뉴 관리</Typography>
        <Box sx={{ flex: 1 }} />
        <Button startIcon={<AddIcon />} onClick={openNew}>메뉴 추가</Button>
      </Stack>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>메뉴명</TableCell>
              <TableCell>카테고리</TableCell>
              <TableCell align="right">가격</TableCell>
              <TableCell align="right">정렬</TableCell>
              <TableCell>판매</TableCell>
              <TableCell>관리</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {menus.map((m) => (
              <TableRow key={m.id} sx={m.is_active ? {} : { opacity: 0.5 }}>
                <TableCell>{m.name}</TableCell>
                <TableCell>{catName(m.category_id)}</TableCell>
                <TableCell align="right">{comma(m.price)}원</TableCell>
                <TableCell align="right">{m.sort_order}</TableCell>
                <TableCell>{m.is_active ? "판매중" : "중지"}</TableCell>
                <TableCell>
                  <Stack direction="row" spacing={1}>
                    <Button size="small" onClick={() => setEditing({ ...m, category_id: m.category_id ?? "" })}>수정</Button>
                    <Button size="small" color="error" onClick={() => del(m)}>삭제</Button>
                  </Stack>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      <Dialog open={!!editing} onClose={() => setEditing(null)} maxWidth="xs" fullWidth>
        <DialogTitle sx={{ fontWeight: 800 }}>{editing?.id ? "메뉴 수정" : "메뉴 추가"}</DialogTitle>
        {editing && (
          <DialogContent>
            <Stack spacing={2} sx={{ mt: 1 }}>
              <TextField label="메뉴명" value={editing.name} onChange={(e) => setEditing({ ...editing, name: e.target.value })} autoFocus fullWidth />
              <TextField select label="카테고리" value={editing.category_id} onChange={(e) => setEditing({ ...editing, category_id: e.target.value })} fullWidth>
                <MenuItem value="">(없음)</MenuItem>
                {cats.map((c) => <MenuItem key={c.id} value={c.id}>{c.name}</MenuItem>)}
              </TextField>
              <TextField label="가격 (원)" type="number" value={editing.price} onChange={(e) => setEditing({ ...editing, price: e.target.value })} fullWidth />
              <TextField label="정렬 순서 (작을수록 앞)" type="number" value={editing.sort_order} onChange={(e) => setEditing({ ...editing, sort_order: e.target.value })} fullWidth />
              <TextField select label="판매 여부" value={editing.is_active} onChange={(e) => setEditing({ ...editing, is_active: e.target.value })} fullWidth>
                <MenuItem value={1}>판매중</MenuItem>
                <MenuItem value={0}>판매중지</MenuItem>
              </TextField>
            </Stack>
          </DialogContent>
        )}
        <DialogActions sx={{ p: 2, gap: 1 }}>
          <Button variant="outlined" color="inherit" onClick={() => setEditing(null)}>취소</Button>
          <Button onClick={save}>저장</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}

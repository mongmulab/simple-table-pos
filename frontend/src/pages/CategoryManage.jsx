import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Box, Button, Dialog, DialogActions, DialogContent, DialogTitle, MenuItem,
  Paper, Stack, Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
  TextField, Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import AddIcon from "@mui/icons-material/Add";
import { api } from "../api.js";
import { useUI } from "../components/ui.jsx";

const EMPTY = { name: "", sort_order: 0, is_active: 1 };

export default function CategoryManage() {
  const [cats, setCats] = useState([]);
  const [editing, setEditing] = useState(null);
  const nav = useNavigate();
  const { toast, confirm } = useUI();

  const load = async () => setCats(await api.get("/api/categories?include_inactive=true"));
  useEffect(() => {
    load().catch((e) => toast(e.message, "error"));
  }, []);

  const save = async () => {
    if (!editing.name.trim()) return toast("카테고리명을 입력하세요.", "warning");
    const payload = { name: editing.name.trim(), sort_order: Number(editing.sort_order) || 0, is_active: Number(editing.is_active) };
    try {
      if (editing.id) await api.put(`/api/admin/categories/${editing.id}`, payload);
      else await api.post("/api/admin/categories", payload);
      setEditing(null);
      toast("저장되었습니다.", "success");
      load();
    } catch (e) {
      toast(e.message, "error");
    }
  };

  const del = async (c) => {
    const ok = await confirm(`'${c.name}' 카테고리를 삭제하시겠습니까?`, { danger: true, okText: "삭제" });
    if (!ok) return;
    try {
      await api.del(`/api/admin/categories/${c.id}`);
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
        <Typography variant="h5">카테고리 관리</Typography>
        <Box sx={{ flex: 1 }} />
        <Button startIcon={<AddIcon />} onClick={() => setEditing({ ...EMPTY })}>카테고리 추가</Button>
      </Stack>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>카테고리명</TableCell>
              <TableCell align="right">정렬</TableCell>
              <TableCell>상태</TableCell>
              <TableCell>관리</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {cats.map((c) => (
              <TableRow key={c.id} sx={c.is_active ? {} : { opacity: 0.5 }}>
                <TableCell>{c.name}</TableCell>
                <TableCell align="right">{c.sort_order}</TableCell>
                <TableCell>{c.is_active ? "사용" : "숨김"}</TableCell>
                <TableCell>
                  <Stack direction="row" spacing={1}>
                    <Button size="small" onClick={() => setEditing({ ...c })}>수정</Button>
                    <Button size="small" color="error" onClick={() => del(c)}>삭제</Button>
                  </Stack>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      <Dialog open={!!editing} onClose={() => setEditing(null)} maxWidth="xs" fullWidth>
        <DialogTitle sx={{ fontWeight: 800 }}>{editing?.id ? "카테고리 수정" : "카테고리 추가"}</DialogTitle>
        {editing && (
          <DialogContent>
            <Stack spacing={2} sx={{ mt: 1 }}>
              <TextField label="카테고리명" value={editing.name} onChange={(e) => setEditing({ ...editing, name: e.target.value })} autoFocus fullWidth />
              <TextField label="정렬 순서" type="number" value={editing.sort_order} onChange={(e) => setEditing({ ...editing, sort_order: e.target.value })} fullWidth />
              <TextField select label="상태" value={editing.is_active} onChange={(e) => setEditing({ ...editing, is_active: e.target.value })} fullWidth>
                <MenuItem value={1}>사용</MenuItem>
                <MenuItem value={0}>숨김</MenuItem>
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

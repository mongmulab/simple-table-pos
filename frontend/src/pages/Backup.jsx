import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Box, Button, Paper, Stack, Table, TableBody, TableCell, TableContainer,
  TableHead, TableRow, Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import BackupIcon from "@mui/icons-material/Backup";
import { api } from "../api.js";
import { useUI } from "../components/ui.jsx";

function fmtSize(bytes) {
  if (bytes < 1024) return bytes + " B";
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
  return (bytes / 1024 / 1024).toFixed(1) + " MB";
}

export default function Backup() {
  const [backups, setBackups] = useState([]);
  const nav = useNavigate();
  const { toast, confirm } = useUI();

  const load = async () => {
    try {
      setBackups(await api.get("/api/admin/backups"));
    } catch (e) {
      toast(e.message, "error");
    }
  };
  useEffect(() => { load(); }, []);

  const makeBackup = async () => {
    try {
      const res = await api.post("/api/admin/backups");
      toast(`백업 생성: ${res.filename}`, "success");
      load();
    } catch (e) {
      toast(e.message, "error");
    }
  };

  const restore = async (filename) => {
    const ok = await confirm(
      `'${filename}' 백업으로 복원하시겠습니까?\n현재 데이터는 복원 전 자동 백업됩니다.\n복원 후 프로그램을 다시 시작해야 합니다.`,
      { danger: true, okText: "복원" }
    );
    if (!ok) return;
    try {
      const res = await api.post("/api/admin/backups/restore", { filename });
      toast(res.message, "success");
      load();
    } catch (e) {
      toast(e.message, "error");
    }
  };

  return (
    <Box>
      <Stack direction="row" alignItems="center" spacing={2} sx={{ mb: 2 }}>
        <Button variant="outlined" color="inherit" startIcon={<ArrowBackIcon />} onClick={() => nav("/admin")}>관리자</Button>
        <Typography variant="h5">백업 / 복원</Typography>
        <Box sx={{ flex: 1 }} />
        <Button startIcon={<BackupIcon />} onClick={makeBackup}>지금 백업</Button>
      </Stack>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>백업 파일</TableCell>
              <TableCell>생성 시각</TableCell>
              <TableCell align="right">크기</TableCell>
              <TableCell>복원</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {backups.map((b) => (
              <TableRow key={b.filename}>
                <TableCell>{b.filename}</TableCell>
                <TableCell>{b.created_at}</TableCell>
                <TableCell align="right">{fmtSize(b.size)}</TableCell>
                <TableCell>
                  <Button size="small" color="warning" onClick={() => restore(b.filename)}>복원</Button>
                </TableCell>
              </TableRow>
            ))}
            {backups.length === 0 && (
              <TableRow><TableCell colSpan={4} align="center" sx={{ py: 4, color: "text.secondary" }}>백업 파일이 없습니다.</TableCell></TableRow>
            )}
          </TableBody>
        </Table>
      </TableContainer>
    </Box>
  );
}

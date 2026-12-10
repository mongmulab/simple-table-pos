import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Box, Button, FormControlLabel, MenuItem, Paper, Stack, Switch, TextField, Typography } from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import { api, setToken } from "../api.js";
import { useUI } from "../components/ui.jsx";

export default function Settings() {
  const [s, setS] = useState(null);
  const [newPw, setNewPw] = useState("");
  const nav = useNavigate();
  const { toast } = useUI();

  useEffect(() => {
    api.get("/api/admin/settings").then(setS).catch((e) => toast(e.message, "error"));
  }, []);

  const save = async () => {
    try {
      const payload = {
        store_name: s.store_name,
        refresh_interval_sec: Number(s.refresh_interval_sec) || 10,
        high_amount_threshold: Number(s.high_amount_threshold) || 50000,
        server_port: Number(s.server_port) || 8000,
        lan_access: !!s.lan_access,
        show_today_sales: !!s.show_today_sales,
        extra_backup_dir: (s.extra_backup_dir || "").trim(),
      };
      if (newPw) payload.admin_password = newPw;
      const res = await api.put("/api/admin/settings", payload);
      if (res.password_changed) {
        // 비밀번호를 바꾸면 서버가 기존 로그인을 모두 푼다. 새 비밀번호로 다시 들어온다.
        setToken("");
        toast("비밀번호를 바꿨습니다. 새 비밀번호로 다시 로그인해 주세요.", "success");
        nav("/admin/login");
        return;
      }
      setS(res);
      toast("설정이 저장되었습니다.", "success");
    } catch (e) {
      toast(e.message, "error");
    }
  };

  if (!s) return <Typography sx={{ textAlign: "center", mt: 6 }}>불러오는 중...</Typography>;

  return (
    <Box>
      <Stack direction="row" alignItems="center" spacing={2} sx={{ mb: 2 }}>
        <Button variant="outlined" color="inherit" startIcon={<ArrowBackIcon />} onClick={() => nav("/admin")}>관리자</Button>
        <Typography variant="h5">환경 설정</Typography>
      </Stack>

      <Paper sx={{ p: 3, maxWidth: 560 }}>
        <Stack spacing={2.5}>
          <TextField label="매장명" value={s.store_name || ""} onChange={(e) => setS({ ...s, store_name: e.target.value })} fullWidth />
          <TextField
            label="관리자 비밀번호 (변경 시에만 입력)"
            type="password"
            value={newPw}
            placeholder="변경하지 않으려면 비워두세요 (6자 이상)"
            onChange={(e) => setNewPw(e.target.value)}
            fullWidth
          />
          <TextField select label="화면 자동 갱신 주기" value={s.refresh_interval_sec} onChange={(e) => setS({ ...s, refresh_interval_sec: e.target.value })} fullWidth>
            <MenuItem value={10}>10초</MenuItem>
            <MenuItem value={30}>30초</MenuItem>
          </TextField>
          <TextField label="큰 금액 강조 기준 (원, 초록색 표시)" type="number" value={s.high_amount_threshold} onChange={(e) => setS({ ...s, high_amount_threshold: e.target.value })} fullWidth />
          <TextField label="서버 포트 (변경 시 재시작 필요)" type="number" value={s.server_port} onChange={(e) => setS({ ...s, server_port: e.target.value })} fullWidth />
          <TextField
            label="추가 백업 폴더 (선택)"
            value={s.extra_backup_dir || ""}
            placeholder="예: E:\\pos_backup"
            helperText="마감·수동 백업을 USB 나 클라우드 동기화 폴더에도 복사합니다. 이 PC 에서만 바꿀 수 있습니다."
            onChange={(e) => setS({ ...s, extra_backup_dir: e.target.value })}
            fullWidth
          />
          <FormControlLabel
            control={<Switch checked={!!s.show_today_sales} onChange={(e) => setS({ ...s, show_today_sales: e.target.checked })} />}
            label="로그인하지 않은 화면에도 오늘 매출 표시"
          />
          <FormControlLabel
            control={<Switch checked={!!s.lan_access} onChange={(e) => setS({ ...s, lan_access: e.target.checked })} />}
            label="태블릿·스마트폰 접속 허용 (변경 시 재시작 필요)"
          />
          <Button size="large" onClick={save}>설정 저장</Button>
        </Stack>
      </Paper>
    </Box>
  );
}

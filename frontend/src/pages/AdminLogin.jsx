import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Alert, Box, Button, Paper, TextField, Typography } from "@mui/material";
import LockIcon from "@mui/icons-material/Lock";
import { api, setToken } from "../api.js";
import { useUI } from "../components/ui.jsx";

const pwInput = { style: { textAlign: "center", fontSize: 24 } };

// 관리자 비밀번호를 처음 정하는 화면. 프로그램을 실행한 PC 에서만 된다.
function SetupForm({ isLocal, onDone }) {
  const [pw, setPw] = useState("");
  const [pw2, setPw2] = useState("");
  const { toast } = useUI();

  const save = async () => {
    if (pw !== pw2) {
      toast("두 번 입력한 비밀번호가 서로 다릅니다.", "error");
      return;
    }
    try {
      const res = await api.post("/api/admin/setup", { password: pw });
      setToken(res.token);
      onDone();
    } catch (e) {
      toast(e.message, "error");
    }
  };

  if (!isLocal) {
    return (
      <Alert severity="info" sx={{ textAlign: "left", fontSize: "1rem" }}>
        관리자 비밀번호가 아직 없습니다. 프로그램을 실행한 PC 에서 이 화면을 열어 먼저 정해 주세요.
      </Alert>
    );
  }

  return (
    <>
      <Typography color="text.secondary" sx={{ mb: 3 }}>
        처음 사용합니다. 관리자 비밀번호를 정해 주세요. (6자 이상)
      </Typography>
      <TextField type="password" value={pw} onChange={(e) => setPw(e.target.value)}
        placeholder="새 비밀번호" fullWidth autoFocus inputProps={pwInput} sx={{ mb: 2 }} />
      <TextField type="password" value={pw2} onChange={(e) => setPw2(e.target.value)}
        onKeyDown={(e) => e.key === "Enter" && save()}
        placeholder="한 번 더 입력" fullWidth inputProps={pwInput} sx={{ mb: 3 }} />
      <Button fullWidth size="large" onClick={save}>비밀번호 정하기</Button>
      <Typography color="text.secondary" sx={{ mt: 2, fontSize: "0.9rem" }}>
        비밀번호는 다시 볼 수 없습니다. 잊지 않게 적어 두세요.
      </Typography>
    </>
  );
}

export default function AdminLogin() {
  const [pw, setPw] = useState("");
  const [status, setStatus] = useState(null);
  const nav = useNavigate();
  const { toast } = useUI();

  useEffect(() => {
    api.get("/api/admin/status").then(setStatus).catch((e) => toast(e.message, "error"));
  }, []);

  const login = async () => {
    try {
      const res = await api.post("/api/admin/login", { password: pw });
      setToken(res.token);
      nav("/admin");
    } catch (e) {
      toast(e.message, "error");
      setPw("");
    }
  };

  if (!status) return <Typography sx={{ textAlign: "center", mt: 6 }}>불러오는 중...</Typography>;

  return (
    <Box sx={{ display: "flex", justifyContent: "center", mt: 6 }}>
      <Paper sx={{ p: 4, width: 400, textAlign: "center" }}>
        <LockIcon sx={{ fontSize: 56, color: "primary.main" }} />
        <Typography variant="h5" sx={{ my: 1 }}>
          {status.password_set ? "관리자 로그인" : "관리자 비밀번호 정하기"}
        </Typography>
        {status.password_set ? (
          <>
            <Typography color="text.secondary" sx={{ mb: 3 }}>관리자 비밀번호를 입력하세요.</Typography>
            <TextField
              type="password"
              value={pw}
              onChange={(e) => setPw(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && login()}
              placeholder="비밀번호"
              fullWidth
              autoFocus
              inputProps={pwInput}
              sx={{ mb: 3 }}
            />
            <Button fullWidth size="large" onClick={login}>로그인</Button>
          </>
        ) : (
          <SetupForm isLocal={status.is_local} onDone={() => nav("/admin")} />
        )}
      </Paper>
    </Box>
  );
}

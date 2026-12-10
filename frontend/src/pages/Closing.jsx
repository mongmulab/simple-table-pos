import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Alert, Box, Button, Card, CardContent, Paper, Stack, TextField, Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import RefreshIcon from "@mui/icons-material/Refresh";
import { api, won } from "../api.js";
import { useUI } from "../components/ui.jsx";

function Sum({ label, value, color }) {
  return (
    <Card>
      <CardContent sx={{ py: 1.5 }}>
        <Typography color="text.secondary" sx={{ fontSize: "0.95rem" }}>{label}</Typography>
        <Typography variant="h5" sx={{ fontWeight: 800, color }}>{value}</Typography>
      </CardContent>
    </Card>
  );
}

export default function Closing() {
  const [preview, setPreview] = useState(null);
  const [memo, setMemo] = useState("");
  const [done, setDone] = useState(null);
  const nav = useNavigate();
  const { toast, confirm } = useUI();

  const load = async () => {
    try {
      setPreview(await api.get("/api/admin/closing/preview"));
    } catch (e) {
      toast(e.message, "error");
    }
  };
  useEffect(() => { load(); }, []);

  const doClose = async () => {
    if (preview?.has_unpaid) {
      const ok = await confirm("아직 결제되지 않은 테이블이 있습니다.\n그래도 마감을 진행하시겠습니까?", { danger: true, okText: "마감 진행" });
      if (!ok) return;
    } else {
      const ok = await confirm("오늘 영업을 마감하시겠습니까?\n(DB가 자동 백업됩니다)", { okText: "마감" });
      if (!ok) return;
    }
    try {
      const res = await api.post("/api/admin/closing", { memo });
      setDone(res);
      toast("영업 마감이 완료되었습니다.", "success");
    } catch (e) {
      toast(e.message, "error");
    }
  };

  return (
    <Box>
      <Stack direction="row" alignItems="center" spacing={2} sx={{ mb: 2 }}>
        <Button variant="outlined" color="inherit" startIcon={<ArrowBackIcon />} onClick={() => nav("/admin")}>관리자</Button>
        <Typography variant="h5">영업 마감</Typography>
        <Box sx={{ flex: 1 }} />
        <Button variant="outlined" startIcon={<RefreshIcon />} onClick={load}>새로고침</Button>
      </Stack>

      {preview && (
        <>
          {preview.has_unpaid && (
            <Alert severity="warning" sx={{ mb: 2, fontSize: "1.05rem" }}>
              <Typography sx={{ fontWeight: 800, mb: 1 }}>미결제 테이블이 있습니다</Typography>
              {preview.unpaid_tables.map((u) => (
                <div key={u.order_id}>{u.table_name}: {won(u.amount)}</div>
              ))}
              <Typography sx={{ mt: 1 }}>결제 완료 후 마감을 진행해주세요.</Typography>
            </Alert>
          )}

          <Box sx={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: 1.5, mb: 2 }}>
            <Sum label="영업일자" value={preview.closing_date} />
            <Sum label="오늘 매출" value={won(preview.total_sales)} color="success.main" />
            <Sum label="주문 건수" value={`${preview.order_count}건`} />
            <Sum label="현금" value={won(preview.cash_sales)} />
            <Sum label="카드" value={won(preview.card_sales)} />
            <Sum label="계좌이체" value={won(preview.transfer_sales)} />
          </Box>

          <Paper sx={{ p: 2 }}>
            <TextField label="마감 메모 (선택)" value={memo} onChange={(e) => setMemo(e.target.value)} fullWidth sx={{ mb: 2 }} placeholder="특이사항" />
            <Button fullWidth size="large" onClick={doClose}>영업 마감 및 백업</Button>
          </Paper>
        </>
      )}

      {done && (
        <Alert severity="success" sx={{ mt: 2, fontSize: "1.05rem" }}>
          <Typography sx={{ fontWeight: 800 }}>마감 완료</Typography>
          <div>{done.closing_date} · 매출 {won(done.total_sales)} · {done.order_count}건</div>
          <div>백업 파일: {done.backup_file}</div>
          {done.extra_backup?.ok && <div>{done.extra_backup.message}</div>}
        </Alert>
      )}
      {done?.extra_backup && !done.extra_backup.ok && (
        <Alert severity="warning" sx={{ mt: 2, fontSize: "1.05rem" }}>
          <Typography sx={{ fontWeight: 800 }}>추가 백업을 하지 못했습니다</Typography>
          <div>{done.extra_backup.message}</div>
          <div>이 PC 안의 백업은 정상으로 만들어졌습니다.</div>
        </Alert>
      )}
    </Box>
  );
}

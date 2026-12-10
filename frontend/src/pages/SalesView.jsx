import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Box, Button, Card, CardContent, FormControlLabel, MenuItem, Pagination,
  Paper, Stack, Switch, Table, TableBody, TableCell, TableContainer, TableHead,
  TableRow, TextField, Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import DownloadIcon from "@mui/icons-material/Download";
import { api, comma, downloadFile, localDate, won } from "../api.js";
import { useUI } from "../components/ui.jsx";

// 날짜는 모두 이 기기 시각 기준으로 계산한다(localDate). UTC 로 바꾸면 하루가 밀린다.
const todayStr = () => localDate();
function addDays(s, n) {
  const d = new Date(s + "T00:00:00");
  d.setDate(d.getDate() + n);
  return localDate(d);
}
function startOfWeek(s) {
  const d = new Date(s + "T00:00:00");
  const day = (d.getDay() + 6) % 7;
  d.setDate(d.getDate() - day);
  return localDate(d);
}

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

export default function SalesView() {
  const nav = useNavigate();
  const { toast } = useUI();

  const [startDate, setStartDate] = useState(todayStr());
  const [endDate, setEndDate] = useState(todayStr());
  const [method, setMethod] = useState("");
  const [tableId, setTableId] = useState("");
  const [includeCanceled, setIncludeCanceled] = useState(true);
  const [tables, setTables] = useState([]);

  const [summary, setSummary] = useState(null);
  const [grid, setGrid] = useState({ rows: [], total: 0, page: 1, total_pages: 1 });
  const [pageSize, setPageSize] = useState(25);

  useEffect(() => {
    api.get("/api/tables?include_inactive=true").then(setTables).catch(() => {});
  }, []);

  const buildQuery = (extra = {}) => {
    const p = new URLSearchParams({ start_date: startDate, end_date: endDate, include_canceled: String(includeCanceled), ...extra });
    if (method) p.set("payment_method", method);
    if (tableId) p.set("table_id", tableId);
    return p.toString();
  };

  const search = async (toPage = 1, ps = pageSize) => {
    try {
      const [sum, g] = await Promise.all([
        api.get(`/api/sales/summary?${buildQuery()}`),
        api.get(`/api/sales/orders?${buildQuery({ page: toPage, page_size: ps })}`),
      ]);
      setSummary(sum);
      setGrid(g);
    } catch (e) {
      toast(e.message, "error");
    }
  };

  const presetDay = () => { const t = todayStr(); setStartDate(t); setEndDate(t); };
  const presetWeek = () => { const s = startOfWeek(todayStr()); setStartDate(s); setEndDate(addDays(s, 6)); };
  const presetMonth = () => {
    const now = new Date();
    setStartDate(localDate(new Date(now.getFullYear(), now.getMonth(), 1)));
    setEndDate(localDate(new Date(now.getFullYear(), now.getMonth() + 1, 0)));
  };

  const exportExcel = async () => {
    try {
      await downloadFile(`/api/sales/export/excel?${buildQuery()}`, "sales.xlsx");
    } catch (e) {
      toast(e.message, "error");
    }
  };

  useEffect(() => {
    search(1, pageSize);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const changePageSize = (ps) => { setPageSize(ps); search(1, ps); };

  return (
    <Box>
      <Stack direction="row" alignItems="center" spacing={2} sx={{ mb: 2 }}>
        <Button variant="outlined" color="inherit" startIcon={<ArrowBackIcon />} onClick={() => nav("/admin")}>관리자</Button>
        <Typography variant="h5">매출 조회</Typography>
      </Stack>

      <Paper sx={{ p: 2, mb: 2 }}>
        <Stack direction="row" spacing={1.5} sx={{ mb: 2 }} flexWrap="wrap" useFlexGap>
          <Button variant="outlined" onClick={presetDay}>오늘</Button>
          <Button variant="outlined" onClick={presetWeek}>이번 주</Button>
          <Button variant="outlined" onClick={presetMonth}>이번 달</Button>
        </Stack>
        <Stack direction="row" spacing={1.5} alignItems="center" flexWrap="wrap" useFlexGap>
          <TextField label="시작일" type="date" size="small" value={startDate} onChange={(e) => setStartDate(e.target.value)} InputLabelProps={{ shrink: true }} />
          <TextField label="종료일" type="date" size="small" value={endDate} onChange={(e) => setEndDate(e.target.value)} InputLabelProps={{ shrink: true }} />
          <TextField select label="결제수단" size="small" value={method} onChange={(e) => setMethod(e.target.value)} sx={{ minWidth: 130 }}>
            <MenuItem value="">전체</MenuItem>
            <MenuItem value="CASH">현금</MenuItem>
            <MenuItem value="CARD">카드</MenuItem>
            <MenuItem value="TRANSFER">계좌이체</MenuItem>
            <MenuItem value="SERVICE">서비스</MenuItem>
          </TextField>
          <TextField select label="테이블" size="small" value={tableId} onChange={(e) => setTableId(e.target.value)} sx={{ minWidth: 140 }}>
            <MenuItem value="">전체</MenuItem>
            {tables.map((t) => <MenuItem key={t.id} value={t.id}>{t.table_name}</MenuItem>)}
          </TextField>
          <FormControlLabel control={<Switch checked={includeCanceled} onChange={(e) => setIncludeCanceled(e.target.checked)} />} label="취소 포함" />
          <Button onClick={() => search(1, pageSize)}>조회</Button>
          <Button color="success" startIcon={<DownloadIcon />} onClick={exportExcel}>엑셀 다운로드</Button>
        </Stack>
        <Typography color="text.secondary" sx={{ mt: 1.5, fontSize: "0.9rem" }}>
          ※ 조회 기간은 최대 3개월까지만 선택할 수 있습니다.
        </Typography>
      </Paper>

      {summary && (
        <Box sx={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: 1.5, mb: 2 }}>
          <Sum label="총 매출" value={won(summary.total_sales)} color="success.main" />
          <Sum label="주문 건수" value={`${comma(summary.order_count)}건`} />
          <Sum label="평균 주문" value={won(summary.avg_amount)} />
          <Sum label="카드" value={won(summary.card_sales)} />
          <Sum label="현금" value={won(summary.cash_sales)} />
          <Sum label="계좌이체" value={won(summary.transfer_sales)} />
          <Sum label="취소 금액" value={won(summary.cancel_amount)} color="error.main" />
        </Box>
      )}

      <Paper sx={{ p: 2 }}>
        <Stack direction="row" alignItems="center" sx={{ mb: 1.5 }}>
          <Typography color="text.secondary">총 {comma(grid.total)}건</Typography>
          <Box sx={{ flex: 1 }} />
          <TextField select label="페이지 크기" size="small" value={pageSize} onChange={(e) => changePageSize(Number(e.target.value))} sx={{ minWidth: 130 }}>
            <MenuItem value={25}>25건</MenuItem>
            <MenuItem value={50}>50건</MenuItem>
            <MenuItem value={100}>100건</MenuItem>
          </TextField>
        </Stack>

        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>결제일시</TableCell>
                <TableCell align="right">주문번호</TableCell>
                <TableCell>테이블</TableCell>
                <TableCell>메뉴 요약</TableCell>
                <TableCell align="right">주문금액</TableCell>
                <TableCell align="right">할인</TableCell>
                <TableCell align="right">결제금액</TableCell>
                <TableCell>결제수단</TableCell>
                <TableCell align="right">인원</TableCell>
                <TableCell>상태</TableCell>
                <TableCell>메모</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {grid.rows.map((r) => (
                <TableRow key={r.order_id} sx={r.status === "CANCELED" ? { color: "error.main", "& td": { color: "error.main" } } : {}}>
                  <TableCell>{r.paid_at}</TableCell>
                  <TableCell align="right">{r.order_id}</TableCell>
                  <TableCell>{r.table_name}</TableCell>
                  <TableCell>{r.menu_summary}</TableCell>
                  <TableCell align="right">{comma(r.total_amount)}</TableCell>
                  <TableCell align="right">{comma(r.discount_amount)}</TableCell>
                  <TableCell align="right">{comma(r.final_amount)}</TableCell>
                  <TableCell>{r.payment_method_label}</TableCell>
                  <TableCell align="right">{r.guest_count}</TableCell>
                  <TableCell>{r.status_label}</TableCell>
                  <TableCell>{r.memo}</TableCell>
                </TableRow>
              ))}
              {grid.rows.length === 0 && (
                <TableRow><TableCell colSpan={11} align="center" sx={{ py: 4, color: "text.secondary" }}>조회 결과가 없습니다.</TableCell></TableRow>
              )}
            </TableBody>
          </Table>
        </TableContainer>

        <Stack alignItems="center" sx={{ mt: 2 }}>
          <Pagination
            count={grid.total_pages}
            page={grid.page}
            onChange={(e, p) => search(p, pageSize)}
            color="primary"
            showFirstButton
            showLastButton
            size="large"
          />
        </Stack>
      </Paper>
    </Box>
  );
}

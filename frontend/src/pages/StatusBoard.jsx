import React, { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Box, Card, CardContent, Chip, Typography } from "@mui/material";
import { api, won } from "../api.js";
import { elapsedText, startTimeText, statusLabel, tableColor } from "../components/status.js";

function SummaryCard({ label, value, color }) {
  return (
    <Card>
      <CardContent>
        <Typography color="text.secondary">{label}</Typography>
        <Typography variant="h4" sx={{ mt: 0.5, fontWeight: 800, color }}>
          {value}
        </Typography>
      </CardContent>
    </Card>
  );
}

export default function StatusBoard() {
  const [tables, setTables] = useState([]);
  const [todaySales, setTodaySales] = useState(null);
  const [refreshSec, setRefreshSec] = useState(10);
  const nav = useNavigate();
  const timer = useRef(null);

  const load = async () => {
    try {
      const [st, sales] = await Promise.all([
        api.get("/api/tables/status"),
        api.get("/api/today-sales"),
      ]);
      setTables(st);
      setTodaySales(sales.visible ? sales.total_sales : null);
    } catch (_) {}
  };

  useEffect(() => {
    api
      .get("/api/settings/public")
      .then((s) => s.refresh_interval_sec && setRefreshSec(s.refresh_interval_sec))
      .catch(() => {});
    load();
  }, []);

  useEffect(() => {
    if (timer.current) clearInterval(timer.current);
    timer.current = setInterval(load, refreshSec * 1000);
    return () => clearInterval(timer.current);
  }, [refreshSec]);

  const inUse = tables.filter((t) => t.status !== "EMPTY").length;
  const openTotal = tables.reduce((s, t) => s + (t.total_amount || 0), 0);

  return (
    <Box>
      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
          gap: 2,
          mb: 2.5,
        }}
      >
        <SummaryCard label="사용 중 테이블" value={`${inUse} / ${tables.length}`} />
        <SummaryCard label="현재 주문 합계 (미결제)" value={won(openTotal)} />
        {todaySales !== null && (
          <SummaryCard label="오늘 매출 (결제완료)" value={won(todaySales)} color="success.main" />
        )}
      </Box>

      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fill, minmax(270px, 1fr))",
          gap: 2,
        }}
      >
        {tables.map((t) => {
          const color = tableColor(t);
          return (
            <Card
              key={t.table_id}
              onClick={() => nav(`/order/${t.table_id}`)}
              sx={{
                cursor: "pointer",
                borderLeft: `12px solid ${color}`,
                transition: "transform .08s",
                "&:active": { transform: "scale(0.98)" },
              }}
            >
              <CardContent sx={{ display: "flex", flexDirection: "column", minHeight: 150 }}>
                <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <Typography variant="h6" sx={{ fontWeight: 800 }}>
                    {t.table_name}
                  </Typography>
                  <Chip label={statusLabel(t)} sx={{ bgcolor: color, color: "#fff" }} />
                </Box>
                <Typography color="text.secondary" sx={{ flex: 1, my: 1, fontSize: "1rem", lineHeight: 1.4 }}>
                  {t.item_summary || (t.status === "EMPTY" ? "비어 있음" : "-")}
                </Typography>
                <Typography variant="h5" sx={{ textAlign: "right", fontWeight: 800 }}>
                  {won(t.total_amount)}
                </Typography>
                <Box sx={{ display: "flex", justifyContent: "space-between", color: "text.secondary", fontSize: "0.9rem", mt: 0.5 }}>
                  <span>{t.guest_count ? `${t.guest_count}명` : ""}</span>
                  <span>{t.opened_at ? `${startTimeText(t.opened_at)} · ${elapsedText(t.opened_at)}` : ""}</span>
                </Box>
              </CardContent>
            </Card>
          );
        })}
      </Box>
    </Box>
  );
}

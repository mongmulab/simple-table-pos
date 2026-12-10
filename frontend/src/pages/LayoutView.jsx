import React, { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Box, Button, Stack, Typography } from "@mui/material";
import RefreshIcon from "@mui/icons-material/Refresh";
import { api, comma } from "../api.js";
import { statusLabel, tableColor } from "../components/status.js";
import { OBJECT_STYLES, objectLabel } from "../components/objects.js";

export default function LayoutView() {
  const [layouts, setLayouts] = useState([]);
  const [statusMap, setStatusMap] = useState({});
  const [objects, setObjects] = useState([]);
  const [refreshSec, setRefreshSec] = useState(10);
  const nav = useNavigate();
  const timer = useRef(null);

  const load = async () => {
    try {
      const [lay, st, objs] = await Promise.all([
        api.get("/api/layout/tables"),
        api.get("/api/tables/status"),
        api.get("/api/layout/objects"),
      ]);
      setLayouts(lay);
      const map = {};
      st.forEach((s) => (map[s.table_id] = s));
      setStatusMap(map);
      setObjects(objs);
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

  return (
    <Box>
      <Stack direction="row" alignItems="center" spacing={2} sx={{ mb: 1.5, flexWrap: "wrap" }}>
        <Typography variant="h5">테이블 배치도</Typography>
        <Typography color="text.secondary">
          테이블을 누르면 주문 화면으로 이동합니다 · {refreshSec}초마다 자동 갱신
        </Typography>
        <Box sx={{ flex: 1 }} />
        <Button variant="outlined" startIcon={<RefreshIcon />} onClick={load}>
          새로고침
        </Button>
      </Stack>

      <div className="layout-canvas">
        {objects.map((o) => {
          const st = OBJECT_STYLES[o.object_type] || OBJECT_STYLES.TEXT;
          return (
            <div
              key={"obj" + o.id}
              className="obj-box"
              style={{
                left: o.x,
                top: o.y,
                width: o.width,
                height: o.height,
                transform: o.rotation ? `rotate(${o.rotation}deg)` : undefined,
                background: st.bg,
                color: st.color,
                border: st.border,
              }}
            >
              {o.label || objectLabel(o.object_type)}
            </div>
          );
        })}

        {layouts.map((t) => {
          const st = statusMap[t.table_id] || { status: "EMPTY", total_amount: 0 };
          const color = tableColor(st);
          return (
            <div
              key={t.table_id}
              className={"table-box" + (t.shape === "ROUND" ? " round" : "")}
              style={{
                left: t.x,
                top: t.y,
                width: t.width,
                height: t.height,
                background: color,
                borderColor: color,
                transform: t.rotation ? `rotate(${t.rotation}deg)` : undefined,
              }}
              onClick={() => nav(`/order/${t.table_id}`)}
            >
              <div className="tname">{t.table_name}</div>
              <div className="tstat">{statusLabel(st)}</div>
              <div className="tamt">{comma(st.total_amount)}원</div>
            </div>
          );
        })}
      </div>
    </Box>
  );
}

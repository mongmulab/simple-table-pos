import React, { useEffect, useRef, useState } from "react";
import { Rnd } from "react-rnd";
import { useNavigate } from "react-router-dom";
import {
  Box, Button, Divider, FormControlLabel, IconButton, MenuItem, Paper, Slider,
  Stack, Switch, TextField, ToggleButton, ToggleButtonGroup, Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import SaveIcon from "@mui/icons-material/Save";
import RestartAltIcon from "@mui/icons-material/RestartAlt";
import DeleteIcon from "@mui/icons-material/Delete";
import AddIcon from "@mui/icons-material/Add";
import { api } from "../api.js";
import { useUI } from "../components/ui.jsx";
import { OBJECT_STYLES, OBJECT_TYPES, defaultObject, objectLabel } from "../components/objects.js";

const GRID = 20;
const snap = (v) => Math.round(v / GRID) * GRID;

export default function LayoutEdit() {
  const [tables, setTables] = useState([]);
  const [objects, setObjects] = useState([]);
  const [snapOn, setSnapOn] = useState(true);
  const [selected, setSelected] = useState(null); // {kind:'table'|'object', key}
  const [addType, setAddType] = useState("ENTRANCE");
  const keyRef = useRef(1);
  const nav = useNavigate();
  const { toast, confirm } = useUI();

  const load = async () => {
    const [lay, objs] = await Promise.all([
      api.get("/api/layout/tables"),
      api.get("/api/layout/objects"),
    ]);
    setTables(lay.map((t) => ({ ...t, _key: `t${t.table_id}` })));
    setObjects(objs.map((o) => ({ ...o, _key: `o${keyRef.current++}` })));
    setSelected(null);
  };
  useEffect(() => {
    load().catch((e) => toast(e.message, "error"));
  }, []);

  const updTable = (key, patch) =>
    setTables((prev) => prev.map((t) => (t._key === key ? { ...t, ...patch } : t)));
  const updObject = (key, patch) =>
    setObjects((prev) => prev.map((o) => (o._key === key ? { ...o, ...patch } : o)));

  const addObject = () => {
    const o = { ...defaultObject(addType), _key: `o${keyRef.current++}` };
    setObjects((prev) => [...prev, o]);
    setSelected({ kind: "object", key: o._key });
  };

  const deleteObject = (key) => {
    setObjects((prev) => prev.filter((o) => o._key !== key));
    setSelected(null);
  };

  const save = async () => {
    try {
      await api.put("/api/admin/layout/tables", {
        layouts: tables.map((t) => ({
          table_id: t.table_id, x: t.x, y: t.y, width: t.width, height: t.height,
          shape: t.shape, rotation: t.rotation || 0, z_index: t.z_index || 0,
          is_visible: t.is_visible ?? 1,
        })),
      });
      await api.put("/api/admin/layout/objects", {
        objects: objects.map((o) => ({
          object_type: o.object_type, label: o.label || "", x: o.x, y: o.y,
          width: o.width, height: o.height, rotation: o.rotation || 0,
          z_index: o.z_index || 0, is_visible: o.is_visible ?? 1,
        })),
      });
      toast("배치가 저장되었습니다.", "success");
    } catch (e) {
      toast(e.message, "error");
    }
  };

  const reset = async () => {
    const ok = await confirm("테이블 배치를 기본 자동 배열로 초기화하시겠습니까?\n(배경 오브젝트는 유지됩니다)", { okText: "초기화" });
    if (!ok) return;
    try {
      await api.post("/api/admin/layout/tables/reset");
      toast("초기화되었습니다.", "success");
      load();
    } catch (e) {
      toast(e.message, "error");
    }
  };

  const onDragStop = (kind, key, d) => {
    const patch = { x: snapOn ? snap(d.x) : Math.round(d.x), y: snapOn ? snap(d.y) : Math.round(d.y) };
    kind === "table" ? updTable(key, patch) : updObject(key, patch);
  };
  const onResizeStop = (kind, key, ref, pos) => {
    const patch = {
      width: parseInt(ref.style.width, 10),
      height: parseInt(ref.style.height, 10),
      x: Math.round(pos.x),
      y: Math.round(pos.y),
    };
    kind === "table" ? updTable(key, patch) : updObject(key, patch);
  };

  const sel =
    selected?.kind === "table"
      ? tables.find((t) => t._key === selected.key)
      : selected?.kind === "object"
      ? objects.find((o) => o._key === selected.key)
      : null;

  return (
    <Box>
      <Stack direction="row" alignItems="center" spacing={1.5} sx={{ mb: 2, flexWrap: "wrap" }} useFlexGap>
        <Button variant="outlined" color="inherit" startIcon={<ArrowBackIcon />} onClick={() => nav("/admin")}>관리자</Button>
        <Typography variant="h5">테이블 배치 편집</Typography>
        <Box sx={{ flex: 1 }} />
        <FormControlLabel control={<Switch checked={snapOn} onChange={(e) => setSnapOn(e.target.checked)} />} label="격자 정렬" />
        <Button variant="outlined" color="warning" startIcon={<RestartAltIcon />} onClick={reset}>배치 초기화</Button>
        <Button startIcon={<SaveIcon />} onClick={save}>배치 저장</Button>
      </Stack>

      <Stack direction="row" alignItems="center" spacing={1.5} sx={{ mb: 2 }} flexWrap="wrap" useFlexGap>
        <Typography color="text.secondary">배경 오브젝트 추가:</Typography>
        <TextField select size="small" value={addType} onChange={(e) => setAddType(e.target.value)} sx={{ minWidth: 140 }}>
          {OBJECT_TYPES.map((o) => <MenuItem key={o.type} value={o.type}>{o.label}</MenuItem>)}
        </TextField>
        <Button startIcon={<AddIcon />} onClick={addObject}>추가</Button>
        <Typography color="text.secondary" sx={{ ml: 1 }}>
          항목을 눌러 선택 → 오른쪽에서 회전/모양/크기 조절 · 드래그로 이동 · 모서리로 크기 변경
        </Typography>
      </Stack>

      <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", md: "1fr 330px" }, gap: 2 }}>
        <Box className="layout-canvas" sx={{ minHeight: 660 }} onMouseDown={(e) => { if (e.target.classList.contains("layout-canvas")) setSelected(null); }}>
          {/* 배경 오브젝트 (테이블보다 아래) */}
          {objects.map((o) => {
            const st = OBJECT_STYLES[o.object_type] || OBJECT_STYLES.TEXT;
            const isSel = selected?.kind === "object" && selected.key === o._key;
            return (
              <Rnd
                key={o._key}
                size={{ width: o.width, height: o.height }}
                position={{ x: o.x, y: o.y }}
                bounds="parent"
                dragGrid={snapOn ? [GRID, GRID] : [1, 1]}
                resizeGrid={snapOn ? [GRID, GRID] : [1, 1]}
                style={{ zIndex: 1 }}
                onDragStart={() => setSelected({ kind: "object", key: o._key })}
                onDragStop={(e, d) => onDragStop("object", o._key, d)}
                onResizeStop={(e, dir, ref, delta, pos) => onResizeStop("object", o._key, ref, pos)}
              >
                <div
                  className={"obj-box" + (isSel ? " editor-selected" : "")}
                  style={{ width: "100%", height: "100%", transform: o.rotation ? `rotate(${o.rotation}deg)` : undefined, background: st.bg, color: st.color, border: st.border, cursor: "move" }}
                  onMouseDown={() => setSelected({ kind: "object", key: o._key })}
                >
                  {o.label || objectLabel(o.object_type)}
                </div>
              </Rnd>
            );
          })}

          {/* 테이블 */}
          {tables.map((t) => {
            const isSel = selected?.kind === "table" && selected.key === t._key;
            return (
              <Rnd
                key={t._key}
                size={{ width: t.width, height: t.height }}
                position={{ x: t.x, y: t.y }}
                bounds="parent"
                dragGrid={snapOn ? [GRID, GRID] : [1, 1]}
                resizeGrid={snapOn ? [GRID, GRID] : [1, 1]}
                style={{ zIndex: 2 }}
                onDragStart={() => setSelected({ kind: "table", key: t._key })}
                onDragStop={(e, d) => onDragStop("table", t._key, d)}
                onResizeStop={(e, dir, ref, delta, pos) => onResizeStop("table", t._key, ref, pos)}
              >
                <div
                  className={"table-box" + (t.shape === "ROUND" ? " round" : "") + (isSel ? " editor-selected" : "")}
                  style={{ width: "100%", height: "100%", background: "#2563eb", borderColor: "#1d4ed8", transform: t.rotation ? `rotate(${t.rotation}deg)` : undefined, cursor: "move" }}
                  onMouseDown={() => setSelected({ kind: "table", key: t._key })}
                >
                  <div className="tname">{t.table_name}</div>
                  <div className="tstat">{t.shape === "ROUND" ? "원형" : "사각형"}</div>
                </div>
              </Rnd>
            );
          })}
        </Box>

        {/* 속성 패널 */}
        <Paper sx={{ p: 2, alignSelf: "start", position: "sticky", top: 8 }}>
          <Typography variant="h6" sx={{ mb: 1 }}>속성</Typography>
          <Divider sx={{ mb: 2 }} />
          {!sel && <Typography color="text.secondary">항목을 선택하세요.</Typography>}

          {sel && (
            <Stack spacing={2}>
              <Typography sx={{ fontWeight: 800 }}>
                {selected.kind === "table" ? sel.table_name : `배경: ${objectLabel(sel.object_type)}`}
              </Typography>

              {selected.kind === "object" && (
                <TextField
                  label="라벨(글자)"
                  size="small"
                  value={sel.label || ""}
                  onChange={(e) => updObject(sel._key, { label: e.target.value })}
                  fullWidth
                />
              )}

              {selected.kind === "table" && (
                <Box>
                  <Typography color="text.secondary" sx={{ mb: 0.5 }}>모양</Typography>
                  <ToggleButtonGroup
                    exclusive
                    fullWidth
                    value={sel.shape}
                    onChange={(e, v) => v && updTable(sel._key, { shape: v })}
                  >
                    <ToggleButton value="RECT">사각형</ToggleButton>
                    <ToggleButton value="ROUND">원형</ToggleButton>
                  </ToggleButtonGroup>
                </Box>
              )}

              <Box>
                <Typography color="text.secondary">회전: {sel.rotation || 0}°</Typography>
                <Slider
                  value={sel.rotation || 0}
                  min={0}
                  max={345}
                  step={15}
                  marks={[{ value: 0 }, { value: 90 }, { value: 180 }, { value: 270 }]}
                  onChange={(e, v) =>
                    selected.kind === "table" ? updTable(sel._key, { rotation: v }) : updObject(sel._key, { rotation: v })
                  }
                />
              </Box>

              <Stack direction="row" spacing={1}>
                <TextField
                  label="너비" type="number" size="small" value={sel.width}
                  onChange={(e) => {
                    const w = Number(e.target.value) || 40;
                    selected.kind === "table" ? updTable(sel._key, { width: w }) : updObject(sel._key, { width: w });
                  }}
                />
                <TextField
                  label="높이" type="number" size="small" value={sel.height}
                  onChange={(e) => {
                    const h = Number(e.target.value) || 40;
                    selected.kind === "table" ? updTable(sel._key, { height: h }) : updObject(sel._key, { height: h });
                  }}
                />
              </Stack>

              {selected.kind === "object" && (
                <Button color="error" startIcon={<DeleteIcon />} onClick={() => deleteObject(sel._key)}>
                  이 오브젝트 삭제
                </Button>
              )}
            </Stack>
          )}
        </Paper>
      </Box>
    </Box>
  );
}

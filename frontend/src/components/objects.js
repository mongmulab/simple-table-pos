// 배경 오브젝트 정의 (PRD 21.5 layout_objects)

export const OBJECT_TYPES = [
  { type: "ENTRANCE", label: "입구" },
  { type: "KITCHEN", label: "주방" },
  { type: "COUNTER", label: "카운터" },
  { type: "TOILET", label: "화장실" },
  { type: "WALL", label: "벽" },
  { type: "TEXT", label: "글자" },
];

export function objectLabel(type) {
  return OBJECT_TYPES.find((o) => o.type === type)?.label || type;
}

// 오브젝트 종류별 표시 스타일
export const OBJECT_STYLES = {
  ENTRANCE: { bg: "#dbeafe", color: "#1e40af", border: "2px solid #93c5fd" },
  KITCHEN: { bg: "#fef3c7", color: "#92400e", border: "2px solid #fcd34d" },
  COUNTER: { bg: "#dcfce7", color: "#166534", border: "2px solid #86efac" },
  TOILET: { bg: "#ede9fe", color: "#5b21b6", border: "2px solid #c4b5fd" },
  WALL: { bg: "#475569", color: "#475569", border: "2px solid #334155" },
  TEXT: { bg: "transparent", color: "#1f2733", border: "2px dashed #cbd5e1" },
};

// 새 오브젝트 기본 크기
export function defaultObject(type) {
  const base = { object_type: type, x: 60, y: 60, rotation: 0, z_index: 0, is_visible: 1, label: "" };
  if (type === "WALL") return { ...base, width: 220, height: 16 };
  if (type === "TEXT") return { ...base, width: 160, height: 50, label: "메모" };
  return { ...base, width: 160, height: 80 };
}

// 테이블 상태 → 색상/라벨 (PRD 9.4)
import { STATUS_COLORS } from "../theme.js";

export function tableColor(t) {
  // t: { status, is_high }
  if (t.status === "EMPTY") return STATUS_COLORS.EMPTY;
  if (t.status === "WAIT_PAY") return STATUS_COLORS.WAIT_PAY;
  if (t.status === "CANCELED") return STATUS_COLORS.CANCELED;
  if (t.status === "PAID") return STATUS_COLORS.PAID;
  if (t.status === "OPEN") return t.is_high ? STATUS_COLORS.HIGH : STATUS_COLORS.OPEN;
  return STATUS_COLORS.EMPTY;
}

export function statusLabel(t) {
  switch (t.status) {
    case "EMPTY":
      return "빈자리";
    case "OPEN":
      return "주문중";
    case "WAIT_PAY":
      return "계산대기";
    case "PAID":
      return "결제완료";
    case "CANCELED":
      return "취소";
    default:
      return t.status;
  }
}

// 경과 시간 (분)
export function elapsedMin(opened_at) {
  if (!opened_at) return null;
  const t = new Date(opened_at.replace(" ", "T"));
  const diff = Math.floor((Date.now() - t.getTime()) / 60000);
  return diff >= 0 ? diff : 0;
}

export function elapsedText(opened_at) {
  const m = elapsedMin(opened_at);
  if (m == null) return "";
  if (m < 60) return `${m}분 경과`;
  const h = Math.floor(m / 60);
  return `${h}시간 ${m % 60}분 경과`;
}

export function startTimeText(opened_at) {
  if (!opened_at) return "";
  const d = new Date(opened_at.replace(" ", "T"));
  const pad = (n) => String(n).padStart(2, "0");
  return `${pad(d.getHours())}:${pad(d.getMinutes())} 시작`;
}

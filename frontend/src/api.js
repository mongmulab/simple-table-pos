// API 클라이언트 — 개발 시 Vite 프록시(/api → :8000), 배포 시 동일 출처.

const TOKEN_KEY = "pos_admin_token";

// 관리자 토큰은 탭을 닫으면 사라지는 sessionStorage 에 둔다.
// 여럿이 쓰는 태블릿에 로그인 상태가 남지 않게 하려는 것이다.
export function getToken() {
  return sessionStorage.getItem(TOKEN_KEY) || "";
}
export function setToken(t) {
  if (t) sessionStorage.setItem(TOKEN_KEY, t);
  else sessionStorage.removeItem(TOKEN_KEY);
}
export function isAdmin() {
  return !!getToken();
}

async function request(method, path, body) {
  const headers = { "Content-Type": "application/json" };
  const token = getToken();
  if (token) headers["X-Admin-Token"] = token;

  const res = await fetch(path, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (res.status === 401) {
    setToken("");
  }
  if (!res.ok) {
    let detail = `오류 (${res.status})`;
    try {
      const data = await res.json();
      detail = data.detail || detail;
    } catch (_) {}
    throw new Error(detail);
  }
  if (res.status === 204) return null;
  const ct = res.headers.get("content-type") || "";
  if (ct.includes("application/json")) return res.json();
  return res;
}

export const api = {
  get: (p) => request("GET", p),
  post: (p, b) => request("POST", p, b),
  put: (p, b) => request("PUT", p, b),
  del: (p, b) => request("DELETE", p, b),
};

// 엑셀 등 파일 내려받기. 관리자 토큰을 헤더로 보내야 하므로 새 창으로 열지 않는다.
export async function downloadFile(path, fallbackName) {
  const res = await request("GET", path);
  const blob = await res.blob();
  const cd = res.headers.get("content-disposition") || "";
  const m = /filename="?([^";]+)"?/.exec(cd);
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = (m && m[1]) || fallbackName;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

// 이 기기 시각 기준 날짜(YYYY-MM-DD).
// toISOString() 은 UTC 날짜를 주므로 한국에서는 오전 9시 전에 어제 날짜가 나온다.
export function localDate(d = new Date()) {
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

// 천 단위 콤마
export function won(n) {
  return (n || 0).toLocaleString("ko-KR") + "원";
}
export function comma(n) {
  return (n || 0).toLocaleString("ko-KR");
}

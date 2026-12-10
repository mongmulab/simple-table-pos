import { createTheme } from "@mui/material/styles";

// 테이블 상태 색상 (PRD 9.4) — 컴포넌트에서 theme.palette.status 로 접근
export const STATUS_COLORS = {
  EMPTY: "#9aa3af",
  OPEN: "#2563eb",
  HIGH: "#16a34a",
  WAIT_PAY: "#ea8a0c",
  PAID: "#4b5563",
  CANCELED: "#dc2626",
};

// 고령 사용자 친화 Material 테마 — 큰 글자 / 큰 버튼 / 고대비 / 단순
const theme = createTheme({
  palette: {
    mode: "light",
    primary: { main: "#2563eb", dark: "#1d4ed8" },
    secondary: { main: "#16a34a" },
    success: { main: "#16a34a" },
    warning: { main: "#ea8a0c" },
    error: { main: "#dc2626" },
    background: { default: "#eef1f6", paper: "#ffffff" },
    text: { primary: "#1f2733", secondary: "#5b6573" },
    status: STATUS_COLORS,
  },
  shape: { borderRadius: 12 },
  typography: {
    fontFamily: '"Malgun Gothic", "맑은 고딕", system-ui, sans-serif',
    fontSize: 16,
    htmlFontSize: 16,
    h4: { fontWeight: 800 },
    h5: { fontWeight: 800 },
    h6: { fontWeight: 800 },
    button: { fontWeight: 700, fontSize: "1.05rem", textTransform: "none" },
    body1: { fontSize: "1.05rem" },
  },
  components: {
    MuiButton: {
      defaultProps: { variant: "contained", disableElevation: true },
      styleOverrides: {
        root: { minHeight: 56, borderRadius: 12, paddingInline: 20 },
        sizeLarge: { minHeight: 68, fontSize: "1.2rem" },
        sizeSmall: { minHeight: 44 },
      },
    },
    MuiToggleButton: {
      styleOverrides: {
        root: { minHeight: 52, textTransform: "none", fontSize: "1.05rem", fontWeight: 700 },
      },
    },
    MuiOutlinedInput: {
      styleOverrides: { input: { fontSize: "1.05rem", paddingTop: 14, paddingBottom: 14 } },
    },
    MuiInputLabel: { styleOverrides: { root: { fontSize: "1.05rem" } } },
    MuiTab: {
      styleOverrides: { root: { fontSize: "1.05rem", fontWeight: 700, minHeight: 56, textTransform: "none" } },
    },
    MuiTableCell: {
      styleOverrides: {
        root: { fontSize: "1rem", padding: "12px 14px" },
        head: { fontWeight: 800, backgroundColor: "#eef2f8" },
      },
    },
    MuiCard: { defaultProps: { elevation: 2 }, styleOverrides: { root: { borderRadius: 16 } } },
    MuiPaper: { styleOverrides: { rounded: { borderRadius: 16 } } },
    MuiChip: { styleOverrides: { root: { fontSize: "0.95rem", fontWeight: 700, height: 30 } } },
    MuiDialog: { styleOverrides: { paper: { borderRadius: 18 } } },
  },
});

export default theme;

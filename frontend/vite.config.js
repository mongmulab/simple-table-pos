import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// 개발 중에는 8000번 FastAPI 로 /api 요청을 프록시한다.
export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    port: 5173,
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: "dist",
  },
});

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// /api болон /media хүсэлтүүдийг Django (8000) руу дамжуулна
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://127.0.0.1:8000",
      "/media": "http://127.0.0.1:8000",
    },
  },
});

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// /api, /media, /ws хүсэлтүүдийг Django (8000) руу дамжуулна
// build үед Django-гийн STATIC_URL (/static/) дор байрлана.
// dev server дээр / хэвээр тул npm run dev өмнөх шигээ ажиллана.
export default defineConfig(({ command }) => ({
  base: command === "build" ? "/static/" : "/",
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://127.0.0.1:8000",
      "/media": "http://127.0.0.1:8000",
      "/ws": { target: "ws://127.0.0.1:8000", ws: true },
    },
  },
}));

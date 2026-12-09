import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

<<<<<<< HEAD
// /api, /media, /ws хүсэлтүүдийг Django (8000) руу дамжуулна
=======
// /api болон /media хүсэлтүүдийг Django (8000) руу дамжуулна
>>>>>>> d937215b7c3a928e47dd133288b053383aabd62b
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://127.0.0.1:8000",
      "/media": "http://127.0.0.1:8000",
<<<<<<< HEAD
      "/ws": { target: "ws://127.0.0.1:8000", ws: true },
=======
>>>>>>> d937215b7c3a928e47dd133288b053383aabd62b
    },
  },
});

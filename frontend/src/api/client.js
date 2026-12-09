import axios from "axios";
import * as mock from "./mock";

// .env дотор VITE_MOCK=true бол backend-гүйгээр mock.js-ийн хуурамч өгөгдлөөр ажиллана
export const MOCK = import.meta.env.VITE_MOCK === "true";

const api = axios.create({ baseURL: "/api" });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) config.headers.Authorization = `Token ${token}`;
  return config;
});

const realAuthApi = {
  register: (data) => api.post("/auth/register/", data),
  verify: (data) => api.post("/auth/verify/", data),
  resend: (data) => api.post("/auth/resend/", data),
  login: (data) => api.post("/auth/login/", data),
  me: () => api.get("/auth/me/"),
};

const realSongsApi = {
  search: (q, category) => api.get("/songs/search/", { params: { q, category } }),
  stats: () => api.get("/songs/stats/"),
};

const realSoloApi = {
  start: (settings) => api.post("/game/play/start/", settings),
  get: (id) => api.get(`/game/play/${id}/`),
  guess: (id, songId) => api.post(`/game/play/${id}/guess/`, { song_id: songId }),
  skip: (id) => api.post(`/game/play/${id}/guess/`, { skip: true }),
  audioUrl: (id) => `/api/game/play/${id}/audio/`,
  leaderboard: (params) => api.get("/game/leaderboard/", { params }),
};

const realGameApi = {
  listRooms: () => api.get("/game/rooms/"),
  createRoom: (data) => api.post("/game/rooms/", data),
  getRoom: (code) => api.get(`/game/rooms/${code}/`),
  joinRoom: (code) => api.post(`/game/rooms/${code}/join/`),
};

export const authApi = MOCK ? mock.authApi : realAuthApi;
export const songsApi = MOCK ? mock.songsApi : realSongsApi;
export const soloApi = MOCK ? mock.soloApi : realSoloApi;
export const gameApi = MOCK ? mock.gameApi : realGameApi;

export default api;

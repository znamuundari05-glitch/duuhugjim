const BASE = "/api";

async function request(path, options = {}) {
  const res = await fetch(BASE + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || "Алдаа гарлаа");
  return data;
}

export const api = {
  categories: () => request("/categories/"),
  startGame: (player_name, category) =>
    request("/games/", {
      method: "POST",
      body: JSON.stringify({ player_name, category }),
    }),
  round: (id) => request(`/games/${id}/round/`),
  answer: (id, option_id) =>
    request(`/games/${id}/answer/`, {
      method: "POST",
      body: JSON.stringify({ option_id }),
    }),
  leaderboard: (category) =>
    request(`/leaderboard/${category ? `?category=${category}` : ""}`),
};

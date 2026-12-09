/** Тоглогчийн өөрийн статистик (browser-т хадгална): цуваа, өнөөдрийн оноо. */
const KEY = "ayalguu.stats";
const today = () => new Date().toLocaleDateString("en-CA");

const EMPTY = { streak: 0, best: 0, played: 0, won: 0, date: today(), todayPoints: 0, counted: [] };

export function loadStats() {
  let saved = {};
  try {
    saved = JSON.parse(localStorage.getItem(KEY) || "{}");
  } catch {
    /* хоосон */
  }
  const stats = { ...EMPTY, ...saved };
  if (stats.date !== today()) {
    stats.date = today();
    stats.todayPoints = 0;
  }
  return stats;
}

/** Дууссан session-ийг нэг л удаа тооцно. */
export function recordResult(session) {
  const stats = loadStats();
  if (stats.counted.includes(session.id)) return stats;
  stats.counted = [session.id, ...stats.counted].slice(0, 50);
  stats.played += 1;
  if (session.status === "won") {
    stats.won += 1;
    stats.streak += 1;
    stats.best = Math.max(stats.best, stats.streak);
    stats.todayPoints += session.points;
  } else {
    stats.streak = 0;
  }
  localStorage.setItem(KEY, JSON.stringify(stats));
  return stats;
}

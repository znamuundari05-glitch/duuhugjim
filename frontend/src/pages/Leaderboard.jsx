import { useEffect, useState } from "react";
<<<<<<< HEAD
import { soloApi } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { DIFFICULTIES } from "../lib/constants";

const PERIODS = [
  { key: "today", label: "Өнөөдөр" },
  { key: "week", label: "7 хоног" },
  { key: "all", label: "Бүх цаг" },
];
const MEDALS = ["🥇", "🥈", "🥉"];

export default function Leaderboard() {
  const { user } = useAuth();
  const [period, setPeriod] = useState("week");
  const [difficulty, setDifficulty] = useState("");
  const [rows, setRows] = useState(null);

  useEffect(() => {
    setRows(null);
    soloApi
      .leaderboard({ period, ...(difficulty && { difficulty }) })
      .then((res) => setRows(res.data))
      .catch(() => setRows([]));
  }, [period, difficulty]);

  return (
    <div className="leaderboard">
      <div className="lb-head">
        <div>
          <p className="eyebrow">Тэргүүлэгчид</p>
          <h1>Шилдгүүд</h1>
        </div>
        <div className="lb-filters">
          <div className="segmented">
            {PERIODS.map((p) => (
              <button key={p.key} className={period === p.key ? "on" : ""} onClick={() => setPeriod(p.key)}>
                {p.label}
              </button>
            ))}
          </div>
          <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
            <option value="">Бүх түвшин</option>
            {DIFFICULTIES.map((d) => (
              <option key={d.key} value={d.key}>{d.label}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="panel table-wrap">
        {rows === null ? (
          <p className="muted center">Ачаалж байна...</p>
        ) : rows.length === 0 ? (
          <p className="muted center">Энэ хугацаанд тоглосон хүн алга. Анхных нь болоорой! 🎧</p>
        ) : (
          <table className="lb-table">
            <thead>
              <tr>
                <th>#</th>
                <th>Тоглогч</th>
                <th className="num">Таасан</th>
                <th className="num">Амжилт</th>
                <th className="num">Оноо</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r, i) => (
                <tr key={r.username} className={user?.username === r.username ? "me" : ""}>
                  <td className="rank">{MEDALS[i] || i + 1}</td>
                  <td>
                    <span className="avatar">{r.username[0].toUpperCase()}</span>
                    {r.username}
                  </td>
                  <td className="num">{r.wins}/{r.games}</td>
                  <td className="num">{Math.round((r.wins / r.games) * 100)}%</td>
                  <td className="num score">{r.score.toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
=======
import { api } from "../api.js";

export default function Leaderboard() {
  const [categories, setCategories] = useState([]);
  const [category, setCategory] = useState("");
  const [rows, setRows] = useState([]);

  useEffect(() => {
    api.categories().then(setCategories).catch(() => {});
  }, []);

  useEffect(() => {
    api.leaderboard(category).then(setRows).catch(() => setRows([]));
  }, [category]);

  return (
    <div className="leaderboard">
      <h1>🏆 Шилдэг тоглогчид</h1>
      <select value={category} onChange={(e) => setCategory(e.target.value)}>
        <option value="">Бүх ангилал</option>
        {categories.map((c) => (
          <option key={c.id} value={c.slug}>{c.name}</option>
        ))}
      </select>

      <table>
        <thead>
          <tr><th>#</th><th>Тоглогч</th><th>Ангилал</th><th>Оноо</th></tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={r.id}>
              <td>{i + 1}</td>
              <td>{r.player_name}</td>
              <td>{r.category || "Холимог"}</td>
              <td>{r.score}</td>
            </tr>
          ))}
          {rows.length === 0 && (
            <tr><td colSpan={4} className="muted">Одоогоор тоглосон хүн алга</td></tr>
          )}
        </tbody>
      </table>
>>>>>>> d937215b7c3a928e47dd133288b053383aabd62b
    </div>
  );
}

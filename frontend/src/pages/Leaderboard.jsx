import { useEffect, useState } from "react";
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
    </div>
  );
}

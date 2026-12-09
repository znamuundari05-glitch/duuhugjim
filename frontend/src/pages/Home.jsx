import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api.js";

export default function Home() {
  const [categories, setCategories] = useState([]);
  const [name, setName] = useState(localStorage.getItem("playerName") || "");
  const [error, setError] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    api.categories().then(setCategories).catch((e) => setError(e.message));
  }, []);

  async function start(categorySlug) {
    if (!name.trim()) {
      setError("Нэрээ оруулна уу");
      return;
    }
    localStorage.setItem("playerName", name.trim());
    try {
      const game = await api.startGame(name.trim(), categorySlug);
      navigate(`/game/${game.id}`);
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="home">
      <h1>Дууг таагаад оноо цуглуул!</h1>
      <p className="muted">Дууны хэсгийг сонсоод зөв нэрийг нь аль болох хурдан сонго.</p>

      <input
        className="name-input"
        placeholder="Таны нэр"
        value={name}
        maxLength={50}
        onChange={(e) => setName(e.target.value)}
      />
      {error && <p className="error">{error}</p>}

      <div className="categories">
        <button className="category-card all" onClick={() => start("")}>
          <h3>🎲 Бүх дуу</h3>
          <span>Холимог</span>
        </button>
        {categories.map((c) => (
          <button key={c.id} className="category-card" onClick={() => start(c.slug)}>
            {c.cover && <img src={c.cover} alt="" />}
            <h3>{c.name}</h3>
            <span>{c.song_count} дуу</span>
          </button>
        ))}
      </div>
    </div>
  );
}

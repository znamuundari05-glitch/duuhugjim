<<<<<<< HEAD
import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { MOCK, soloApi } from "../api/client";
import GameBoard, { BoardSkeleton } from "../components/GameBoard";
import { CalendarIcon, TargetIcon, UsersIcon } from "../components/Icons";
import { DIFFICULTIES, isCategory, loadRecent, loadSettings, saveSettings } from "../lib/constants";
import { loadStats, recordResult } from "../lib/stats";

const CURRENT_KEY = "ayalguu.current";

export default function Home() {
  const [settings, setSettings] = useState(loadSettings);
  const [params, setParams] = useSearchParams();
  const [sessionId, setSessionId] = useState(() => sessionStorage.getItem(CURRENT_KEY));
  const [stats, setStats] = useState(loadStats);
  const [starting, setStarting] = useState(false);
  const [fresh, setFresh] = useState(null); // start-аас ирсэн шинэ тоглоом (дахин татахгүйн тулд)
  const [error, setError] = useState("");
  const booted = useRef(false);

  // Ангиллыг navbar-аас URL-ээр (?cat=mongol) дамжуулна
  const urlCat = params.get("cat");
  const category = isCategory(urlCat) ? urlCat : settings.category;
  const prevCat = useRef(settings.category);

  const startNew = useCallback(async (s) => {
    setStarting(true);
    setError("");
    try {
      const res = await soloApi.start({ ...s, exclude: loadRecent() });
      sessionStorage.setItem(CURRENT_KEY, res.data.id);
      setFresh(res.data);
      setSessionId(res.data.id);
    } catch (err) {
      sessionStorage.removeItem(CURRENT_KEY);
      setSessionId(null);
      setError(err.response?.data?.detail || "Сервэртэй холбогдож чадсангүй");
    } finally {
      setStarting(false);
    }
  }, []);

  // URL-д ангилал байхгүй бол сүүлд сонгосныг нь бичнэ (navbar идэвхтэйг нь тодруулна)
  useEffect(() => {
    if (!isCategory(urlCat)) setParams({ cat: category }, { replace: true });
  }, [urlCat, category, setParams]);

  // Анх ороход шууд тоглоом бэлдэнэ
  useEffect(() => {
    if (booted.current) return;
    booted.current = true;
    if (!sessionId) startNew({ ...settings, category });
  }, [sessionId, settings, category, startNew]);

  // Ангилал солигдвол хадгалаад шинэ дуу татна
  useEffect(() => {
    if (prevCat.current === category) return;
    prevCat.current = category;
    const next = { ...loadSettings(), category };
    setSettings(next);
    saveSettings(next);
    startNew(next);
  }, [category, startNew]);

  const update = (patch) => {
    const next = { ...settings, category, ...patch };
    setSettings(next);
    saveSettings(next);
    startNew(next);
  };

  // Түвшний өнгөөр дээд гэрлийг будна
  useEffect(() => {
    const root = document.documentElement.style;
    root.setProperty("--stage-tint", `var(--color-tier-${settings.difficulty})`);
    return () => root.removeProperty("--stage-tint");
  }, [settings.difficulty]);

  const handleMissing = useCallback(() => startNew(loadSettings()), [startNew]);
  const handleFinish = useCallback((session) => setStats(recordResult(session)), []);
  const handleNext = useCallback(() => startNew(loadSettings()), [startNew]);

  const winRate = stats.played ? Math.round((stats.won / stats.played) * 100) : 0;

  return (
    <div className="home">
      <section className="game-stack">
        <div className="stage-in tier-tabs" role="tablist" style={{ "--i": 0 }}>
          {DIFFICULTIES.map((d) => {
            const on = settings.difficulty === d.key;
            return (
              <button
                key={d.key}
                role="tab"
                aria-selected={on}
                className={`tier ${on ? "on" : ""}`}
                style={{ "--c": `var(--color-tier-${d.key})` }}
                onClick={() => !on && update({ difficulty: d.key })}
                title={d.desc}
              >
                <span className="tier-label">{d.label}</span>
                <span className="tier-mult num">{d.mult}</span>
              </button>
            );
          })}
        </div>

        {/* Тохиргоо зүүн талд, миний статистик баруун талд — нэг мөрөнд */}
        <div className="stage-in settings-row" style={{ "--i": 1 }}>
          <div className="setting">
            <span className="section-label">Дуунууд</span>
            <div className="segmented">
              <button className={!settings.popular_only ? "on" : ""} onClick={() => settings.popular_only && update({ popular_only: false })}>
                Бүх дуу
              </button>
              <button className={settings.popular_only ? "on" : ""} onClick={() => !settings.popular_only && update({ popular_only: true })}>
                Алдартай
              </button>
            </div>
          </div>
          <div className="setting">
            <span className="section-label">Хаанаас эхлэх</span>
            <div className="segmented">
              <button className={settings.from_start ? "on" : ""} onClick={() => !settings.from_start && update({ from_start: true })}>
                Эхнээс нь
              </button>
              <button className={!settings.from_start ? "on" : ""} onClick={() => settings.from_start && update({ from_start: false })}>
                Санамсаргүй
              </button>
            </div>
          </div>
          <div className="stat-tile">
            <span className="stat-icon cal"><CalendarIcon /></span>
            <div><span className="stat-label">Өнөөдрийн оноо</span><span className="stat-value num">{stats.todayPoints.toLocaleString()}</span></div>
          </div>
          <div className="stat-tile">
            <span className="stat-icon target"><TargetIcon /></span>
            <div><span className="stat-label">Таасан</span><span className="stat-value num">{stats.won}<small>/{stats.played} · {winRate}%</small></span></div>
          </div>
        </div>

        <div className="panel board-panel">
          {error ? (
            <BoardSkeleton>
              <p className="error">{error}</p>
              <button className="btn gold" onClick={() => startNew({ ...settings, category })} disabled={starting}>
                Дахин оролдох
              </button>
            </BoardSkeleton>
          ) : sessionId ? (
            <GameBoard
              sessionId={sessionId}
              initialSession={fresh}
              switching={starting}
              onNext={handleNext}
              onMissing={handleMissing}
              onFinish={handleFinish}
              busyNext={starting}
            />
          ) : (
            <BoardSkeleton />
          )}
        </div>

        {!MOCK && (
          <Link to="/lobby" className="stage-in friends-cta" style={{ "--i": 7 }}>
            <UsersIcon /> Найзуудтайгаа тоглох
          </Link>
        )}
      </section>
=======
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
>>>>>>> d937215b7c3a928e47dd133288b053383aabd62b
    </div>
  );
}

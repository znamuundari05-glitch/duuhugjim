import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api.js";

export default function Game() {
  const { id } = useParams();
  const [round, setRound] = useState(null);
  const [result, setResult] = useState(null);
  const [timeLeft, setTimeLeft] = useState(0);
  const [started, setStarted] = useState(false);
  const [error, setError] = useState("");
  const audioRef = useRef(null);

  const loadRound = useCallback(async () => {
    setResult(null);
    try {
      const data = await api.round(id);
      setRound(data);
      setTimeLeft(data.seconds || 0);
    } catch (e) {
      setError(e.message);
    }
  }, [id]);

  useEffect(() => {
    loadRound();
  }, [loadRound]);

  // Шинэ round эхлэхэд дууг тоглуулна
  useEffect(() => {
    const audio = audioRef.current;
    if (!started || !round || round.finished || !audio) return;
    audio.src = round.audio_url;
    audio.currentTime = round.start_time;
    audio.play().catch(() => {});
    return () => audio.pause();
  }, [round, started]);

  const submit = useCallback(
    async (optionId) => {
      if (result) return;
      audioRef.current?.pause();
      try {
        setResult({ ...(await api.answer(id, optionId)), chosen: optionId });
      } catch (e) {
        setError(e.message);
      }
    },
    [id, result]
  );

  // Тоолуур
  useEffect(() => {
    if (!started || !round || round.finished || result) return;
    if (timeLeft <= 0) {
      submit(null);
      return;
    }
    const t = setTimeout(() => setTimeLeft((s) => s - 1), 1000);
    return () => clearTimeout(t);
  }, [timeLeft, started, round, result, submit]);

  if (error) return <p className="error">{error}</p>;
  if (!round) return <p>Ачааллаж байна...</p>;

  if (round.finished) {
    return (
      <div className="game-over">
        <h1>Тоглоом дууслаа!</h1>
        <p className="big-score">{round.score} оноо</p>
        <div className="actions">
          <Link to="/" className="btn">Дахин тоглох</Link>
          <Link to="/leaderboard" className="btn secondary">Шилдэгүүд</Link>
        </div>
      </div>
    );
  }

  if (!started) {
    // Браузер хэрэглэгчийн товшилтгүйгээр дуу тоглуулахыг зөвшөөрдөггүй
    return (
      <div className="game-start">
        <h2>{round.total_rounds} дуу таана. Бэлэн үү?</h2>
        <button className="btn" onClick={() => setStarted(true)}>▶ Эхлэх</button>
      </div>
    );
  }

  function optionClass(opt) {
    if (!result) return "option";
    if (opt.id === result.answer.id) return "option correct";
    if (opt.id === result.chosen) return "option wrong";
    return "option";
  }

  return (
    <div className="game">
      <audio ref={audioRef} />
      <div className="game-top">
        <span>Дуу {round.round}/{round.total_rounds}</span>
        <span className="timer">⏱ {timeLeft}</span>
        <span>Оноо: {result ? result.score : round.score}</span>
      </div>
      <div className="progress">
        <div style={{ width: `${(timeLeft / round.seconds) * 100}%` }} />
      </div>

      <div className="equalizer">🎧</div>

      <div className="options">
        {round.options.map((opt) => (
          <button
            key={opt.id}
            className={optionClass(opt)}
            disabled={!!result}
            onClick={() => submit(opt.id)}
          >
            <strong>{opt.title}</strong>
            <span>{opt.artist}</span>
          </button>
        ))}
      </div>

      {result && (
        <div className="result">
          <p className={result.correct ? "ok" : "bad"}>
            {result.correct ? `Зөв! +${result.points}` : "Буруу!"}
          </p>
          <p className="muted">
            {result.answer.artist} — {result.answer.title}
          </p>
          <button className="btn" onClick={loadRound}>
            {result.finished ? "Үр дүн харах" : "Дараагийн дуу →"}
          </button>
        </div>
      )}
    </div>
  );
}

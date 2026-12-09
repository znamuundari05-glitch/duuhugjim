import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { soloApi } from "../api/client";
import { useAuth } from "../context/AuthContext";
import useClipPlayer from "../hooks/useClipPlayer";
import { levelEffect, playbackRate, pushRecent } from "../lib/constants";
import AttemptList from "./AttemptList";
import ClipProgress from "./ClipProgress";
import { PauseIcon, PlayIcon, SkipIcon } from "./Icons";
import SongSearch from "./SongSearch";
import Waveform from "./Waveform";

const round1 = (n) => Number(n.toFixed(1));

/**
 * Шинэ дуу руу шилжихэд самбарыг дахин үүсгэхгүй — хуучин нь харагдсаар байж,
 * шинэ дуу ачаалагдах хооронд зөвхөн тоглуулах товч дээр ачаалж буй тэмдэг эргэнэ.
 */
export default function GameBoard({ sessionId, initialSession, switching, onNext, onMissing, onFinish, busyNext }) {
  const { user } = useAuth();
  const [session, setSession] = useState(null);
  const [picked, setPicked] = useState(null);
  const [busy, setBusy] = useState(false);
  const [shake, setShake] = useState(false);

  useEffect(() => {
    setPicked(null);
    if (initialSession?.id === sessionId) {
      setSession(initialSession);
      return;
    }
    let cancelled = false;
    soloApi.get(sessionId).then((res) => !cancelled && setSession(res.data)).catch(() => !cancelled && onMissing());
    return () => {
      cancelled = true;
    };
  }, [sessionId, initialSession, onMissing]);

  useEffect(() => {
    if (session?.answer) {
      pushRecent(session.answer.id);
      onFinish(session);
    }
  }, [session, onFinish]);

  const rate = playbackRate(session?.difficulty);
  const effect = levelEffect(session?.difficulty);
  // Эффект хийх дууны хэсгийн урт: хамгийн урт сонсох хугацааг хурд, удаашруулалтаар тооцно
  const clipSeconds =
    session && effect ? Math.max(...session.durations) * rate * (effect.slow ?? 1) : 0;
  const player = useClipPlayer(
    session ? soloApi.audioUrl(session.id) : null,
    session?.clip_start ?? 0,
    rate,
    effect,
    clipSeconds
  );

  if (!session) return <BoardSkeleton />;

  // Шинэ дуу ачаалж байх үед хуучин самбарыг идэвхгүй болгоно
  const loading = switching || session.id !== sessionId || (!player.ready && !player.error);

  const { durations, history, max_attempts: max } = session;
  const finished = session.status !== "playing";
  const unlocked = finished ? max : history.length + 1;
  const allowed = finished ? durations.at(-1) : durations[unlocked - 1];
  const isLast = unlocked >= max;
  const skipGain = isLast ? 0 : round1(durations[unlocked] - durations[unlocked - 1]);

  const send = async (request) => {
    if (busy) return;
    setBusy(true);
    player.stop();
    try {
      const res = await request();
      const wrong = res.data.status === "playing" && res.data.history.at(-1)?.type === "guess";
      setSession(res.data);
      setPicked(null);
      if (wrong) {
        setShake(true);
        setTimeout(() => setShake(false), 500);
      }
    } finally {
      setBusy(false);
    }
  };

  const submit = (e) => {
    e.preventDefault();
    if (picked) send(() => soloApi.guess(session.id, picked.id));
  };

  // "Шинэ хоолой" горим: долгионы оронд уншиж буй үг нь харагдана
  const voiceMode = (session.lyrics?.length ?? 0) > 0;
  // Уншлага явж байхад мөрүүд дараалан тодорно (хугацаагаар нь тэнцүү хуваана)
  const lyricsCount = session.lyrics?.length ?? 0;
  const lyricsAt =
    lyricsCount === 0 ? 0 : finished || !player.playing ? lyricsCount : Math.ceil((player.position / allowed) * lyricsCount);

  const skip = () => send(() => soloApi.skip(session.id));
  const toggle = () => (player.playing ? player.stop() : player.play(allowed));

  return (
    <div className={`board ${shake ? "shake" : ""} ${finished ? session.status : ""}`}>
      <div className="stage-in board-head" style={{ "--i": 2 }}>
        <div className="board-meta">
          <span className="section-label">Сонссон</span>
          <span className="dots">
            {Array.from({ length: max }, (_, i) => {
              const h = history[i];
              const cls = !h ? (i === history.length && !finished ? "current" : "") : h.type === "skip" ? "skip" : h.correct ? "right" : "wrong";
              return <i key={i} className={cls} />;
            })}
          </span>
        </div>
        <span key={allowed} className="big-seconds num stage-pop">
          {allowed}<small>с</small>
        </span>
      </div>

      {/* Долгион нь аяыг төлөөлдөг — хоолойн горимд оронд нь үг нь гарна */}
      {!voiceMode && (
        <div className="stage-in" style={{ "--i": 3 }}>
          <Waveform
            seed={session.id}
            progress={allowed ? player.position / allowed : 0}
            playing={player.playing}
            loading={loading && !player.error}
          />
        </div>
      )}

      {/* "Шинэ хоолой": уншиж буй үг нь зэрэг гарч ирнэ */}
      {voiceMode && (
        <div className="stage-in lyrics-panel" style={{ "--i": 3 }}>
          <span className="section-label">Дууны үг</span>
          <div className="lyrics-lines">
            {session.lyrics.map((line, i) => (
              <p
                key={`${session.id}-${i}`}
                className={`lyrics-line ${lyricsAt > i ? "lit" : ""}`}
                style={{ "--n": i }}
              >
                {line}
              </p>
            ))}
          </div>
          {!finished && <p className="hint">Сонсох хугацаа уртсах тусам үг нь нэмэгдэнэ</p>}
        </div>
      )}

      {/* Тоглуулах товч болон сонсох хугацааны алхмууд нэг мөрөнд */}
      <div className="stage-in controls-row" style={{ "--i": 4 }}>
        <div className="play-row">
          <button
            type="button"
            className={`play-button ${player.playing ? "playing" : ""}`}
            onClick={toggle}
            disabled={loading}
            aria-label={player.playing ? "Зогсоох" : `${allowed} секунд сонсох`}
          >
            {player.error && !switching ? "!" : loading ? <span className="btn-spinner" /> : player.playing ? <PauseIcon /> : <PlayIcon />}
          </button>
          {player.error && <p className="error small">Аудио ачаалж чадсангүй</p>}
        </div>
        <ClipProgress durations={durations} unlocked={unlocked} finished={finished} />
      </div>

      {finished ? (
        <div className="reveal panel">
          {session.answer.cover && <img className="reveal-cover" src={session.answer.cover} alt="" />}
          <div className="reveal-body">
            <p className="reveal-status">
              {session.status === "won" ? `${history.length}-р оролдлогоор таалаа` : "Энэ удаад таасангүй"}
            </p>
            <h2>{session.answer.title}</h2>
            <p className="dim">
              {session.answer.artist}
              {session.answer.year ? ` · ${session.answer.year}` : ""}
            </p>
            <p className="reveal-points num">+{session.points.toLocaleString()} <small>оноо</small></p>
          </div>
          <button className="btn gold full" onClick={onNext} disabled={busyNext || switching} autoFocus>
            Дараагийн дуу →
          </button>
          {!user && (
            <p className="hint">
              <Link to="/login">Нэвтэрвэл</Link> оноо чинь Шилдгүүд-д бүртгэгдэнэ
            </p>
          )}
        </div>
      ) : (
        <div className="stage-in guess-area" style={{ "--i": 6 }}>
          <AttemptList history={history} />
          <form className="guess-row" onSubmit={submit}>
            <SongSearch picked={picked} onPick={setPicked} disabled={busy || switching} category={session.category} />
            {picked ? (
              <button className="btn gold" disabled={busy || switching}>Илгээх</button>
            ) : (
              <button type="button" className="btn surface" onClick={skip} disabled={busy || switching}>
                <SkipIcon /> {isLast ? "Бууж өгөх" : `Алгасах +${skipGain}с`}
              </button>
            )}
          </form>
          <p className="guess-meta">Эрт таасан нь илүү оноо · Алгасвал илүү урт хэсэг нээгдэнэ</p>
        </div>
      )}
    </div>
  );
}

export function BoardSkeleton({ children }) {
  return (
    <div className="board">
      <div className="board-head">
        <span className="section-label">Сонссон</span>
      </div>
      <Waveform seed="loading" progress={0} loading />
      <div className="board-loading">{children ?? <><span className="btn-spinner" /> Дуу бэлдэж байна...</>}</div>
    </div>
  );
}

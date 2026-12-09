import { useCallback, useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { gameApi } from "../api/client";
import AudioPlayer from "../components/AudioPlayer";
import GuessInput from "../components/GuessInput";
import Scoreboard from "../components/Scoreboard";
import Timer from "../components/Timer";
import { useAuth } from "../context/AuthContext";
import useGameSocket from "../hooks/useGameSocket";

export default function GameRoom() {
  const { code } = useParams();
  const { user } = useAuth();
  const [room, setRoom] = useState(null);
  const [players, setPlayers] = useState([]);
  const [round, setRound] = useState(null);        // round_start-ын өгөгдөл
  const [phase, setPhase] = useState("waiting");   // waiting | playing | round_end | finished
  const [answer, setAnswer] = useState("");
  const [guessed, setGuessed] = useState(false);
  const [feed, setFeed] = useState([]);

  useEffect(() => {
    gameApi.getRoom(code).then((res) => setRoom(res.data));
  }, [code]);

  const addFeed = (msg) => setFeed((f) => [msg, ...f].slice(0, 20));

  const handleMessage = useCallback((msg) => {
    switch (msg.type) {
      case "players":
        setPlayers(msg.players);
        break;
      case "round_start":
        setRound(msg);
        setPhase("playing");
        setGuessed(false);
        setAnswer("");
        break;
      case "guess_result":
        if (msg.correct) {
          setGuessed(true);
          addFeed(`✅ Зөв! +${msg.points} оноо`);
        } else {
          addFeed("❌ Буруу, дахин оролдоно уу");
        }
        break;
      case "correct_guess":
        addFeed(`🎉 ${msg.username} зөв таалаа (+${msg.points})`);
        break;
      case "round_end":
        setPhase("round_end");
        setAnswer(msg.answer);
        break;
      case "game_over":
        setPlayers(msg.players);
        setPhase("finished");
        break;
      case "error":
        addFeed(`⚠️ ${msg.message}`);
        break;
      default:
        break;
    }
  }, []);

  const { connected, send } = useGameSocket(code, handleMessage);
  const isHost = room && user && room.host === user.username;

  const handleTimeEnd = useCallback(() => {
    if (isHost) send({ type: "end_round" });
  }, [isHost, send]);

  return (
    <div className="game-room">
      <div className="game-main card">
        <div className="row space-between">
          <h2>Өрөө: {code}</h2>
          <span className={connected ? "status ok" : "status"}>{connected ? "Холбогдсон" : "Холбогдож байна..."}</span>
        </div>

        {phase === "waiting" && (
          <div className="center">
            <p>Тоглогчдыг хүлээж байна... Найзууддаа <strong>{code}</strong> кодыг илгээгээрэй.</p>
            {isHost && <button className="btn" onClick={() => send({ type: "start_game" })}>Тоглоом эхлүүлэх</button>}
          </div>
        )}

        {(phase === "playing" || phase === "round_end") && round && (
          <>
            <p className="muted">Раунд {round.round} / {round.total_rounds}</p>
            <AudioPlayer src={round.audio_url} clipStart={round.clip_start} playing={phase === "playing"} />
            <div className="vinyl">{phase === "playing" ? "🎶" : "⏸"}</div>
            <Timer seconds={round.seconds} running={phase === "playing"} onEnd={handleTimeEnd} resetKey={round.round} />
            {phase === "playing" && <GuessInput onGuess={(text) => send({ type: "guess", text })} disabled={guessed} />}
            {phase === "round_end" && (
              <div className="center">
                <p>Зөв хариу: <strong>{answer}</strong></p>
                {isHost && <button className="btn" onClick={() => send({ type: "next_round" })}>Дараагийн раунд</button>}
              </div>
            )}
          </>
        )}

        {phase === "finished" && (
          <div className="center">
            <h2>🏁 Тоглоом дууслаа!</h2>
            {players[0] && <p>Ялагч: <strong>{players[0].username}</strong> ({players[0].score} оноо)</p>}
          </div>
        )}

        <ul className="feed">
          {feed.map((f, i) => <li key={i}>{f}</li>)}
        </ul>
      </div>

      <Scoreboard players={players} />
    </div>
  );
}

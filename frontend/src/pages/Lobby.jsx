import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { gameApi } from "../api/client";

export default function Lobby() {
  const navigate = useNavigate();
  const [rooms, setRooms] = useState([]);
  const [code, setCode] = useState("");
  const [settings, setSettings] = useState({ total_rounds: 5, round_seconds: 30 });
  const [error, setError] = useState("");

  const loadRooms = () => gameApi.listRooms().then((res) => setRooms(res.data));

  useEffect(() => {
    loadRooms();
  }, []);

  const createRoom = async () => {
    const res = await gameApi.createRoom(settings);
    navigate(`/room/${res.data.code}`);
  };

  const joinRoom = async (roomCode) => {
    try {
      await gameApi.joinRoom(roomCode);
      navigate(`/room/${roomCode.toUpperCase()}`);
    } catch (err) {
      setError(err.response?.data?.detail || "Өрөө олдсонгүй");
    }
  };

  return (
    <div className="lobby">
      <div className="card">
        <h2>Шинэ өрөө үүсгэх</h2>
        <label>
          Раунд:
          <input type="number" min="1" max="20" value={settings.total_rounds}
            onChange={(e) => setSettings({ ...settings, total_rounds: Number(e.target.value) })} />
        </label>
        <label>
          Секунд / раунд:
          <input type="number" min="10" max="60" value={settings.round_seconds}
            onChange={(e) => setSettings({ ...settings, round_seconds: Number(e.target.value) })} />
        </label>
        <button className="btn" onClick={createRoom}>Үүсгэх</button>
      </div>

      <div className="card">
        <h2>Кодоор нэгдэх</h2>
        {error && <p className="error">{error}</p>}
        <div className="row">
          <input placeholder="ABC123" value={code} onChange={(e) => setCode(e.target.value)} maxLength={6} />
          <button className="btn" onClick={() => joinRoom(code)}>Нэгдэх</button>
        </div>
      </div>

      <div className="card">
        <div className="row space-between">
          <h2>Нээлттэй өрөөнүүд</h2>
          <button className="btn-link" onClick={loadRooms}>Шинэчлэх</button>
        </div>
        {rooms.length === 0 && <p className="muted">Одоогоор өрөө алга.</p>}
        <ul className="room-list">
          {rooms.map((r) => (
            <li key={r.id}>
              <span><strong>{r.code}</strong> · {r.host} · {r.players.length} тоглогч</span>
              <button className="btn" onClick={() => joinRoom(r.code)}>Орох</button>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

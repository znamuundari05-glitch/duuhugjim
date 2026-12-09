export default function Scoreboard({ players, title = "Оноо" }) {
  return (
    <div className="card">
      <h3>{title}</h3>
      <ol className="scoreboard">
        {players.map((p) => (
          <li key={p.username}>
            <span>{p.username}</span>
            <strong>{p.score}</strong>
          </li>
        ))}
      </ol>
    </div>
  );
}

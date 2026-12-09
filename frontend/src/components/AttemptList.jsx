/** Зөвхөн хийсэн таалтуудыг харуулна (алгассан болон хоосон оролдлогыг дээд талын цэгүүд харуулдаг). */
export default function AttemptList({ history }) {
  const guesses = history.filter((h) => h.type === "guess");
  if (guesses.length === 0) return null;
  return (
    <ol className="attempts">
      {guesses.map((h, i) => (
        <li key={i} className={`attempt ${h.correct ? "right" : "wrong"}`}>
          <span className="n">{h.correct ? "✓" : "✗"}</span>
          {h.text}
        </li>
      ))}
    </ol>
  );
}

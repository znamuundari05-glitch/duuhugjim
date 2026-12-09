import { useEffect, useState } from "react";

export default function Timer({ seconds, running, onEnd, resetKey }) {
  const [left, setLeft] = useState(seconds);

  useEffect(() => setLeft(seconds), [seconds, resetKey]);

  useEffect(() => {
    if (!running) return;
    if (left <= 0) {
      onEnd?.();
      return;
    }
    const id = setTimeout(() => setLeft((s) => s - 1), 1000);
    return () => clearTimeout(id);
  }, [left, running, onEnd]);

  return (
    <div className="timer">
      <div className="timer-bar" style={{ width: `${(left / seconds) * 100}%` }} />
      <span>{left}с</span>
    </div>
  );
}

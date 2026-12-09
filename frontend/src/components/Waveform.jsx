import { useMemo } from "react";

const BARS = 56;

/** seed-ээс тогтмол өндөртэй баганууд үүсгэнэ (дуу бүрт өөр хэлбэр). */
function makeBars(seed) {
  let h = 2166136261;
  for (const ch of String(seed)) h = Math.imul(h ^ ch.charCodeAt(0), 16777619);
  const rand = () => {
    h = Math.imul(h ^ (h >>> 15), 2246822507) ^ Math.imul(h ^ (h >>> 13), 3266489909);
    return ((h >>>= 0) % 1000) / 1000;
  };
  return Array.from({ length: BARS }, (_, i) => {
    const env = 0.55 + 0.45 * Math.sin((i / BARS) * Math.PI);
    return Math.max(0.12, env * (0.35 + 0.65 * rand()));
  });
}

/** Сонссон хэсгийг алтан өнгөөр будах waveform. progress — 0..1 */
export default function Waveform({ seed, progress, playing, loading }) {
  const bars = useMemo(() => makeBars(seed), [seed]);
  const played = Math.round(Math.min(1, progress) * BARS);

  return (
    <div className={`waveform ${playing ? "playing" : ""} ${loading ? "loading" : ""}`} aria-hidden="true">
      {bars.map((v, i) => (
        <span
          key={i}
          className={i < played ? "on" : ""}
          style={{ "--h": v, "--i": i }}
        />
      ))}
    </div>
  );
}

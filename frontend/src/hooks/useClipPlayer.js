import { useCallback, useEffect, useRef, useState } from "react";
import { processClip } from "../lib/audioEffects";

/**
 * Дууг blob болгон татаж аваад clipStart-аас эхлүүлж яг duration секунд тоглуулна.
 * position — clipStart-аас хойш хэдэн секунд тоглосон (progress bar-д).
 * effect өгвөл clipStart-аас эхлэх clipSeconds урттай хэсэгт эффект хийж (урвуу, удаашруулах, bass) тоглуулна.
 */
export default function useClipPlayer(src, clipStart = 0, rate = 1, effect = null, clipSeconds = 0) {
  const audioRef = useRef(null);
  const rafRef = useRef(null);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [position, setPosition] = useState(0);

  const stop = useCallback(() => {
    cancelAnimationFrame(rafRef.current);
    audioRef.current?.pause();
    setPlaying(false);
  }, []);

  useEffect(() => {
    if (!src) return;
    let objectUrl;
    let cancelled = false;
    setReady(false);
    setError(false);
    setPosition(0);

    fetch(src)
      .then((res) => {
        if (!res.ok) throw new Error("audio");
        return res.blob();
      })
      .then((blob) => (effect ? processClip(blob, clipStart, clipSeconds, effect) : blob))
      .then((blob) => {
        if (cancelled) return;
        objectUrl = URL.createObjectURL(blob);
        const audio = new Audio(objectUrl);
        audio.preload = "auto";
        audio.addEventListener("canplay", () => setReady(true), { once: true });
        audioRef.current = audio;
      })
      .catch(() => !cancelled && setError(true));

    return () => {
      cancelled = true;
      cancelAnimationFrame(rafRef.current);
      audioRef.current?.pause();
      audioRef.current = null;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [src, clipStart, effect, clipSeconds]);

  // Эффект хийсэн аудио нь зөвхөн тэр хэсэг тул 0 секундээс эхэлнэ
  const startAt = effect ? 0 : clipStart;

  const play = useCallback(
    (duration) => {
      const audio = audioRef.current;
      if (!audio) return;
      cancelAnimationFrame(rafRef.current);
      audio.currentTime = startAt;
      audio.playbackRate = rate;
      audio.play().catch(() => setPlaying(false));
      setPlaying(true);

      const tick = () => {
        // Бодит хугацаагаар хэмжинэ: хурдан тоглуулсан ч яг duration секунд сонсогдоно
        const pos = (audio.currentTime - startAt) / rate;
        if (pos >= duration || audio.ended) {
          audio.pause();
          setPosition(Math.min(pos, duration));
          setPlaying(false);
          return;
        }
        setPosition(Math.max(0, pos));
        rafRef.current = requestAnimationFrame(tick);
      };
      rafRef.current = requestAnimationFrame(tick);
    },
    [startAt, rate]
  );

  return { ready, error, playing, position, play, stop };
}

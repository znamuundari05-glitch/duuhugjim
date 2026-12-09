import { useEffect, useRef } from "react";

/** Дууны хэсгийг clipStart секундээс эхлүүлж тоглуулна. Хяналт харагдахгүй (нэр нь ил гарахгүй). */
export default function AudioPlayer({ src, clipStart = 0, playing }) {
  const audioRef = useRef(null);

  useEffect(() => {
    const audio = audioRef.current;
    if (!audio || !src) return;
    if (playing) {
      audio.currentTime = clipStart;
      audio.play().catch(() => {});
    } else {
      audio.pause();
    }
  }, [src, clipStart, playing]);

  return <audio ref={audioRef} src={src} preload="auto" />;
}

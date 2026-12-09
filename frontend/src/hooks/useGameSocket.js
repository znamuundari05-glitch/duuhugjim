import { useCallback, useEffect, useRef, useState } from "react";

/** Тоглоомын өрөөний WebSocket холболт. onMessage нь сервэрээс ирсэн event бүрийг авна. */
export default function useGameSocket(code, onMessage) {
  const socketRef = useRef(null);
  const handlerRef = useRef(onMessage);
  const [connected, setConnected] = useState(false);

  handlerRef.current = onMessage;

  useEffect(() => {
    const token = localStorage.getItem("token");
    const protocol = window.location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${protocol}://${window.location.host}/ws/game/${code}/?token=${token}`);
    socketRef.current = ws;

    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);
    ws.onmessage = (e) => handlerRef.current?.(JSON.parse(e.data));

    return () => ws.close();
  }, [code]);

  const send = useCallback((data) => {
    if (socketRef.current?.readyState === WebSocket.OPEN) {
      socketRef.current.send(JSON.stringify(data));
    }
  }, []);

  return { connected, send };
}

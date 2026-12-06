import { useEffect, useRef } from "react";

function useQueueSocket(onChange) {
  const latest = useRef(onChange);
  latest.current = onChange;

  useEffect(() => {
    const isLocal =
      window.location.hostname === "localhost" ||
      window.location.hostname === "127.0.0.1";

    const WS_URL = isLocal
      ? `ws://${window.location.host}/ws`
      : "wss://patientflow-api.onrender.com/ws";

    const socket = new WebSocket(WS_URL);
    socket.onmessage = () => latest.current();
    return () => socket.close();
  }, []);
}

export default useQueueSocket;
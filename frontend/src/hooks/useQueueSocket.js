import { useEffect, useRef } from "react";

function useQueueSocket(onChange) {
  const latest = useRef(onChange);
  latest.current = onChange;

  useEffect(() => {
    const socket = new WebSocket(`ws://${window.location.host}/ws`);
    socket.onmessage = () => latest.current();
    return () => socket.close();
  }, []);
}

export default useQueueSocket;
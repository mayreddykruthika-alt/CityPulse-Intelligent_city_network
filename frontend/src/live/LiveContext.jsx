import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import { BACKEND_URL, errorText, getStatus } from "../services/api";

const LiveContext = createContext({ status: null, version: 0 });

/* Keeps the Packet Tracer connection status and tells pages when to reload.
   The WebSocket pushes changes; the timer is a fallback if the socket drops. */
export function LiveProvider({ children }) {
  const [status, setStatus] = useState(null);
  const [version, setVersion] = useState(0);

  const refresh = useCallback(() => {
    getStatus()
      .then((response) => setStatus(response.data))
      .catch(() => setStatus({ state: "backend_offline", detail: "The CityPulse backend is not answering." }));
  }, []);

  useEffect(() => {
    let socket;
    let retry;
    let stopped = false;

    function connect() {
      socket = new WebSocket(`${BACKEND_URL.replace(/^http/, "ws")}/ws`);
      socket.onmessage = (event) => {
        const message = JSON.parse(event.data);
        if (message.integration) setStatus(message.integration);
        setVersion((v) => v + 1);
      };
      socket.onclose = () => {
        if (!stopped) retry = setTimeout(connect, 3000);
      };
    }

    connect();
    refresh();
    const timer = setInterval(() => {
      refresh();
      setVersion((v) => v + 1);
    }, 10000);

    return () => {
      stopped = true;
      clearTimeout(retry);
      clearInterval(timer);
      socket.close();
    };
  }, [refresh]);

  return (
    <LiveContext.Provider value={{ status, version, refresh, bump: () => setVersion((v) => v + 1) }}>
      {children}
    </LiveContext.Provider>
  );
}

export const useLive = () => useContext(LiveContext);

/* Load data now, again whenever the network changes, and when `key` changes. */
export function useApi(request, key = "") {
  const { version } = useLive();
  const [state, setState] = useState({ data: null, error: "" });
  const latest = useRef(request);
  latest.current = request;
  const shownKey = useRef(key);

  useEffect(() => {
    let current = true;
    if (shownKey.current !== key) {
      shownKey.current = key;
      setState({ data: null, error: "" });
    }
    latest.current()
      .then((response) => current && setState({ data: response.data, error: "" }))
      .catch((error) => current && setState((old) => ({ data: old.data, error: errorText(error) })));
    return () => {
      current = false;
    };
  }, [version, key]);

  return state;
}

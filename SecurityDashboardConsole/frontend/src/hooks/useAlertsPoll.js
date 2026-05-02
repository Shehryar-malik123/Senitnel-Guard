import { useState, useEffect, useRef } from 'react';

export default function useAlertsPoll(intervalMs = 5000) {
  const [alerts, setAlerts] = useState([]);
  const lastIdRef = useRef(null);

  useEffect(() => {
    let mounted = true;

    async function fetchAlerts() {
      try {
        const res = await fetch('/api/alerts');
        if (!res.ok) return;
        const data = await res.json();
        if (!mounted) return;
        // If new alert(s) arrived
        if (data.alerts && data.alerts.length) {
          // detect new by comparing lastId
          const latest = data.alerts[0];
          if (lastIdRef.current !== latest.id) {
            lastIdRef.current = latest.id;
            setAlerts(data.alerts);
          }
        } else {
          setAlerts([]);
        }
      } catch (e) {
        console.warn('Failed polling alerts:', e);
      }
    }

    fetchAlerts();
    const timer = setInterval(fetchAlerts, intervalMs);
    return () => { mounted = false; clearInterval(timer); };
  }, [intervalMs]);

  return alerts;
}

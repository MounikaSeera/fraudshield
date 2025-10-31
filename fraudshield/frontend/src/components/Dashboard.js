import React, { useEffect, useState } from "react";

const API_BASE = process.env.REACT_APP_API_BASE || "https://your-backend-url.com";

export default function Dashboard() {
  const [events, setEvents] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [lastResp, setLastResp] = useState(null);

  async function fetchEvents() {
    try {
      const res = await fetch(`${API_BASE}/events`);
      const j = await res.json();
      setEvents(j);
    } catch (e) {
      console.error(e);
    }
  }
  async function fetchAlerts() {
    try {
      const res = await fetch(`${API_BASE}/alerts`);
      const j = await res.json();
      setAlerts(j);
    } catch (e) {
      console.error(e);
    }
  }

  useEffect(() => {
    fetchEvents();
    fetchAlerts();
    const t = setInterval(() => {
      fetchEvents(); fetchAlerts();
    }, 3000);
    return () => clearInterval(t);
  }, []);

  function prettyTime(ts) {
    return new Date(ts * 1000).toLocaleString();
  }

  async function sendTest(eventOverwrite={}) {
    const payload = {
      user_id: "U" + Math.floor(Math.random()*100000),
      searches_per_hour: Math.floor(Math.random()*12),
      days_since_last_booking: Math.floor(Math.random()*100),
      device_changes: Math.floor(Math.random()*4),
      ip_region_mismatch: Math.random() < 0.1 ? 1 : 0,
      avg_booking_value: Math.round(Math.random()*1000),
      chargeback_history: Math.random() < 0.03 ? 1 : 0
    };
    Object.assign(payload, eventOverwrite);
    try {
      const res = await fetch(`${API_BASE}/predict`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(payload)
      });
      const j = await res.json();
      setLastResp(j);
      fetchEvents(); fetchAlerts();
    } catch (e) {
      console.error(e);
    }
  }

  return (
    <div>
      <div style={{display: "flex", gap: 12, marginBottom: 20}}>
        <button onClick={()=>sendTest({searches_per_hour:2})}>Send benign event</button>
        <button onClick={()=>sendTest({searches_per_hour:12, ip_region_mismatch:1})}>Send suspicious event</button>
      </div>

      <div style={{display:"flex", gap: 30}}>
        <div style={{flex:1}}>
          <h2>Recent Events</h2>
          <table border="1" cellPadding="8" style={{width:"100%", textAlign:"left"}}>
            <thead>
              <tr><th>User</th><th>Score</th><th>Decision</th><th>Reason</th><th>Time</th></tr>
            </thead>
            <tbody>
              {events.slice(0,20).map((e,idx)=> (
                <tr key={idx}>
                  <td>{e.user_id}</td>
                  <td>{e.score}</td>
                  <td style={{color: e.decision==="BLOCK" ? "red" : e.decision==="LIMIT" ? "orange" : "green"}}>{e.decision}</td>
                  <td>{e.reason}</td>
                  <td>{prettyTime(e.timestamp)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div style={{width: 420}}>
          <h2>Alerts</h2>
          <div style={{border:"1px solid #ddd", padding:10, height:300, overflow:"auto"}}>
            {alerts.slice(0,20).map((a, i)=> (
              <div key={i} style={{padding:8, borderBottom:"1px solid #eee"}}>
                <b>{a.user_id}</b> — {a.decision} ({a.score})<br/>
                <small>{a.reason}</small><br/>
                <small>{prettyTime(a.timestamp)}</small>
              </div>
            ))}
          </div>

          <h3 style={{marginTop: 12}}>Last API Response</h3>
          <pre style={{background:"#f7f7f7", padding:8}}>{lastResp ? JSON.stringify(lastResp, null, 2) : "No response yet"}</pre>
        </div>
      </div>
    </div>
  );
}

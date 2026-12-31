import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { MapContainer, Polyline, CircleMarker, Tooltip } from "react-leaflet";
import "leaflet/dist/leaflet.css";

function App() {
  const [graph, setGraph] = useState(null);
  const [form, setForm] = useState({ src: "N0_0", dst: "N4_4", objective: "time" });
  const [closed, setClosed] = useState([]);
  const [route, setRoute] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("/graph").then(r => r.json()).then(setGraph).catch(() => setError("Start the backend on port 8000."));
  }, []);
  useEffect(() => {
    let stale = false;
    fetch("/route", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...form, closed_edges: closed }) })
      .then(async r => {
        if (stale) return;
        setError(r.ok ? "" : "No route found.");
        setRoute(r.ok ? await r.json() : null);
      }).catch(() => setError("Start the backend on port 8000."));
    return () => { stale = true; };
  }, [form, closed]);

  if (!graph) return <p>{error || "Loading..."}</p>;
  const at = n => [graph.nodes[n].lat, graph.nodes[n].lon];
  const select = (name, options) => (
    <label> {name} <select value={form[name]} onChange={e => setForm({ ...form, [name]: e.target.value })}>
      {options.map(o => <option key={o}>{o}</option>)}
    </select></label>
  );
  return (
    <>
      <div style={{ padding: 12 }}>
        {select("src", Object.keys(graph.nodes))}
        {select("dst", Object.keys(graph.nodes))}
        {select("objective", ["time", "distance", "money", "eco", "weighted"])}
        <button onClick={() => setClosed([])}>Reopen roads</button>
        <p>{error || (route && `ETA ${route.eta_sec} s, ${route.distance_m} m, ${route.toll_segments} toll segments`)} (click a road to close it)</p>
      </div>
      <MapContainer center={[12.904, 77.504]} zoom={16} style={{ height: "80vh" }}>
        {graph.edges.filter(e => !closed.some(([u, v]) => u === e.u && v === e.v)).map(e => (
          <Polyline key={e.u + e.v} positions={[at(e.u), at(e.v)]}
            pathOptions={{ color: e.toll ? "orange" : "gray", weight: 5 }}
            eventHandlers={{ click: () => setClosed([...closed, [e.u, e.v], [e.v, e.u]]) }} />
        ))}
        {route && <Polyline positions={route.path.map(at)} pathOptions={{ weight: 9, opacity: 0.6 }} interactive={false} />}
        {Object.keys(graph.nodes).map(n => <CircleMarker key={n} center={at(n)} radius={5}><Tooltip>{n}</Tooltip></CircleMarker>)}
      </MapContainer>
    </>
  );
}
createRoot(document.getElementById("root")).render(<App />);

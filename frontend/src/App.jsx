import { useState } from "react";
import { api } from "./api/client.js";

export default function App() {
  const [url, setUrl] = useState("");
  const [links, setLinks] = useState([]); // {code, short_url, clicks}
  const [error, setError] = useState(null);

  async function shorten(e) {
    e.preventDefault();
    setError(null);
    try {
      const r = await api.shorten(url);
      setLinks([{ ...r, clicks: 0 }, ...links]);
      setUrl("");
    } catch (err) {
      setError(err.message);
    }
  }

  async function refreshClicks(code) {
    const s = await api.stats(code);
    setLinks((prev) =>
      prev.map((l) => (l.code === code ? { ...l, clicks: s.clicks } : l))
    );
  }

  return (
    <div style={{ maxWidth: 560, margin: "3rem auto", fontFamily: "sans-serif" }}>
      <h1>urlshort</h1>
      <form onSubmit={shorten} style={{ display: "flex", gap: 8 }}>
        <input
          style={{ flex: 1 }}
          placeholder="https://example.com/very/long/link"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
        />
        <button type="submit">Shorten</button>
      </form>
      {error && <p style={{ color: "crimson" }}>{error}</p>}

      <ul style={{ listStyle: "none", padding: 0 }}>
        {links.map((l) => (
          <li key={l.code} style={{ borderTop: "1px solid #eee", padding: "8px 0" }}>
            <a href={l.short_url} target="_blank" rel="noreferrer">{l.short_url}</a>
            <span style={{ marginLeft: 12, color: "#666" }}>{l.clicks} clicks</span>
            <button onClick={() => refreshClicks(l.code)} style={{ marginLeft: 8 }}>
              refresh
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}

const BASE = "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(BASE + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const msg = await res.text();
    throw new Error(msg || res.statusText);
  }
  return res.json();
}

export const api = {
  shorten: (url) =>
    request("/api/shorten", { method: "POST", body: JSON.stringify({ url }) }),
  stats: (code) => request(`/api/stats/${code}`),
};

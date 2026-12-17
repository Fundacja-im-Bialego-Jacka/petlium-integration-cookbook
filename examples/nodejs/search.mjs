import { createServer } from "node:http";
import { readFile } from "node:fs/promises";

const key = process.env.PETLIUM_API_KEY?.trim();
if (!key) throw new Error("Set PETLIUM_API_KEY on the server");

async function search(q) {
  const url = new URL("/v1/species", process.env.PETLIUM_API_URL || "https://api.petlium.dev");
  url.search = new URLSearchParams({ q, lang: "pl", limit: "5" });
  const response = await fetch(url, {
    headers: { Authorization: `Bearer ${key}` },
    redirect: "error",
    signal: AbortSignal.timeout(10000),
  });
  if (!response.ok) throw new Error(`Petlium HTTP ${response.status}`);
  return response.json();
}

if (process.argv[2] !== "--serve") {
  console.log(JSON.stringify(await search(process.argv[2] ?? "dog"), null, 2));
} else {
  // Local browser demo. Keep the upstream path fixed and never forward client headers.
  const html = await readFile(new URL("../javascript/index.html", import.meta.url));
  createServer(async (req, res) => {
    if (req.method !== "GET" || req.headers.host !== "127.0.0.1:38787") {
      return res.writeHead(403).end();
    }
    const url = new URL(req.url, "http://127.0.0.1:38787");
    if (url.pathname === "/") return res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" }).end(html);
    if (url.pathname !== "/species") return res.writeHead(404).end();
    const q = url.searchParams.get("q")?.trim();
    if (!q || q.length > 100) return res.writeHead(400).end();
    try {
      const page = await search(q);
      res.writeHead(200, { "Content-Type": "application/json" }).end(JSON.stringify(page));
    } catch {
      res.writeHead(502).end();
    }
  }).listen(38787, "127.0.0.1", () => console.log("Open http://127.0.0.1:38787"));
}

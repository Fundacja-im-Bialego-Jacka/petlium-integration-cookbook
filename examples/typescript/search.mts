type Species = { id: string; name: string | null; has_breeds: boolean };
type Page<T> = { data: T[]; next_cursor: string | null };

async function search(q: string): Promise<Page<Species>> {
  const key = process.env.PETLIUM_API_KEY?.trim();
  if (!key) throw new Error("Set PETLIUM_API_KEY");
  const url = new URL("/v1/species", process.env.PETLIUM_API_URL || "https://api.petlium.dev");
  url.search = new URLSearchParams({ q, lang: "pl", limit: "5" }).toString();
  const response = await fetch(url, {
    headers: { Authorization: `Bearer ${key}` },
    redirect: "error",
    signal: AbortSignal.timeout(10_000),
  });
  if (!response.ok) throw new Error(`Petlium HTTP ${response.status}`);
  return await response.json() as Page<Species>;
}

const page = await search(process.argv[2] ?? "dog");
console.log(JSON.stringify(page, null, 2));

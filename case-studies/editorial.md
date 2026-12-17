# Editorial dashboard · comparing life expectancy studies

An editor is preparing a dog reference page. The draft template has space for one lifespan number, but the API returns estimates for several populations. The editor replaces the single number with a table and a source link for each row.

Use species-level observations and join their source keys to the public registry.

```sh
api=${PETLIUM_API_URL:-https://api.petlium.dev}
dog=$(curl -fsS "$api/v1/species?q=dog&lang=en" | jq -er '.data[] | select(.names.en == "Dog") | .id')
studies=$(curl -fsS "$api/v1/life-expectancy?species_id=$dog&scope=species&limit=100")
curl -fsS "$api/v1/license" | jq --argjson studies "$studies" '
  INDEX(.sources[]; .system) as $registry |
  $studies.data[] | {
    population, sex, years_at_birth,
    interval_95: [.ci95_low, .ci95_high],
    references: [.sources[] as $key | {key: $key, credit: $registry[$key].attribution, url: $registry[$key].url}]
  }'
```

The sample includes estimates for different countries and study periods. Display the years at birth, confidence interval and population together. Keep an absent sex breakdown distinct from an explicit `all`. Do not average the rows or use them to predict an individual animal’s remaining years.

For publication, retain every source key, credit and link alongside the displayed values. If a key has no registry match, hold that row for review. A failed refresh should leave the last reviewed version visible with its original date.

**Acceptance check** — Remove one source from a test copy of the registry. Only rows that depend on the missing source should be flagged. Switching the order of the studies should never change the displayed estimates.

[Population fields and sources](../recipes/animal-profiles.md) · [More scenarios](README.md)

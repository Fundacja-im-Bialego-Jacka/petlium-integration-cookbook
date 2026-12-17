# Build an animal color picker

Start with a [species or breed ID](../docs/authentication.md) from the same API deployment. Store each color’s `id` and `category` and display its localized `name`. The available categories are `coat`, `plumage`, `scales`, `pattern` and `morph`.

## Try REST without a key

This example resolves the dog ID by its English name and returns the first page of coat colors in Polish. It requires curl and jq.

```sh
api=${PETLIUM_API_URL:-https://api.petlium.dev}
dog=$(curl -fsS "$api/v1/species?q=dog&lang=en" | jq -er '.data[] | select(.names.en == "Dog") | .id')
curl -fsS "$api/v1/animal-colors?species_id=$dog&category=coat&lang=pl&limit=5"
```

Omit both IDs to browse the global vocabulary. Global results omit source references. For a species or breed, keep the returned `sources` and resolve each `system` against `/v1/license`.

## Decide when to show species colors

- With `breed_id`, check `fallback`. If true, label the choices as species colors.
- Add `strict=true` to show only direct breed records. An empty list means no matching evidence is available. Allow an unknown or custom value.
- Preserve all filters when you send `next_cursor` as `cursor`. Stop when it is null.

A recorded color may be part of a marking. Observations cannot establish breed eligibility.

## Run the Python example

After [partner authentication](../docs/authentication.md), set PETLIUM_BREED_ID to a breed ID. The [example](../examples/animal_colors.py) prints one JSON object per page, including source evidence.

```sh
uv run --locked python -m examples.animal_colors --breed-id "$PETLIUM_BREED_ID" --strict --category coat --lang pl
```

## Use MCP or an SDK

Ask the assistant to call `list_species` for dog, then `list_animal_colors` with that `species_id` and `category="coat"`. Ask for the localized names and sources. For a breed, obtain its ID with `list_breeds` and pass `breed_id` and `strict=true`.

See the [SDK examples](sdks.md) for client setup and method names.

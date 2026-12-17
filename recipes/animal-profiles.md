# Add animal profiles to a registration form

Offer observed eye colors for a breed, look up age bands for the parent species or show population measurements with their sources. The public REST calls work without a key. The examples use `https://api.petlium.dev` by default.

## Start with a real breed ID

The first request finds a breed with an observation. In an application, use the breed selected in the [species and breed picker](species-and-breeds.md).

```sh
api=${PETLIUM_API_URL:-https://api.petlium.dev}
breed=$(curl -fsS "$api/v1/eye-colors?scope=breed&limit=1" | jq -er '.data[0].breed_id')
curl -fsS "$api/v1/eye-colors?breed_id=$breed&lang=pl&limit=5"
curl -fsS "$api/v1/life-stages?breed_id=$breed&scope=species"
```

All seven endpoints accept `species_id`, `breed_id`, `scope`, `lang`, `limit` and `cursor`. A species filter includes its breeds. Use `scope=species` for species rows or `scope=breed` for direct breed observations. If you send both IDs they must belong together. Life stages use the parent species, so requesting breed-only rows will yield an empty page.

| GET path | MCP, Python, Ruby and Rust | TypeScript, Java and PHP | What to display |
| --- | --- | --- | --- |
| `/v1/animal-measurements` | `list_animal_measurements` | `listAnimalMeasurements` | Keep `median_kg` separate from `mean_kg`. Read `code` before displaying `mean_cm`. |
| `/v1/animal-sizes` | `list_animal_sizes` | `listAnimalSizes` | Dog weight bands include `min_kg` and exclude `max_kg_exclusive`. The top band has no upper bound. |
| `/v1/life-expectancy` | `list_life_expectancy` | `listLifeExpectancy` | Show `years_at_birth` with `ci95_low`, `ci95_high`, sex and population. |
| `/v1/life-stages` | `list_life_stages` | `listLifeStages` | Check `scheme` and use completed months from `min_months` up to but excluding `max_months_exclusive`. |
| `/v1/coat-types` | `list_coat_types` | `listCoatTypes` | Keep length, texture and undercoat observations separate. |
| `/v1/eye-colors` | `list_eye_colors` | `listEyeColors` | Store `code`, display localized `name` and preserve population restrictions. |
| `/v1/distinctive-features` | `list_distinctive_features` | `listDistinctiveFeatures` | Distinguish individual descriptors such as scars from observed breed traits. |

Go capitalizes the first letter of each camel-case method, for example `client.ListEyeColors(ctx, filters)`. See [SDK setup](sdks.md) for all seven clients.

## Run the Python example

From the repository root, run the [example](../examples/animal_profiles.py) with the same API origin. It uses the partner key if configured. Each line contains a complete response page.

```sh
uv run --locked python -m examples.animal_profiles eye-colors --breed-id "$breed" --lang pl
uv run --locked python -m examples.animal_profiles animal-sizes --scope species --limit 2 --all-pages
```

Keep filters unchanged while following `next_cursor`. A missing value means unknown. Preserve numeric zero, especially for the first age and weight bands. If `data` is empty, allow manual input. An observation in one study does not define every animal in the breed.

## Use MCP

Ask the assistant to call `list_eye_colors` with `scope="breed"` and `limit=1`, then repeat with the returned `breed_id` and `lang="pl"`. Ask for the population and source keys alongside each name. For attribution, match each string in `sources` to `sources[].system` in `GET /v1/license`.

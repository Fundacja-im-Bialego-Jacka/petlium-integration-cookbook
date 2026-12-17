# Look up blood group terminology by species

Use the species catalog to populate a reference panel or resolve a saved term. Keep patient details and test results in your application. Petlium cannot determine an individual animal’s blood type or transfusion compatibility.

## Try the Python example

Follow [authentication](../docs/authentication.md) and run these commands from the cookbook root using the default API at `https://api.petlium.dev`.

```sh
uv sync --locked
uv run --locked python -m examples.blood_groups --species cat --classification clinical --kind type
uv run --locked python -m examples.blood_groups --species dog --group-id dog-dea-1
uv run --locked python -m examples.blood_groups --species duck --kind research_observation
```

The [example](../examples/blood_groups.py) resolves an exact English name, follows every page and prints JSON. For an ambiguous search, select a species from the candidates and use `--species-id` instead of `--species`. A breed ID or taxon ID will not work.

The first command returns three entries named A, B and AB. The second returns the DEA 1 entry. The third returns a research observation. Display observations separately from selectable types and results.

## Request a catalog with curl

[Find a species](species-and-breeds.md) and set `SPECIES_ID` to the chosen Petlium ID. This example requests a page of clinical terms for that species.

```sh
catalog="${PETLIUM_API_URL:-https://api.petlium.dev}/v1/species/${SPECIES_ID:?Select a species}/blood-groups"
curl --fail-with-body --get "$catalog" \
  --data-urlencode classification=clinical \
  --data-urlencode limit=10
```

| Parameter | How to use it |
| --- | --- |
| `classification` | Choose `clinical` or `research`. Omit to include both. |
| `kind` | Choose `system`, `antigen`, `type` or `research_observation`. |
| `group_id` | Match an exact entry ID within the selected species. |
| `limit`, `cursor` | Use 1–100 entries per page. Pass `next_cursor` with unchanged filters until it is null. |

To resolve a single entry, copy its `id` into `GROUP_ID`. To look up its system, use its non-null `parent_id` instead. Drop the original filters so a type filter cannot hide its parent system.

```sh
curl --fail-with-body --get "$catalog" \
  --data-urlencode "group_id=${GROUP_ID:?Select a catalog entry}"
```

The response keeps the catalog envelope. Read the match from `data[0]` after checking the array length. A missing entry returns an empty array. An unknown species returns HTTP 404. See [request errors](../docs/authentication.md) for retries.

## Interpret the response

- Use the pair `species_id` and entry `id` for storage. Display `name` exactly as supplied. Labels such as `I` and `i` are distinct. Clear dependent selections when the species changes.
- Read `covered`, `coverage`, `completeness` and `note` for the whole catalog. An empty filtered page can still have `covered: true`. For example, requesting only types for a catalog of research observations returns no matches.
- If `covered` is false, inspect `evidence_status`. The API distinguishes `documented` (labels awaiting verification), `not_detected` (a study found none in its sample), `unknown` (insufficient evidence) and `not_applicable` (choose a more specific species). Preserve these distinctions in the UI.
- Keep each entry’s `classification`, `evidence`, `source_url` and `verified_on` with its label. Use `results` only for the corresponding antigen. An empty array supplies no result vocabulary.

## Use MCP

After connecting an assistant through [OAuth](../docs/mcp-oauth.md) or [local stdio](../docs/agents.md), try this request.

> Find Dog with list_species. Use its species_id to list clinical antigens with list_blood_groups. Resolve the first returned id with get_blood_group using the same species_id and that id as group_id. Show the label, source URL, verification date and catalog limitations.

Both tools are read-only. The list tool accepts `species_id`, `classification`, `kind`, `limit` and `cursor`. The detail tool requires `species_id` and `group_id`. Neither accepts `lang`.

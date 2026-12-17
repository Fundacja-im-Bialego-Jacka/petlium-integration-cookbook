# Catalog migration · importing a legacy breed column

A partner is replacing free-text breed names with Petlium IDs. Three source rows read **Labrador**, **Labrador Retriever** and **unknown**. An early import chose the first search result for each row. Reviewers spotted a Field labrador where the source only said Labrador.

Start by inspecting the candidates for one confirmed species.

```sh
api=${PETLIUM_API_URL:-https://api.petlium.dev}
dog=$(curl -fsS "$api/v1/species?q=dog&lang=en" | jq -er '.data[] | select(.names.en == "Dog") | .id')
curl -fsS "$api/v1/species/$dog/breeds?q=labrador&lang=en&limit=2" |
  jq '{candidates: [.data[] | {id, species_id, name, kind, status}], next_cursor}'
```

The deliberately small page shows why the importer must follow `next_cursor` before deciding that a match is unique. Keep the original text and the source row ID alongside each decision.

| Legacy value | Import decision |
| --- | --- |
| Labrador | Queue for review when several candidates are plausible. |
| Labrador Retriever | Propose the unique active exact match after checking the species ID. |
| unknown | Leave the breed ID empty. Unknown ancestry alone does not establish a mixed breed. |

Before saving a reviewed match, read `GET /v1/breeds/{id}` again. If the record has merged, verify the destination within the same species. If it has several replacements, show those choices to the reviewer. Save the mapping by source system and row ID so a retry updates the same record.

**Acceptance check** — Reverse the candidate order and rerun the import twice. The decisions must stay the same and each source row must have at most one saved mapping.

[Cursor handling and replacements](../recipes/pagination.md) · [More scenarios](README.md)

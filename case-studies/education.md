# Education app · when a pet category has no scientific name

A classroom app prints bilingual animal cards. The editor picks **Horse** for one card and **Aquarium fish** for another. Both cards need a common name. The scientific line is optional.

Look for a single primary taxon before requesting a scientific name and its parent.

```sh
api=${PETLIUM_API_URL:-https://api.petlium.dev}
for label in Horse "Aquarium fish"; do
  species=$(curl -fsSG "$api/v1/species" --data-urlencode "q=$label" --data-urlencode "lang=pl" |
    jq -ce --arg wanted "$label" '.data[] | select(.names.en == $wanted)')
  echo "$species" | jq '{id, name}'
  taxon=$(echo "$species" | jq -r '[.taxa[] | select(.is_primary)] | if length == 1 then .[0].id else empty end')
  if [ -n "$taxon" ]; then
    curl -fsS "$api/v1/taxa/$taxon" | jq '{scientific_name, rank, parent: .parent.scientific_name}'
  else
    echo "Leave the scientific line blank"
  fi
done
```

On the seeded catalog, the horse card shows *Equus caballus*. The aquarium fish card keeps its Polish common name and omits the scientific line. Picking a popular fish species would silently narrow the meaning of the category.

Save the domestic species ID and the linked taxon ID in separate fields. If the editor changes the domestic selection, clear the old scientific line immediately. A missing parent ends the breadcrumb.

**Acceptance check** — Select Horse and then Aquarium fish while the horse taxon request is pending. The late response must leave the fish card unchanged.

[Scientific names and parents](../recipes/taxonomy.md) · [More scenarios](README.md)

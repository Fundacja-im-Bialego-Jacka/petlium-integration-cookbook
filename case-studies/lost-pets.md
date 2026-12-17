# Lost and found · matching a cat with an ear notch

A finder reports a cat with a notch in its left ear. A missing-cat notice describes the same feature in Polish. Neither person knows the breed. The rescue team wants a shortlist for a human reviewer.

Use the species identification vocabulary to give both reports a common code. This example fetches two labels for the same feature.

```sh
api=${PETLIUM_API_URL:-https://api.petlium.dev}
cat_id=$(curl -fsS "$api/v1/species?q=cat&lang=en" | jq -er '.data[] | select(.names.en == "Cat") | .id')
for lang in pl en; do
  curl -fsS "$api/v1/distinctive-features?species_id=$cat_id&scope=species&lang=$lang&limit=100" |
    jq -e '.data[] | select(.scheme == "identification" and .code == "ear-notch") | {scheme, code, name}'
done
```

Index the species ID, scheme and code together. Store the side of the notch separately in the rescue database. Keep photos, contact details and the exact location there too. Petlium only receives catalog filters.

The reviewer sees **Shared feature · ear notch**. A missing side on one report leaves the pair open for review. Conflicting sides flag a discrepancy. A feature shared by several animals cannot establish identity.

**Acceptance check** — Create two missing reports with the same code. The finder’s report should bring up both candidates without merging records or contacting either owner. A blank feature field should leave the search usable.

[Individual descriptors and breed traits](../recipes/animal-profiles.md) · [More scenarios](README.md)

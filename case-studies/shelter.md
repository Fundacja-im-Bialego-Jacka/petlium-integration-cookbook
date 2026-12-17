# Shelter intake · a mixed-breed dog

A volunteer is listing a black dog for adoption. The shelter knows the dog is a mix, but the paperwork gives no ancestry. The form must let the volunteer record what they saw without inventing a breed.

The volunteer selects **Mixed breed**. The app asks for coat colors in Polish and checks where the suggestions came from. Compare the usual response with a request for direct breed evidence only.

```sh
api=${PETLIUM_API_URL:-https://api.petlium.dev}
dog=$(curl -fsS "$api/v1/species?q=dog&lang=en" | jq -er '.data[] | select(.names.en == "Dog") | .id')
mix=$(curl -fsS "$api/v1/species/$dog/breeds?kind=mixed&lang=en" | jq -er '.data[] | select(.names.en == "Mixed breed") | .id')
for strict in false true; do
  curl -fsS "$api/v1/animal-colors?breed_id=$mix&category=coat&lang=pl&strict=$strict&limit=5" |
    jq --arg mode "$strict" '{strict: $mode, fallback, choices: [.data[] | {id, name}], next_cursor}'
done
```

With the local sample data, the first response has `fallback=true`. The form labels the list **Dog coat colors**. The volunteer selects **Czarny**. The shelter saves the color ID and the volunteer’s observation locally. The strict lookup has no matches, so it contributes no breed evidence. Keep **Other** and **Unknown** available in both modes.

**Acceptance check** — Switch the form to English. The same color ID should display as **Black**. Removing a suggestion in a later catalog update must leave the original observation intact.

[Color filters and pagination](../recipes/animal-colors.md) · [More scenarios](README.md)

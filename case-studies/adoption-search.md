# Adoption search · a dog on two boundaries

Two shelters use different labels for age and size. Their shared adoption site wants the same dog to appear under the same filters at both shelters. The example dog is six completed months old and weighs 5.5 kg.

Fetch species definitions and apply them to the dog’s measurements locally. The two numbers below are inputs to jq. Neither appears in the API URL.

```sh
api=${PETLIUM_API_URL:-https://api.petlium.dev}
dog=$(curl -fsS "$api/v1/species?q=dog&lang=en" | jq -er '.data[] | select(.names.en == "Dog") | .id')
curl -fsS "$api/v1/life-stages?species_id=$dog&scope=species&limit=100" |
  jq -e --argjson m 6 '.data[] | select(.min_months != null and .min_months <= $m and (.max_months_exclusive == null or $m < .max_months_exclusive)) | {code, name}'
curl -fsS "$api/v1/animal-sizes?species_id=$dog&scope=species&limit=100" |
  jq -e --argjson kg 5.5 '.data[] | select(.min_kg != null and .min_kg <= $kg and (.max_kg_exclusive == null or $kg < .max_kg_exclusive)) | {code, name}'
```

The seeded dog bands give **Juvenile** and **Small**. Each lower bound is inclusive. A missing upper bound leaves the final band open. Keep the date of the animal’s weigh-in and recalculate age when the listing is displayed. A missing weight leaves the size filter unset, even if a breed median exists.

**Acceptance check** — Change the inputs to five months and 5.49 kg. The sample should move to **Puppy** and **Toy**. Check that the oldest and heaviest dogs still match exactly one band each. For another species, review the scheme before assigning labels. A population weight phase describes growth.

[Profile fields and scope](../recipes/animal-profiles.md) · [More scenarios](README.md)

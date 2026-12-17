# Petlium case studies

These fictional scenarios show how a team can use Petlium in an application. Each ends with a check you can run against your own implementation.

| Scenario | Decision to test |
| --- | --- |
| [Bilingual clinic intake](clinic.md) | Can two staff members see different labels for the same saved animal? |
| [Shelter intake](shelter.md) | How should the form present species colors when breed evidence is missing? |
| [Adoption search](adoption-search.md) | Which filters include a dog exactly on an age or weight boundary? |
| [Lost and found](lost-pets.md) | Can a shared feature bring two reports to a reviewer without automatically merging them? |
| [Catalog migration](catalog-migration.md) | What happens when a legacy breed name matches several records? |
| [Education app](education.md) | What belongs on a card when a pet category has no primary taxon? |
| [Editorial dashboard](editorial.md) | Can readers trace each estimate to its study population and sources? |

## Run the examples

The clinic walkthrough is a design exercise. The other six cases include standalone Bash snippets using curl and jq 1.6 or newer. They make read-only requests without a key. The examples use the production API by default. To set the address explicitly, run the following command in the same shell.

```sh
export PETLIUM_API_URL=https://api.petlium.dev
```

The snippets resolve IDs from the selected catalog. Sample labels and coverage can change as the catalog is refreshed. For production lists, [follow every page](../recipes/pagination.md) before treating a result set as complete. Keep personal details and individual animal records in your application.

[Back to the cookbook](../README.md)

# Design example · bilingual clinic intake

This fictional scenario illustrates a clinic workflow. The receptionist uses Polish and the veterinarian uses English.

A receptionist searches for a dog and selects **Pies**. The clinic backend requests breeds for that species. It saves the selected species and breed IDs in its own patient record after verifying their relationship. Only reference lookups go to Petlium.

When the veterinarian opens the patient record, the backend resolves both IDs with lang=en. The clinician sees **Dog**. A missing translation falls back to another available label without changing the saved identity.

When the clinician opens the blood group panel, the backend fetches [reference terms](../recipes/blood-groups.md) for the selected species. It shows the source and review date alongside each term and keeps research observations in a separate section. The clinic stores any patient-specific results locally.

Test by switching from dog to cat while the breed request is pending. The old response must never populate the new selector. Simulate a 429 next. Keep existing data visible and allow a later retry.

[Build the picker](../recipes/species-and-breeds.md) · [More scenarios](README.md)

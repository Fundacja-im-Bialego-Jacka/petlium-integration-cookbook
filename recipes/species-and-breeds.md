# A species picker that keeps its selection across languages

1. Debounce input. Your backend calls `GET /v1/species?q=dog&lang=pl&limit=10`. Render each name with its ID as the option value. Check names.pl if the UI must flag missing Polish translations.
2. On selection, clear the previous breed and cancel outstanding breed searches. When has_breeds is true, call `GET /v1/species/{id}/breeds?lang=pl&limit=20`. Add q for a name search or kind for purebred, variety, crossbreed, mixed or unknown.
3. Discard responses for a superseded selection. Offer separate states for no results and a failed request.
4. Before saving, resolve `GET /v1/breeds/{id}` on the backend and compare species_id with the chosen species. Reject mismatches.
5. On locale change, resolve the saved IDs with the new lang. Keep the IDs stable even when the displayed names change.

[Run the Python example](../examples/picker.py) to inspect the available labels.

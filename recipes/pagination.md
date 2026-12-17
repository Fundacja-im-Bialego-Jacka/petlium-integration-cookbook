# Page through results and keep saved IDs usable

Start with a bounded page size. Preserve the exact search, filters and language between pages. URL-encode cursor values using your HTTP library.

```python
async def first_matches(client, query, max_pages=3):
    from petlium import get

    cursor = None
    for _ in range(max_pages):
        page = await get(client, "species", q=query, limit=20, cursor=cursor)
        for record in page["data"]:
            yield record
        cursor = page["next_cursor"]
        if not cursor:
            return
```

Resolve saved IDs with the corresponding detail endpoint before editing. When merged_into is present, fetch the destination and check it before offering an update. For multiple replaced_by candidates let the user choose. Preserve the previous ID for audit and check any dependent breed again.

For [blood group catalogs](blood-groups.md), keep the species ID, classification and kind fixed across pages. A parent system may be outside the current filter. Resolve its ID separately with `group_id` and the same species ID.

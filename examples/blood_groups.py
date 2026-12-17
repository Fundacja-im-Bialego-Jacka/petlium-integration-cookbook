"""Print a species blood group catalog as JSON. See recipes/blood-groups.md."""

import argparse
import asyncio
import json
import re

from petlium import PetliumError, connect, get, get_blood_group


async def resolve_species(client, name):
    """Only choose an exact, unambiguous English match on a complete page."""
    page = await get(client, "species", q=name, lang="en", limit=20)
    matches = [
        row["id"]
        for row in page["data"]
        if (row["name"] or "").casefold() == name.casefold()
    ]
    if len(matches) == 1 and not page["next_cursor"]:
        return matches[0]
    choices = "\n".join(f"{row['id']}  {row['name']}" for row in page["data"])
    raise PetliumError(
        "No unique exact match. Refine the name or pass --species-id.\n" + choices
    )


async def catalog(client, species_id, *, classification=None, kind=None, limit=10):
    """Retain species-level evidence even when the filters match no entries."""
    path = f"species/{species_id}/blood-groups"
    filters = {"classification": classification, "kind": kind, "limit": limit}
    result = await get(client, path, **filters)
    seen = set()
    while cursor := result["next_cursor"]:
        if cursor in seen:
            raise PetliumError("Repeated cursor. Restart the catalog lookup.")
        seen.add(cursor)
        page = await get(client, path, cursor=cursor, **filters)
        result["data"].extend(page["data"])
        result["next_cursor"] = page["next_cursor"]
    return result


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    species = parser.add_mutually_exclusive_group(required=True)
    species.add_argument("--species", help="Exact English name, e.g. dog")
    species.add_argument("--species-id", help="Petlium species ID")
    parser.add_argument("--classification", choices=["clinical", "research"])
    parser.add_argument(
        "--kind", choices=["antigen", "type", "system", "research_observation"]
    )
    parser.add_argument("--group-id", help="Exact entry ID or parent ID")
    args = parser.parse_args()
    if args.species_id is not None and not re.fullmatch(
        "[a-z][a-z0-9]{23}", args.species_id
    ):
        parser.error("Expected a 24-character Petlium species ID")
    if args.group_id is not None and (
        not args.group_id.strip() or args.kind or args.classification
    ):
        parser.error("Use a nonempty --group-id without --kind or --classification")
    async with connect() as client:
        species_id = args.species_id or await resolve_species(client, args.species)
        if args.group_id:
            result = await get_blood_group(client, species_id, args.group_id)
        else:
            result = await catalog(
                client, species_id, classification=args.classification, kind=args.kind
            )
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except PetliumError as error:
        raise SystemExit(str(error)) from None

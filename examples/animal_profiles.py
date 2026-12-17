"""Read one public animal profile dataset, preserving population and source keys."""

import argparse
import asyncio
import json

from petlium import PROFILE_ENDPOINTS, connect, get


async def pages(client, dataset, **filters):
    if dataset not in PROFILE_ENDPOINTS:
        raise ValueError("Unknown profile dataset")
    cursor = None
    while True:
        page = await get(client, dataset, cursor=cursor, **filters)
        yield page
        cursor = page["next_cursor"]
        if not cursor:
            return


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=PROFILE_ENDPOINTS)
    parser.add_argument("--species-id")
    parser.add_argument("--breed-id")
    parser.add_argument("--scope", choices=["species", "breed"])
    parser.add_argument("--lang", default="en")
    parser.add_argument("--limit", type=int, default=20, help="Records per page (1–100)")
    parser.add_argument("--all-pages", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.limit <= 100:
        parser.error("--limit must be between 1 and 100")
    async with connect(require_key=False) as client:
        async for page in pages(
            client, args.dataset, species_id=args.species_id, breed_id=args.breed_id,
            scope=args.scope, lang=args.lang, limit=args.limit,
        ):
            print(json.dumps(page, ensure_ascii=False))
            if not args.all_pages:
                break


if __name__ == "__main__":
    asyncio.run(main())

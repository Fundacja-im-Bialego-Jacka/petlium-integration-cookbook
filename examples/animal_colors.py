"""List a species or breed palette, preserving source evidence across pages."""

import argparse
import asyncio
import json

from petlium import connect, get


async def pages(client, **filters):
    cursor = None
    while True:
        page = await get(client, "animal-colors", cursor=cursor, **filters)
        yield page
        cursor = page["next_cursor"]
        if not cursor:
            return


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--species-id")
    parser.add_argument("--breed-id")
    parser.add_argument("--category", choices=["coat", "plumage", "scales", "pattern", "morph"])
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--lang", default="en")
    args = parser.parse_args()
    if args.strict and not args.breed_id:
        parser.error("--strict requires --breed-id")
    async with connect() as client:
        async for page in pages(client, **vars(args)):
            print(json.dumps(page, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())

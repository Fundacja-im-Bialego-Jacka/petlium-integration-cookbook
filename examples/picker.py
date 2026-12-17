"""Run from the cookbook root with uv run --locked python -m examples.picker dog pl."""

import asyncio
import sys

from petlium import connect, get


async def picker(query="dog", lang="en"):
    async with connect() as client:
        page = await get(client, "species", q=query, lang=lang, limit=10)
        for species in page["data"]:
            print(species["id"], species["name"] or species["names"].get("en"))
            if species["has_breeds"]:
                breeds = await get(
                    client, f"species/{species['id']}/breeds", limit=5, lang=lang
                )
                for breed in breeds["data"]:
                    print("  ", breed["id"], breed["name"] or breed["kind"])
        if not page["data"]:
            print("No matching species.")


if __name__ == "__main__":
    asyncio.run(picker(*sys.argv[1:]))

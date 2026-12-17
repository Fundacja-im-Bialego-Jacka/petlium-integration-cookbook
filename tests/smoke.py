"""Optional live test against a seeded API. Consumes 16 requests."""

import asyncio
import os

from petlium import API
from tests.test_server import PROFILE_TOOLS, session


async def run():
    async with session(
        os.getenv("PETLIUM_API_URL", API), os.environ["PETLIUM_API_KEY"]
    ) as client:

        async def call(name, **args):
            result = await client.call_tool(name, args)
            if result.isError or result.structuredContent is None:
                raise RuntimeError(f"{name} failed")
            print(name, "OK")
            return result.structuredContent

        species = (await call("list_species", q="dog"))["data"][0]
        assert (await call("get_species", id=species["id"]))["id"] == species["id"]
        breed = (await call("list_breeds", species_id=species["id"]))["data"][0]
        assert (await call("get_breed", id=breed["id"]))["species_id"] == species["id"]
        colors = await call("list_animal_colors", species_id=species["id"], category="coat", limit=1)
        assert colors["data"][0]["category"] == "coat"
        for tool in PROFILE_TOOLS:
            page = await call(tool, limit=1)
            assert page["data"][0]["sources"] and "next_cursor" in page
        groups = await call("list_blood_groups", species_id=species["id"], limit=1)
        group_id = groups["data"][0]["id"]
        group = await call(
            "get_blood_group", species_id=species["id"], group_id=group_id
        )
        assert group["data"] == groups["data"]
        taxon = (await call("list_taxa", limit=1))["data"][0]
        assert (await call("get_taxon", id=taxon["id"]))["id"] == taxon["id"]


asyncio.run(run())

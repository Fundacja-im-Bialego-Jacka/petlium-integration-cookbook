import unittest

import httpx

from examples.blood_groups import catalog, resolve_species
from petlium import PetliumError, get_blood_group

SPECIES = "a" * 24


def client(handler):
    return httpx.AsyncClient(
        base_url="https://fixture.invalid/v1/", transport=httpx.MockTransport(handler)
    )


class BloodGroups(unittest.IsolatedAsyncioTestCase):
    async def test_pages_keep_filters_and_case(self):
        def handle(request):
            self.assertEqual(request.url.path, f"/v1/species/{SPECIES}/blood-groups")
            params = request.url.params
            self.assertEqual(params["classification"], "research")
            self.assertEqual(params["kind"], "antigen")
            self.assertEqual(params["limit"], "1")
            first = "cursor" not in params
            if not first:
                self.assertEqual(params["cursor"], "next+/=")
            return httpx.Response(
                200,
                json={
                    "data": [{"name": "I" if first else "i"}],
                    "next_cursor": "next+/=" if first else None,
                    "evidence_status": "research",
                },
            )

        async with client(handle) as api:
            result = await catalog(
                api, SPECIES, classification="research", kind="antigen", limit=1
            )
        self.assertEqual([row["name"] for row in result["data"]], ["I", "i"])
        self.assertIsNone(result["next_cursor"])

    async def test_empty_page_preserves_evidence(self):
        page = {
            "covered": False,
            "data": [],
            "evidence_status": "unknown",
            "next_cursor": None,
        }
        async with client(lambda _: httpx.Response(200, json=page)) as api:
            self.assertEqual(await catalog(api, SPECIES), page)

    async def test_exact_lookup_and_older_api(self):
        def handle(request):
            self.assertIn("group_id", request.url.params)
            return httpx.Response(200, json={"data": [{"id": "dog-dea-1"}]})

        async with client(handle) as api:
            result = await get_blood_group(api, SPECIES, "dog-dea-1")
            self.assertEqual(result["data"][0]["id"], "dog-dea-1")
            with self.assertRaises(PetliumError):
                await get_blood_group(api, SPECIES, "dog-dea-3")

    async def test_no_guess_on_ambiguous_search(self):
        page = {"data": [{"name": "Dog", "id": SPECIES}] * 2, "next_cursor": None}
        async with client(lambda _: httpx.Response(200, json=page)) as api:
            with self.assertRaises(PetliumError):
                await resolve_species(api, "dog")

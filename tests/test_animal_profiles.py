import os
import unittest
from unittest.mock import patch

import httpx

from examples.animal_profiles import pages
from petlium import connect


class ProfileTests(unittest.IsolatedAsyncioTestCase):
    async def test_optional_key_omits_header(self):
        with patch.dict(os.environ, {}, clear=True):
            async with connect(require_key=False) as client:
                self.assertNotIn("authorization", client.headers)

    async def test_pagination_preserves_scope_sources_and_zero(self):
        requests = []
        row = {"species_id": "a" * 24, "min_months": 0, "sources": ["fixture"]}

        def reply(request):
            requests.append(dict(request.url.params))
            self.assertEqual(request.url.path, "/v1/life-stages")
            return httpx.Response(200, json={
                "data": [row] if len(requests) == 1 else [],
                "next_cursor": "a+/=" if len(requests) == 1 else None,
            })

        filters = {"breed_id": "b" * 24, "scope": "species", "lang": "pl"}
        async with httpx.AsyncClient(
            base_url="https://example.org/v1/", transport=httpx.MockTransport(reply)
        ) as client:
            results = [page async for page in pages(client, "life-stages", **filters)]
        self.assertEqual(requests, [filters, dict(filters, cursor="a+/=")])
        self.assertEqual(results[0]["data"], [row])
        self.assertEqual(results[1]["data"], [])

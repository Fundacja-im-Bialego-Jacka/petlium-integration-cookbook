import json
import os
import sys
import threading
import unittest
from contextlib import asynccontextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from petlium import PetliumError, connect

ROOT = Path(__file__).resolve().parents[1]
ID = "a" * 24
KEY = "temporary-fixture"
PROFILE_TOOLS = {
    "list_animal_measurements": "animal-measurements",
    "list_animal_sizes": "animal-sizes",
    "list_life_expectancy": "life-expectancy",
    "list_life_stages": "life-stages",
    "list_coat_types": "coat-types",
    "list_eye_colors": "eye-colors",
    "list_distinctive_features": "distinctive-features",
}
TOOLS = {
    *PROFILE_TOOLS,
    "list_species",
    "get_species",
    "list_breeds",
    "get_breed",
    "list_taxa",
    "get_taxon",
    "list_animal_colors",
    "list_blood_groups",
    "get_blood_group",
}


@asynccontextmanager
async def session(url, key):
    server = StdioServerParameters(
        command=sys.executable,
        args=[str(ROOT / "server.py")],
        env={"PETLIUM_API_URL": url, "PETLIUM_API_KEY": key},
    )
    async with stdio_client(server) as streams, ClientSession(*streams) as client:
        await client.initialize()
        yield client


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        self.server.calls.append((self.path, self.headers.get("Authorization")))
        if "denied" in self.path:
            self.send_response(401)
            self.end_headers()
            self.wfile.write(KEY.encode())
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps({"data": [], "next_cursor": None}).encode())


class Tests(unittest.IsolatedAsyncioTestCase):
    async def test_config(self):
        for env in [
            {},
            {"PETLIUM_API_KEY": KEY, "PETLIUM_API_URL": "https://example.org"},
        ]:
            with (
                patch.dict(os.environ, env, clear=True),
                self.assertRaises(PetliumError),
            ):
                async with connect():
                    self.fail()

    async def test_stdio(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as http:
            http.calls = []
            threading.Thread(target=http.serve_forever, daemon=True).start()
            try:
                async with session(
                    f"http://127.0.0.1:{http.server_port}", KEY
                ) as client:
                    tools = (await client.list_tools()).tools
                    self.assertEqual({t.name for t in tools}, TOOLS)
                    for t in tools:
                        self.assertTrue(t.annotations.readOnlyHint)
                    for name, args, path in [
                        (
                            "list_species",
                            {"has_breeds": False},
                            "species?has_breeds=false&limit=10",
                        ),
                        ("get_species", {"id": ID}, f"species/{ID}"),
                        (
                            "list_breeds",
                            {"species_id": ID, "q": "A&B", "cursor": "x+"},
                            f"species/{ID}/breeds?q=A%26B&cursor=x%2B&limit=10",
                        ),
                        ("get_breed", {"id": ID}, f"breeds/{ID}"),
                        (
                            "list_animal_colors",
                            {"breed_id": ID, "category": "coat", "strict": True, "lang": "pl", "cursor": "x+"},
                            f"animal-colors?breed_id={ID}&category=coat&strict=true&lang=pl&cursor=x%2B&limit=10",
                        ),
                        (
                            "list_blood_groups",
                            {
                                "species_id": ID,
                                "classification": "research",
                                "kind": "research_observation",
                                "cursor": "x+",
                            },
                            f"species/{ID}/blood-groups?classification=research&kind=research_observation&cursor=x%2B&limit=10",
                        ),
                        (
                            "get_blood_group",
                            {"species_id": ID, "group_id": "dog-dea-1"},
                            f"species/{ID}/blood-groups?group_id=dog-dea-1",
                        ),
                        (
                            "list_taxa",
                            {"rank": "species"},
                            "taxa?rank=species&limit=10",
                        ),
                        *[
                            (
                                tool,
                                {"species_id": ID, "scope": "species", "lang": "pl", "cursor": "x+"},
                                f"{path}?species_id={ID}&scope=species&lang=pl&cursor=x%2B&limit=10",
                            )
                            for tool, path in PROFILE_TOOLS.items()
                        ],
                        ("get_taxon", {"id": ID, "lang": "pl"}, f"taxa/{ID}?lang=pl"),
                    ]:
                        result = await client.call_tool(name, args)
                        self.assertFalse(result.isError, result)
                        self.assertEqual(
                            http.calls[-1], ("/v1/" + path, "Bearer " + KEY)
                        )
                    for name, args in [
                        ("get_taxon", {"id": "../admin"}),
                        ("list_species", {"limit": 101}),
                        ("list_eye_colors", {"scope": "all"}),
                        ("list_coat_types", {"breed_id": "../admin"}),
                        ("list_animal_colors", {"category": "invalid"}),
                        ("list_blood_groups", {"species_id": ID, "kind": "purebred"}),
                        ("get_blood_group", {"species_id": ID, "group_id": " "}),
                    ]:
                        self.assertTrue((await client.call_tool(name, args)).isError)
                    self.assertEqual(len(http.calls), len(TOOLS))
                    denied = await client.call_tool("list_species", {"q": "denied"})
                    self.assertTrue(denied.isError)
                    self.assertIn("401", str(denied))
                    self.assertNotIn(KEY, str(denied))
            finally:
                http.shutdown()

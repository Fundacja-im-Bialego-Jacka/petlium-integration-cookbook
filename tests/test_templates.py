import asyncio
import json
import shutil
import tempfile
import threading
import tomllib
import unittest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from tests.test_server import KEY, ROOT, TOOLS, Handler, ThreadingHTTPServer

TEMPLATES = ROOT / "examples" / "mcp"


class Templates(unittest.IsolatedAsyncioTestCase):
    async def test_configured_server(self):
        guide = (ROOT / "docs/agents.md").read_text()
        for path in TEMPLATES.glob("*"):
            self.assertIn(path.read_text().strip(), guide)
        spec = json.loads((TEMPLATES / "mcp.json").read_text())["mcpServers"]["petlium"]
        claw = json.loads((TEMPLATES / "openclaw.json").read_text())
        codex = tomllib.loads(guide.split("```toml\n")[1].split("```")[0])
        self.assertEqual(claw["mcp"]["servers"]["petlium"], spec)
        self.assertEqual(codex["mcp_servers"]["petlium"], spec)

        with (
            tempfile.TemporaryDirectory(prefix="MCP test ") as temp,
            ThreadingHTTPServer(("127.0.0.1", 0), Handler) as http,
        ):
            http.calls = []
            threading.Thread(target=http.serve_forever, daemon=True).start()
            try:
                credentials = Path(temp) / "partner key.env"
                credentials.write_text(
                    f"PETLIUM_API_KEY={KEY}\nPETLIUM_API_URL=http://127.0.0.1:{http.server_port}\n"
                )
                spec["command"] = shutil.which("uv")
                spec["args"][1] = str(ROOT)
                spec["args"][-1] = str(credentials)
                server = StdioServerParameters(
                    **spec,
                    cwd=temp,
                    env={
                        "PETLIUM_API_KEY": "wrong",
                        "PETLIUM_API_URL": "http://127.0.0.1:1",
                    },
                )
                async with (
                    stdio_client(server) as streams,
                    ClientSession(*streams) as client,
                ):
                    await client.initialize()
                    self.assertEqual(
                        {t.name for t in (await client.list_tools()).tools}, TOOLS
                    )
                    result = await client.call_tool(
                        "list_species", {"q": "dog", "lang": "pl", "limit": 5}
                    )
                    self.assertFalse(result.isError, result)
                    self.assertEqual(http.calls[-1][1], "Bearer " + KEY)
            finally:
                await asyncio.to_thread(http.shutdown)

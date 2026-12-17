# Petlium integration cookbook

Build a multilingual species picker, narrow breeds to the selected species, explore animal profiles and colors, look up blood group terminology, or connect a domestic animal to its scientific classification. [Petlium](https://petlium.dev) supplies the reference data. Your application keeps its own patient and owner records.

Try a [species search](https://api.petlium.dev/v1/species?q=dog&lang=pl&limit=5) in your browser. The public catalog requires no API key.

| Goal | Start here |
| --- | --- |
| [Connect with OAuth](docs/mcp-oauth.md) | [Claude](docs/mcp-oauth.md#claude) · [ChatGPT](docs/mcp-oauth.md#chatgpt) · [Cursor](docs/mcp-oauth.md#cursor) · [Claude Code](docs/mcp-oauth.md#claude-code) · [OpenClaw](docs/mcp-oauth.md#openclaw) · [Hermes](docs/mcp-oauth.md#hermes) · [Codex](docs/mcp-oauth.md#codex) |
| Local stdio with a partner key | [Claude Desktop](docs/agents.md#claude-desktop) · [Cursor](docs/agents.md#cursor) · [Claude Code](docs/agents.md#claude-code) · [OpenClaw](docs/agents.md#openclaw) · [Hermes](docs/agents.md#hermes-agent) · [Codex](docs/agents.md#codex) |
| Configure tools and skills | [How to edit mcp.json](docs/agents.md#how-to-add-petlium-to-mcpjson) · [Install the agent skill](docs/agents.md#install-the-skill) |
| Use an official server SDK | [TypeScript, Go, Rust, Python, PHP, Ruby and Java](recipes/sdks.md) · [SDK repository](https://github.com/Fundacja-im-Bialego-Jacka/petlium-sdk) |
| Try an authenticated request | [First request](docs/authentication.md) |
| Build a bilingual intake form | [Species and breeds](recipes/species-and-breeds.md) · [Python example](examples/picker.py) |
| Explore measurements, sizes, lifespan, life stages and visible traits | [Animal profiles](recipes/animal-profiles.md) · [Python example](examples/animal_profiles.py) |
| Find colors by species or breed | [Animal Colors recipe](recipes/animal-colors.md) · [Python example](examples/animal_colors.py) |
| Look up a species’ blood groups | [REST and MCP guide](recipes/blood-groups.md) · [Python example](examples/blood_groups.py) |
| Find a scientific name and parent | [Taxonomy](recipes/taxonomy.md) |
| Handle large result sets and old IDs | [Pagination and identity](recipes/pagination.md) |
| Explore end-to-end integrations | [All seven case studies](case-studies/README.md) |
| Design intake and adoption forms | [Bilingual clinic](case-studies/clinic.md) · [Shelter intake](case-studies/shelter.md) · [Adoption filters](case-studies/adoption-search.md) |
| Review uncertain matches | [Lost and found](case-studies/lost-pets.md) · [Legacy imports](case-studies/catalog-migration.md) |
| Publish reference content | [Educational cards](case-studies/education.md) · [Study comparison](case-studies/editorial.md) |

## Connect an AI assistant without an API key

Add `https://mcp.petlium.dev/mcp` as a Streamable HTTP server. Choose OAuth, sign in to Petlium and approve read-only access. The [OAuth guide](docs/mcp-oauth.md) includes client commands, a test prompt and instructions for revoking access.

## Search for a species in your language

These examples call REST directly. For the same search with a client library, see the [SDK recipe](recipes/sdks.md). Enter `dog` to request up to five results with Polish display names. Compare the returned `id` and `name` fields across clients. Change the search by replacing the last argument or entering another name in the browser.

All 15 REST catalog endpoints and the official SDKs work without an API key. The [animal profiles example](recipes/animal-profiles.md) accepts anonymous requests. The other standalone examples demonstrate partner access. Run them from the repository root with `PETLIUM_API_KEY` in the backend environment. See [authentication](docs/authentication.md) for local setup. The examples default to https://api.petlium.dev. Set PETLIUM_API_URL only to a trusted API origin, since the server sends your key there. Never accept this setting from a browser request.

| Example | Runtime | Command |
| --- | --- | --- |
| [JavaScript in a browser](examples/javascript/index.html) | Node.js 22+ backend | `node examples/nodejs/search.mjs --serve` then open the URL printed by Node.js |
| [TypeScript](examples/typescript/search.mts) | Node.js 24+ with native type stripping | `node examples/typescript/search.mts dog` |
| [Node.js](examples/nodejs/search.mjs) | Node.js 22+ | `node examples/nodejs/search.mjs dog` |
| [Rust](examples/rust/src/main.rs) | Current stable Rust and Cargo | `cargo run --locked --manifest-path examples/rust/Cargo.toml -- dog` |
| [Go](examples/go/search.go) | Go 1.22+ | `go run examples/go/search.go dog` |
| [Java](examples/java/Search.java) | JDK 11+ | `java examples/java/Search.java dog` |
| [Ruby](examples/ruby/search.rb) | Ruby with JSON and Net::HTTP | `ruby examples/ruby/search.rb dog` |
| [PHP](examples/php/search.php) | PHP 8+ CLI with cURL | `php examples/php/search.php dog` |

The browser demo serves a local form and forwards searches through a fixed backend route. The partner key stays on the server. Stop the demo with Ctrl+C. For a public form, add abuse controls and a request budget before exposing the route.

## Load breeds with Python

Install [uv](https://docs.astral.sh/uv/) and supply PETLIUM_API_KEY through your environment. From this checkout run

```sh
uv sync --locked
uv run --locked python -m examples.picker dog pl
```

The example shows the first ten matches and up to five breeds per species. For a live form, wait for the user to select a species before loading breeds.

## Look up blood group terms

With the same Python setup, run

```sh
uv run --locked python -m examples.blood_groups --species cat --classification clinical --kind type
```

The example prints catalog evidence and entries across all pages. The [blood group recipe](recipes/blood-groups.md) covers exact ID lookups, research observations and empty results.

## Verify the integration

```sh
uv run --locked python -m unittest discover -s tests
```

These tests launch the real stdio server with a local HTTP fixture. With a configured key and an API containing dogs, breeds, dog coat colors, dog blood group terms, all seven profile datasets and taxa, run `uv run --locked python -m tests.smoke` to exercise all 16 tools. This consumes 16 API requests.

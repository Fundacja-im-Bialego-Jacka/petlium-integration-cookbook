# Connect an agent to the local Petlium server

For remote access without a partner key, follow the [OAuth instructions for all seven clients](mcp-oauth.md). ChatGPT users can go directly to [ChatGPT setup](mcp-oauth.md#chatgpt).

The [Petlium MCP server](../server.py) runs locally over stdio. The client starts a process that uses a partner API key to search species, breeds, scientific taxa and blood group terms. No public MCP URL is required.

| Client | Where to add Petlium | Template |
| --- | --- | --- |
| [Claude Desktop](#claude-desktop) | `claude_desktop_config.json` | [JSON](../examples/mcp/mcp.json) |
| [Cursor](#cursor) | `.cursor/mcp.json` or `~/.cursor/mcp.json` | [JSON](../examples/mcp/mcp.json) |
| [Claude Code](#claude-code) | Project root `.mcp.json` | [JSON](../examples/mcp/mcp.json) |
| [OpenClaw](#openclaw) | `~/.openclaw/openclaw.json` | [JSON](../examples/mcp/openclaw.json) |
| [Hermes Agent](#hermes-agent) | `~/.hermes/config.yaml` | [YAML](../examples/mcp/hermes.yaml) |
| [Codex](#codex) | `~/.codex/config.toml` | [TOML](#codex) |

## Prepare the server

Install [uv](https://docs.astral.sh/uv/) on the machine that runs the client. Clone the cookbook if needed, then install the locked dependencies from the checkout.

```sh
git clone https://github.com/Fundacja-im-Bialego-Jacka/petlium-integration-cookbook.git
cd petlium-integration-cookbook
uv sync --locked
command -v uv
pwd
```

Create a private file outside your repositories for your [partner credentials](authentication.md). On macOS or Linux, these commands prepare a file readable only by your user. Open it in your editor and replace the placeholder below with the key. Use separate files for clients that need different access.

```sh
mkdir -p "$HOME/.config/petlium"
touch "$HOME/.config/petlium/petlium.env"
chmod 600 "$HOME/.config/petlium/petlium.env"
```

```dotenv
PETLIUM_API_KEY=replace_with_your_partner_key
```

The default is `PETLIUM_API_URL=https://api.petlium.dev`. For local development, set the URL to your loopback server and use a local key. Keep the key out of prompts and shared configuration. With `--env-file`, the server reads both settings exclusively from that file. Without the flag it reads them from the process environment.

**Replace all three paths** in your template. Use the full path to the uv executable, the checkout containing server.py, and the private env file. Use absolute paths even when the editor opens the cookbook itself. On Windows, find uv with `(Get-Command uv).Source` in PowerShell, use a private file in your user directory and write JSON paths with forward slashes, for example `C:/Users/Alex/.config/petlium/petlium.env`.

## How to add Petlium to mcp.json

For a new file, paste the complete [mcp.json template](../examples/mcp/mcp.json) below. For an existing file, add just the `"petlium": { ... }` entry inside the existing `mcpServers` object. Separate neighboring entries with a comma. Keep other servers and settings intact. If Petlium is already present, update that entry rather than duplicating it.

```json
{
  "mcpServers": {
    "petlium": {
      "command": "/absolute/path/to/uv",
      "args": [
        "--directory", "/absolute/path/petlium-integration-cookbook",
        "run", "--locked", "python", "server.py",
        "--env-file", "/absolute/path/petlium.env"
      ]
    }
  }
}
```

Save the file under the name your client expects. Each item in `args` is a separate argument, so paths containing spaces work without extra quoting.

### Claude Desktop

Open **Settings → Developer → Edit Config** and merge the JSON above. The default [Claude Desktop configuration](https://py.sdk.modelcontextprotocol.io/get-started/real-host/) is in `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS or `%APPDATA%\Claude\claude_desktop_config.json` on Windows. Quit the whole app, reopen it and check the tools menu in a new chat. This setup runs on the desktop app.

### Cursor

Choose one [Cursor MCP configuration](https://cursor.com/docs/context/mcp) location. Use `.cursor/mcp.json` in a trusted project for that workspace or `~/.cursor/mcp.json` for all local projects. Merge the JSON above, reload the editor and enable Petlium in MCP settings. With the Cursor CLI, run `cursor-agent mcp list-tools petlium` from the project after approval.

### Claude Code

Create or edit [`.mcp.json`](https://code.claude.com/docs/en/mcp) at the root of the project where Claude Code will use Petlium. The **leading dot** matters. Merge the JSON above. Start Claude Code from that project, review the command, approve the server and run `/mcp` to check its status. Keep machine-specific paths local. For a user-scoped alternative, save the edited template outside the project as `petlium-mcp.json`. From the directory containing that file, use `jq` to extract just the server entry. Choose one scope to avoid duplicate registrations.

```sh
claude mcp add-json --scope user petlium "$(jq -c '.mcpServers.petlium' petlium-mcp.json)"
claude mcp get petlium
```

### OpenClaw

Merge the [OpenClaw template](../examples/mcp/openclaw.json) into [the Gateway configuration](https://docs.openclaw.ai/gateway/configuration). The entry belongs under `mcp.servers.petlium`. For a remote or containerized Gateway, install the checkout and uv there and use paths visible to the Gateway process. Make the private file readable by that account.

```json
{
  "mcp": {
    "servers": {
      "petlium": {
        "command": "/absolute/path/to/uv",
        "args": [
          "--directory", "/absolute/path/petlium-integration-cookbook",
          "run", "--locked", "python", "server.py",
          "--env-file", "/absolute/path/petlium.env"
        ]
      }
    }
  }
}
```

Reload the Gateway or restart it if hot reload is disabled. Run [`openclaw mcp doctor petlium --probe`](https://docs.openclaw.ai/tools/mcp) on the Gateway host, then try a new agent session.

### Hermes Agent

Merge the [Hermes template](../examples/mcp/hermes.yaml) into the active profile’s [config.yaml](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp/). If `mcp_servers` exists, add only the indented `petlium` section.

```yaml
mcp_servers:
  petlium:
    command: "/absolute/path/to/uv"
    args:
      - "--directory"
      - "/absolute/path/petlium-integration-cookbook"
      - "run"
      - "--locked"
      - "python"
      - "server.py"
      - "--env-file"
      - "/absolute/path/petlium.env"
```

Run `hermes mcp test petlium`. Start a new session or use `/reload mcp` to refresh the tools.

### Codex

Add the following to your Codex config.toml and restart Codex.

```toml
[mcp_servers.petlium]
command = "/absolute/path/to/uv"
args = [
  "--directory", "/absolute/path/petlium-integration-cookbook",
  "run", "--locked", "python", "server.py",
  "--env-file", "/absolute/path/petlium.env"
]
```

If you already pass credentials through a secret manager, omit the `--env-file` argument and its path. Keep `env_vars = ["PETLIUM_API_KEY", "PETLIUM_API_URL"]` under the same Codex section.

## Verify the connection

Look for 16 read-only tools — `list_species`, `get_species`, `list_breeds`, `get_breed`, `list_taxa`, `get_taxon`, `list_animal_colors`, `list_blood_groups`, `get_blood_group` and the [seven profile tools](../recipes/animal-profiles.md). The client may prefix tool names. Try a real request to verify authentication.

> Use Petlium to search for dog with lang=pl and limit=5. Show the returned IDs and labels.

For a second check, follow the [blood group recipe](../recipes/blood-groups.md#use-mcp). Use `list_blood_groups` to discover IDs and `get_blood_group` to resolve an entry or its parent in the same species.

- **No tools** — Check the configuration file name, nesting and all three paths. Run `uv sync --locked` from the checkout as the same user that starts the server. Missing credentials prevent initialization.
- **HTTP 401** — Discovery can succeed with an invalid key. Check that the key belongs to the selected API, then restart the MCP process after editing the private file.
- **Connection failed** — For a local API, verify port 8080 is reachable from the process running the server. Loopback inside a container refers to that container.

## Install the skill

Copy [skills/petlium](../skills/petlium/SKILL.md) into your agent's skills directory. For Codex, from the checkout, use the following for a new installation.

```sh
skills_dir="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills_dir"
test ! -e "$skills_dir/petlium" && cp -R skills/petlium "$skills_dir/"
```

Restart and try “Use $petlium to find dog breeds in Polish, then verify the species of the first match.” Expect calls to list_species, list_breeds and get_breed. The skill also works with a backend HTTP client when MCP is unavailable.

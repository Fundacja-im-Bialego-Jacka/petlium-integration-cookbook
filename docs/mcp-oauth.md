# Connect Petlium with OAuth

Choose your assistant, add Petlium once and approve read-only access in your browser. The client handles credentials. You can skip the repository checkout, Python setup and partner API key.

To connect with a partner key, follow the [local stdio guide](agents.md).

| Setting | Value |
| --- | --- |
| Display name | Petlium |
| Server URL | `https://mcp.petlium.dev/mcp` |
| Transport | Streamable HTTP |
| Authentication | OAuth with automatic client registration (DCR) |
| Permission | `petlium:read` |

If you already have a local server named `petlium`, save its configuration and disable it before switching. Keep other servers intact. If the client asks for a client ID and secret, choose automatic registration. Leave optional credentials blank.

[Claude](#claude) · [ChatGPT](#chatgpt) · [Cursor](#cursor) · [Claude Code](#claude-code) · [OpenClaw](#openclaw) · [Hermes](#hermes) · [Codex](#codex)

## Claude

1. Open [Claude connector settings](https://claude.ai/new#settings/customize-connectors) on the web or go to **Customize → Connectors** in Claude Desktop. Select **Add custom connector**.
2. Name it **Petlium** and enter `https://mcp.petlium.dev/mcp`. Choose **OAuth** and **Automatic registration (DCR)** if prompted.
3. Save the connector and select **Connect**. Sign in to Petlium, check the return address and approve access. Enable Petlium in a new chat and [test a lookup](#verify-the-connection).

If your workspace manages connectors, an owner may need to add the server first. See [Claude’s custom connector guide](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp).

## ChatGPT

1. In [ChatGPT](https://chatgpt.com/), open **Plugins**, select **+** and choose **Add custom MCP server**. If your interface shows an **MCP** section, start there.
2. Enter **Petlium** and paste `https://mcp.petlium.dev/mcp` under **Connection**. Select **OAuth**. Review the warning and proceed only if you trust the server.
3. Select **Create as a plugin**. When the authorization window opens, sign in to Petlium and approve access. Review the discovered tools. In a new chat, select Petlium from the tool picker or type `@Petlium` if available.

If the option is missing, check your workspace permissions. See [OpenAI’s custom MCP guide](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt).

## Cursor

1. Open the Cursor tab on the [Petlium landing page](https://petlium.dev/#mcp) and choose **Open Cursor**. Confirm the installation in Cursor.
2. If the link cannot open the app, use the configuration below in `~/.cursor/mcp.json` or the project’s `.cursor/mcp.json`. If the file already contains `mcpServers`, merge only the `petlium` entry. Skip this step after a successful install.
3. Open Cursor’s MCP settings, enable **petlium** and follow the sign-in prompt. Approve access in the browser and try a lookup in Agent.

```json
{
  "mcpServers": {
    "petlium": {
      "url": "https://mcp.petlium.dev/mcp"
    }
  }
}
```

See [Cursor MCP configuration](https://cursor.com/docs/context/mcp).

## Claude Code

1. Add the HTTP server from your terminal. User scope makes it available across projects.

   ```sh
   claude mcp add --transport http --scope user petlium https://mcp.petlium.dev/mcp
   ```

2. Start Claude Code, enter `/mcp`, select **petlium** and choose the authentication action. Sign in and approve access in the browser.
3. Return to `/mcp` to check the connection, then [try a lookup](#verify-the-connection).

See [Claude Code MCP commands](https://code.claude.com/docs/en/mcp).

## OpenClaw

1. On the machine running the Gateway, register Petlium.

   ```sh
   openclaw mcp add petlium --url https://mcp.petlium.dev/mcp --transport streamable-http
   ```

2. Start OAuth, open the printed URL and approve access in Petlium.

   ```sh
   openclaw mcp login petlium
   ```

3. Run `openclaw mcp probe petlium` to check live capabilities. If the Gateway runs on another machine and the browser cannot reach its return address, follow the [OpenClaw callback instructions](https://docs.openclaw.ai/tools/mcp).

## Hermes

1. Register the server with browser authentication enabled.

   ```sh
   hermes mcp add petlium --url https://mcp.petlium.dev/mcp --auth oauth
   ```

2. Sign in to Petlium when the browser opens. If authorization was interrupted or you need to reconnect, run the following command.

   ```sh
   hermes mcp login petlium
   ```

3. Restart the session or run `/reload mcp` in Hermes so it can discover the tools. See [Hermes MCP setup](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp/).

## Codex

1. Register Petlium with the Codex CLI.

   ```sh
   codex mcp add petlium --url https://mcp.petlium.dev/mcp
   ```

2. Approve access in your browser. If the sign-in window does not open or you need to reconnect, run the following command.

   ```sh
   codex mcp login petlium
   ```

3. Run `codex mcp list` to confirm registration. Start a fresh Codex session and [verify a live request](#verify-the-connection). See [Codex MCP configuration](https://developers.openai.com/codex/mcp/).

## Verify the connection

Try this prompt in the connected client.

> Use Petlium to find Dog, then list its clinical blood group antigens. Show the first entry’s ID, label and source URL. Report any catalog limitations.

Check the tool activity for `list_species` followed by `list_blood_groups`. A successful lookup confirms access. A server name in the settings only confirms registration. See the [blood group recipe](../recipes/blood-groups.md#use-mcp) for a second lookup by ID.

The server exposes 16 read-only tools. Each lookup counts toward the partner’s API limit.

| Catalog | Search | Resolve |
| --- | --- | --- |
| Species | `list_species` | `get_species` |
| Breeds | `list_breeds` | `get_breed` |
| Taxa | `list_taxa` | `get_taxon` |
| [Animal measurements](../recipes/animal-profiles.md) | `list_animal_measurements` | Filter by species, breed or scope |
| [Animal sizes](../recipes/animal-profiles.md) | `list_animal_sizes` | Filter by species, breed or scope |
| [Life expectancy](../recipes/animal-profiles.md) | `list_life_expectancy` | Filter by species, breed or scope |
| [Life stages](../recipes/animal-profiles.md) | `list_life_stages` | Filter by species, breed or scope |
| [Coat types](../recipes/animal-profiles.md) | `list_coat_types` | Filter by species, breed or scope |
| [Eye colors](../recipes/animal-profiles.md) | `list_eye_colors` | Filter by species, breed or scope |
| [Distinctive features](../recipes/animal-profiles.md) | `list_distinctive_features` | Filter by species, breed or scope |
| [Animal colors](../recipes/animal-colors.md) | `list_animal_colors` | Filter by `species_id` or `breed_id` |
| Blood groups | `list_blood_groups` | `get_blood_group` |

## Disconnect or troubleshoot

- **Revoke access** in [Petlium → Connected apps](https://petlium.dev/dashboard/apps). Match the return domain and connection time, then choose **Disconnect**. Remove the saved server from the client separately if desired.
- **Server unreachable** — Check the hostname and the final `/mcp` path. If [resource discovery](https://mcp.petlium.dev/.well-known/oauth-protected-resource/mcp) fails, check DNS, TLS and service availability before retrying sign-in.
- **Authorization fails** — Check that the selected client supports dynamic registration and OAuth with PKCE. Use the same browser for the sign-in link and approval. If the request expired, start again in the client.
- **Repeated 401 responses** — Reconnect using the client’s sign-in action. Keep tokens, authorization codes and callback URLs out of prompts and support tickets.
- **Missing tools** — Refresh the tool list or restart the session. Check client and workspace permissions. If you see duplicate entries, disable the old stdio configuration.

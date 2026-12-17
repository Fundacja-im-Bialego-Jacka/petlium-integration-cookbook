# First REST request

Connecting an AI assistant? The [remote MCP guide](mcp-oauth.md) covers browser sign-in without an API key. The instructions below apply to REST and the local stdio server.

All 15 REST catalog endpoints accept anonymous requests. Omit both authentication headers to use the Free limit per IP address. A supplied invalid key returns HTTP 401. The change feed, snapshots and local stdio server still require a key.

For partner limits and usage tracking, use a dedicated partner key from [Petlium](https://petlium.dev). Inject it as PETLIUM_API_KEY on the backend. Keep it out of browsers, build output, version control, agent prompts and logs. Use separate development and production keys.

The production API origin is https://api.petlium.dev. For local testing set `PETLIUM_API_URL` to your loopback server. The cookbook’s Python helper accepts only the production origin or a loopback HTTP port.

```sh
curl --fail-with-body --get "${PETLIUM_API_URL:-https://api.petlium.dev}/v1/species" \
  --data-urlencode q=dog --data-urlencode lang=pl --data-urlencode limit=5
```

The [official SDKs](../recipes/sdks.md) send `Authorization: Bearer <key>` only when `PETLIUM_API_KEY` is set and nonempty. For direct requests you can also use `X-API-Key: <key>`.

Read the data array and next_cursor. A successful empty array means no matches. Inspect the [API contract](https://api.petlium.dev/openapi.json) for field definitions.

| HTTP result | Action |
| --- | --- |
| 400 | Check the query and cursor. Restart pagination if filters changed. |
| 401 or 403 | Stop and verify credentials and access. |
| 404 | Check the resource type and stored ID. Preserve the existing selection for review. |
| 429 | Respect Retry-After when supplied. Delay the next request. |
| Timeout or 5xx | Retry reads with bounded exponential backoff and jitter. Show a temporary failure after the retry budget. |

When reporting an issue, include the time, route template, status and x-trace-id when available. Omit keys and patient data.

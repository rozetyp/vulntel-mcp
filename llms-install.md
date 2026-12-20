# Installing vulntel (for AI agents)

vulntel is a **hosted remote MCP server**. There is nothing to download, build or run locally.

- Endpoint (Streamable HTTP): `https://mcp.vulntel.com/mcp`
- No key needed to connect. Nine of the 13 tools run keyless on a daily trial (200 calls per IP address).
- A free key unlocks all 13 tools at 60 calls a minute: https://mcp.vulntel.com/signup (sent by email).

## Cline

Add this to `cline_mcp_settings.json`:

```json
{
  "mcpServers": {
    "vulntel": {
      "type": "streamableHttp",
      "url": "https://mcp.vulntel.com/mcp"
    }
  }
}
```

With a key, either add a header or put it in the URL:

```json
{
  "mcpServers": {
    "vulntel": {
      "type": "streamableHttp",
      "url": "https://mcp.vulntel.com/mcp",
      "headers": { "Authorization": "Bearer YOUR_KEY" }
    }
  }
}
```

(Prefer the header. Only if your client cannot send headers, use `"url": "https://mcp.vulntel.com/mcp?key=YOUR_KEY"`: a key in a URL can end up in logs, shell history and screenshots.)

## Other clients

- Claude Code: `claude mcp add --transport http vulntel https://mcp.vulntel.com/mcp`
- Any MCP client: point it at `https://mcp.vulntel.com/mcp` over Streamable HTTP.

## Check it works

Call `corpus_stats` (no arguments). It returns the corpus size and freshness. Then try
`check_technology` with `product: "OpenSSH_8.9p1 Ubuntu-3ubuntu0.10"`.

The tool reference is in [TOOLS.md](TOOLS.md). Free, for authorized security research only:
https://vulntel.com/terms

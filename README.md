# TaiwanLex MCP

<!-- mcp-name: io.github.danielenglish19960118/taiwanlex-mcp -->

MCP server wrapping the TaiwanLex API: Taiwan Mandarin dictionary lookup, search, and text audit for mainlandisms / Taiwan acceptance.

## Tools
- `taiwanlex_health` — API health and dataset counts
- `taiwanlex_lookup` — look up a word or idiom (`word`)
- `taiwanlex_search` — search headwords (`q`, optional `limit`)
- `taiwanlex_audit` — audit text (`text`)

## Install
Node: `npx -y taiwanlex-mcp`

Python: `uvx taiwanlex-mcp` or `pipx run taiwanlex-mcp`

Docker: `docker run -i --rm ghcr.io/danielenglish19960118/taiwanlex-mcp:1.0.0` or `docker run -i --rm danielenglish1996/taiwanlex-mcp:1.0.0`

Set `TAIWANLEX_API_URL` to override the TaiwanLex API base URL.

## License
MIT

# Wikivibe MCP

Wikivibe MCP is a public read-only Model Context Protocol server for Wikivibe, a Russian/English knowledge base about AI coding, vibe coding, AI agents, MCP, developer tools, SEO/GEO, Telegram bots, integrations, databases and deployment workflows. It also exposes the public VibeDesign catalog of ready-made templates, layouts, components, dashboards, animations and source links.

The server gives AI assistants and agentic IDEs structured access to public Wikivibe articles and approved design templates. It does not expose private data, drafts, user profiles, comments, analytics, CMS records, credentials or write operations. The endpoint only returns canonical, indexable public materials that are already available on the website.

## Remote MCP endpoint

- Website: https://wikivibe.dev
- MCP endpoint: https://wikivibe.dev/mcp/
- Server metadata: https://wikivibe.dev/server.json
- Well-known discovery: https://wikivibe.dev/.well-known/mcp.json
- Transport: Streamable HTTP
- Access: public read-only

## Tools

The hosted server exposes six tools:

- `search_articles` - search public canonical Wikivibe articles by query.
- `get_article` - read one public article by URL, path, section and slug.
- `list_latest_articles` - list the newest public canonical articles.
- `list_sections` - list public sections that contain indexable articles.
- `search_design_templates` - search public VibeDesign ready-made templates, layouts, components, dashboards, animations and source links.
- `get_design_template` - read one public VibeDesign template by slug, URL or localized path.

## Example client config

For clients that support remote Streamable HTTP MCP servers, use:

```json
{
  "mcpServers": {
    "wikivibe": {
      "url": "https://wikivibe.dev/mcp/"
    }
  }
}
```

For clients that need a local proxy, use `mcp-remote`:

```json
{
  "mcpServers": {
    "wikivibe": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://wikivibe.dev/mcp/"]
    }
  }
}
```

## Example prompts

- Search Wikivibe MCP for articles about MCP in AI development and summarize the best source.
- Open the Wikivibe article about connecting a website to AI agents and explain the practical value.
- List latest Wikivibe articles about AI coding tools, agents and deployment.
- Find Russian VibeDesign dashboard templates with GitHub source links and return the best options.
- Open a VibeDesign template page and explain what source, demo and preview assets are available.

## Safety model

Wikivibe MCP is intentionally read-only. It cannot edit content, publish articles, access CMS data, read private user data, run commands, call external APIs on behalf of a user, or mutate any server state. It is a discovery and reading interface for public knowledge base content and public design-template metadata.

## Publishing registry metadata

The existing MCP Registry entry uses `io.github.AlexMi64/wikivibe-mcp`.
To publish a new version of that entry, update the version in `server.json`
and authenticate as `AlexMi64` from the directory containing the manifest.

```sh
mcp-publisher login github
mcp-publisher publish
```

GitHub Actions OIDC in this organization grants the organization namespace,
while the existing entry uses the personal namespace.

## Contact

For listing, verification or integration questions: vbfbk2010@gmail.com

## Разработка и контракты WikiVibe

Здесь меняются [метаданные MCP](server.json). Удалённый сервис выпускается отдельно.

Проверяйте валидность server.json и согласованность примеров с описанием. Для правок метаданных токен сервера не нужен.

## Участие в разработке

[Подготовка PR и ревью](https://github.com/wikivibe-dev/.github/blob/main/CONTRIBUTING.md#pull-request-и-ревью) · [Как участвовать без доступа к Flow](https://github.com/wikivibe-dev/.github/blob/main/CONTRIBUTING.md#если-доступ-есть-только-к-этому-репозиторию)

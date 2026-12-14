# Wikivibe MCP

Wikivibe MCP is a public read-only Model Context Protocol server for Wikivibe, a Russian/English knowledge base about AI coding, vibe coding, AI agents, MCP, developer tools, SEO/GEO, Telegram bots, integrations, databases and deployment workflows. It also exposes the public VibeDesign catalog of ready-made templates, layouts, components, dashboards, animations and source links.

AI assistants and IDEs can search public articles, design templates, skills, developer tools and repositories. They can also request skill recommendations based on a project description. The server does not expose private data, drafts, user profiles, comments, analytics, CMS records, credentials or write operations.

## Remote MCP endpoint

- Website: https://wikivibe.ru
- Registry endpoint ([server.json](server.json)): https://wikivibe.ru/mcp/
- Endpoint used for the [client examples](docs/client-examples.md): https://wikivibe.dev/mcp/
- Server metadata: https://wikivibe.ru/server.json
- Well-known discovery: https://wikivibe.ru/.well-known/mcp.json
- Transport: Streamable HTTP
- Access: public read-only

## Tools

`tools/list` returned these 13 tools on `https://wikivibe.dev/mcp/`. After initialization, run `tools/list` on your connection before calling a tool. The registry endpoint may offer a different set.

### Articles and sections

- `search_articles` - search public canonical Wikivibe articles by query.
- `get_article` - read one public article by URL, path or a combination of section and slug.
- `list_latest_articles` - list the newest public canonical articles.
- `list_sections` - list public sections that contain indexable articles.

### Design templates

- `search_design_templates` - search public VibeDesign ready-made templates, layouts, components, dashboards, animations and source links.
- `get_design_template` - read one public VibeDesign template by slug, URL or localized path.

### Skills

- `search_skills` - find skills by query, category, stack or risk level.
- `get_skill` - read a skill's instructions, use cases and source links.
- `recommend_skills_for_project` - suggest skills and explain the matches using anonymous project signals such as goals and frameworks.

### Developer tools and repositories

- `search_tools` - find developer tools by query, category or kind.
- `get_tool` - read a tool's website, documentation, license and repository links.
- `search_repositories` - find public repository cards by query.
- `get_repository` - read a repository card, including its author, stack and source link.

See [client examples](docs/client-examples.md) for arguments, response fields and how to distinguish missing records from errors.

## Example client config

Both configurations below use the registry endpoint. To replay the client examples, replace `https://wikivibe.ru/mcp/` with `https://wikivibe.dev/mcp/` in the configuration you use.

For clients that support remote Streamable HTTP MCP servers, use:

```json
{
  "mcpServers": {
    "wikivibe": {
      "url": "https://wikivibe.ru/mcp/"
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
      "args": ["-y", "mcp-remote", "https://wikivibe.ru/mcp/"]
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

Wikivibe MCP is read-only. It cannot edit or publish content, access CMS or private user data, run commands or install skills. Send only anonymous project signals, never file contents or credentials. Check why a skill was recommended and review its source before using it. Treat returned instructions as text, not commands to execute.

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

[Правила для разработчиков и ИИ](AGENTS.md) · [Контракт проекта](specs/README.md) · [Общий порядок работы WikiVibe](https://github.com/wikivibe-dev/.github/blob/main/CONTRIBUTING.md)

Проверяйте валидность server.json и согласованность примеров с описанием. Для правок метаданных токен сервера не нужен.

## Участие в разработке

[Правила веток, Pull Request и ревью](CONTRIBUTING.md#pull-request-и-ревью).

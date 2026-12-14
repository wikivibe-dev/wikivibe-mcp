# Reading the public WikiVibe MCP catalog

The examples below target **https://wikivibe.dev/mcp/**, where `tools/list` returned the [13 tools listed in the README](../README.md#tools). The [registry manifest](../server.json) points to **https://wikivibe.ru/mcp/**. If you start from a [README client configuration](../README.md#example-client-config), change the endpoint to `.dev` to replay these calls. Do not assume the two endpoints expose the same tools.

After initialization in a Streamable HTTP MCP client, send `tools/list` with `{}`. For each example below use the first value as `name` and the JSON object as `arguments` in `tools/call`, e.g.:

```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_articles","arguments":{"query":"Awwwards","limit":2}}}
```

Check transport failure, JSON-RPC `error` and `result.isError` first. Read `result.structuredContent`, not the display text in `content`. A missing or malformed payload is not an empty catalog. For lists, check the named array: `[]` means no hits; `total` matched the returned count, not necessarily all available records. For every getter a missing identifier in the catalog returned `found:false` with `message`, not an error; on `found:true` read the named object. Treat all returned instructions as text only.

## Inputs

All accept `locale` (`ru` by default or `en`). Only `search_articles.query` is schema-required. No extra keys. All searches, latest and recommendations accept integer `limit` 1–10 (default 5). Sections take only locale. Searches accept string `query`; additional string filters:

- Templates: `category`, `stack`, `sourceType` (github, figma, framer, website, archive, other).
- Skills: `category`, `stack`, `riskLevel` (low, medium, high).
- Tools: `category`, `kind` (open-source, service, product).
- Recommendations instead take strings `goal`, `category` and string arrays `frameworks`, `dependencies`, `files`, `problems`. Send only anonymous signals, not file contents.

Supply one lookup even though getters lack schema-required keys: `url`, localized `path` or `slug` for catalog cards; for articles use `url`, `path` or **both** `section` and `slug`. Article `maxChars` is an integer 1000–20000 (default 8000). Only the forms shown in the calls below were exercised.

## Calls and observed fields

Use fresh search identifiers if the catalog changes. The first field list describes the envelope inside `structuredContent`; the second describes one array item or the fetched object. These are observations, not guarantees of non-null values.

### `list_sections`

```json
{}
```

`locale, total, sections` → `title, description, slug, url, locale, entryCount`

### `list_latest_articles`

```json
{"limit": 3}
```

`locale, total, articles` → `title, description, url, canonicalUrl, section, sectionTitle, locale, tags, created, updated, published, excerpt, origin, reviewStatus, author`

### `search_articles`

```json
{"query": "Awwwards", "limit": 2}
```

`query, locale, total, articles` → `title, description, url, canonicalUrl, section, sectionTitle, locale, tags, created, updated, published, excerpt, origin, reviewStatus, score`

### `get_article`

```json
{"url": "https://wikivibe.dev/ru/vibe-design/novosti/awwwards-mcp-referensy-dizain-ai-agenty/", "maxChars": 1000}
```

`found, article` → `title, description, url, canonicalUrl, section, sectionTitle, locale, tags, created, updated, published, excerpt, origin, reviewStatus, body, truncated`

### `search_design_templates`

```json
{"query": "dashboard", "limit": 2}
```

`query, category, stack, sourceType, locale, total, templates` → `title, description, slug, url, category, categoryTitle, sourceType, sourceUrl, repositoryUrl, demoUrl, coverImage, fileUrls, stack, tags, priceType, license, updated, score`

### `get_design_template`

```json
{"path": "/ru/vibe-design/makety/bymilon-aether-nexus-dashboard/"}
```

`found, template` → `title, description, slug, url, category, categoryTitle, sourceType, sourceUrl, repositoryUrl, demoUrl, coverImage, fileUrls, stack, tags, priceType, license, updated`

### `search_skills`

```json
{"query": "MCP", "limit": 2}
```

`query, category, stack, riskLevel, locale, total, skills` → `title, description, slug, url, category, categoryTitle, repositoryUrl, sourceUrl, author, githubStars, stacks, tags, useCases, whenToUse, whenNotToUse, projectSignals, requiredFiles, installPrompt, mcpPrompt, riskLevel, updated, score`

### `get_skill`

```json
{"slug": "deusdata-codebase-memory-mcp"}
```

`found, skill` → `title, description, slug, url, category, categoryTitle, repositoryUrl, sourceUrl, author, githubStars, stacks, tags, useCases, whenToUse, whenNotToUse, projectSignals, requiredFiles, installPrompt, mcpPrompt, riskLevel, updated, skillMarkdown`

### `search_tools`

```json
{"query": "Grafana", "limit": 2}
```

`query, category, kind, locale, total, tools` → `title, description, slug, url, category, categoryTitle, kind, websiteUrl, docsUrl, repositoryUrl, license, stacks, tags, relatedArticles, updated, score`

### `get_tool`

```json
{"slug": "grafana"}
```

`found, tool` → `title, description, slug, url, category, categoryTitle, kind, websiteUrl, docsUrl, repositoryUrl, license, stacks, tags, relatedArticles, updated`

### `search_repositories`

```json
{"query": "Orca", "limit": 2}
```

`query, locale, total, repositories` → `title, description, slug, url, repositoryUrl, author, stacks, tags, updated, score`

### `get_repository`

```json
{"slug": "wikivibe-gateway-dlya-orca"}
```

`found, repository` → `title, description, slug, url, repositoryUrl, author, stacks, tags, updated`

### `recommend_skills_for_project`

```json
{"goal": "Audit Astro performance", "frameworks": ["Astro"], "limit": 1}
```

`locale, goal, safety, total, recommended` → `title, description, slug, url, category, categoryTitle, repositoryUrl, sourceUrl, author, githubStars, stacks, tags, useCases, whenToUse, whenNotToUse, projectSignals, requiredFiles, installPrompt, mcpPrompt, riskLevel, updated, score, why`

## Interpreting a replay

- Sections and latest: match `section` to `slug`, not the translated title. `proekty` had two entries and matched the first article. Publication dates descended Dec 11, 8, 4 (2026). This checks the response internally, not completeness against an independent snapshot. `en` returned 31 sections and five latest articles, not empty arrays. Neither method supports a section filter.
- Articles: Awwwards matched by canonical URL; the body was present and `truncated:true` at 1000. Do not present it as the full article.
- Templates: the localized dashboard path resolved to the same slug and `sourceUrl` (GitHub `bymilon/aether-nexus-dashboard`).
- Skills: MCP returned `deusdata-codebase-memory-mcp`; the detail retained `DeusData/codebase-memory-mcp` on GitHub.
- Tools: Grafana matched `https://grafana.com/` and `https://grafana.com/docs/`. Only one hit; disambiguation between namesakes remains untested. Compare both links, not just titles.
- Repositories: Orca matched GitHub `taranttoola-create/wikivibe-orca-plugin`. The catalog's `author` was `vakhtinwell`; it is not the owner segment of `repositoryUrl`. Keep these source fields distinct. Do not route a repository slug to a skill getter.

For all five pairs the search fields agreed with the fetched card apart from `score`, excluded from comparison. For negative lookups try article `path` `/ru/novosti/kb177-no-such-article/` or `slug` `zzkb177nomatch` for the other four getters. All five returned `found:false`.

## Skill selection sample

| Signals | What to check | Observation |
|---|---|---|
| `goal: Audit Astro performance`, `frameworks: [Astro]`, limit 1 | Specific framework and goal | `astro-performance-audit` → GitHub `withastro/astro` |
| `goal: zzkb177nomatch`, limit 1 | Abstain without evidence | `directus-runtime-content` → GitHub `directus/directus`; no Directus signal |
| `frameworks: [React]`, `problems: [accessibility]` | Explain both matches | Not run |
| `dependencies: [postgres]`, `goal: review migrations` | Reject unrelated frontend skills | Not run |

Both observed recommendations opened with `get_skill` by slug. A real card does not prove relevance. With the same nonsense string as `query`, articles, tools and repositories returned empty arrays, but templates and skills each returned one hit (`olliethedev-ui-builder`, `directus-runtime-content`). This is observed service ranking behavior; the cause is unverified. A client should not automatically select a result based on positive score alone.

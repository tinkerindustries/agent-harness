---
title: Search
source: https://api-docs.deepseek.com/api/search
fetched: 2026-12-15
---

# Search

```
POST /v1/tools/search
```

Search the web for a query and return a ranked list of structured results. See the [Search & Fetch guide](../guides/search.md) for supported query operators, error handling, and billing.

## Request

**application/json**

### Body

**required**

- `query` (string) **required** — **Minimum characters:** `1`. **Maximum characters:** `128`. The search query. Supports operators such as `site:`, `-site:`, and quoted phrases. Must contain 1 to 128 Unicode characters and cannot be all whitespace.
- `count` (integer) — Possible values: >= 1 and <= 50. Default value: 10. The number of results to return, between 1 and 50. Defaults to 10.
- `ori_question` (string) **nullable** — **Minimum characters:** `1`. **Maximum characters:** `128`. The user's original question that triggered the search, between 1 and 128 characters. Providing it can improve query understanding. `null` is treated as not provided.
- `localization` (string) — Default value: "". An optional IP address used to localize search results. Defaults to an empty string.
- `need_content` (boolean) — Default value: false. Whether to return page content in `content`. Defaults to `false`; when `false`, `content` is always an empty string.

## Responses

### 200

OK, returns the search results.

**Schema**

- `results` (object[]) **required** — The search results. Empty when the query matches no results.
  - `rerank_score` (float) **required** — Possible values: >= 0 and <= 3. A relevance score from 0 to 3 that combines signals such as relevance, authority, and freshness. Scores of 1.5 or above are considered high-quality results.
  - `title` (string) **required** — The title of the search result.
  - `url` (string) **required** — The URL of the search result.
  - `snippet` (string) **required** — A short summary related to the query, typically 100 to 200 characters, intended for display in a UI.
  - `summary` (string) **required** — A long summary related to the query, typically 600 to 800 characters, intended to be read by a model.
  - `content` (string) **required** — The page content. Empty when `need_content` is `false` or when the content is unavailable.
  - `site_name` (string) **nullable** **required** — The name of the site, or `null` when unavailable.
  - `site_icon` (string) **nullable** **required** — The URL of the site icon, or `null` when unavailable.
  - `date` (date-time) **nullable** **required** — The publication time in UTC, formatted as RFC 3339, or `null` when unknown.
  - `authority` (integer) **required** — Possible values: >= -1 and <= 4. The authority tier of the page, 0 to 4 (`-1` means unknown). Values of 3 or above indicate highly authoritative sources.

**Example**

```json
{
  "results": [
    {
      "rerank_score": 2.4,
      "title": "DeepSeek V4 model released",
      "url": "https://example.com/deepseek-v4",
      "snippet": "DeepSeek V4 is now available, with tool calling and long-context support.",
      "summary": "DeepSeek has released the V4 model. The release adds improved tool calling and long-context support for agent workflows.",
      "content": "",
      "site_name": "Example News",
      "site_icon": "https://example.com/favicon.ico",
      "date": "2026-06-01T00:00:00+00:00",
      "authority": 3
    }
  ]
}
```

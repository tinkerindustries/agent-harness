---
title: Messages API
source: https://api-docs.deepseek.com/api/create-message
fetched: 2026-12-15
---

# Messages API

```
POST /anthropic/v1/messages
```

Creates a model response in the Anthropic Messages API format.

Send the conversation history in `messages` on each request. Use `https://api.deepseek.com/anthropic` as the Anthropic SDK's `base_url`; the SDK appends `/v1/messages`. Direct HTTP requests can also use the compatible path `/anthropic/messages`.

Authenticate with either `x-api-key` or `Authorization: Bearer`. If both are supplied, `Authorization` takes precedence. See the [Anthropic API Guide](../guides/anthropic_api.md) for model mappings, tool-result replay, and compatibility details.

Compatibility fields `container`, `mcp_servers`, `service_tier`, and `top_k` are ignored.

## Request

**application/json**

### Body

**required**

- `model` (string) **required** — ID of the model to use. Use `deepseek-flash` or `deepseek-v4-pro`. Claude model-name aliases are also accepted: `claude-opus*` maps to `deepseek-v4-pro`, and other `claude*` names map to `deepseek-flash`. See the [Anthropic API Guide](../guides/anthropic_api.md).
- `messages` (object[]) **required** — Minimum items: 1. The conversation history. At least one message is required. This API is stateless: include the messages needed for the current turn in every request. Use the top-level `system` field for the system prompt. A `system` message may also appear between turns; its content may include `tool_addition` blocks to load deferred tools. When continuing after a tool call, pass back the complete assistant content, including thinking and tool-use blocks, followed by the matching tool results. The service may restore omitted thinking content from tool-call IDs; if recovery is required but fails, the request returns `400`. Preserve the complete content for reliable replay.
  - *oneOf* — User message
    - `role` (string) **required** — Possible values: [user]
    - `content` (string | object[]) **required**
      - *oneOf* — Text content — string
      - *oneOf* — User content blocks
        - *oneOf* — Text block
          - `type` (string) **required** — Possible values: [text]
          - `text` (string) **required** — The text content.
          - `citations` (object[]) **nullable** — Sources cited by this text. Returned when the answer cites results of the web tools; ignored on input. A source cited by the answer. Returned with the web tools.
            - `type` (string) **required** — Possible values: [web_search_result_location]
            - `url` (string) **required** — The URL of the cited source.
            - `title` (string) **nullable** — The title of the cited source, or `null` when unknown.
            - `encrypted_index` (string) — Always an empty string.
            - `cited_text` (string) — The answer text of the current text block up to this citation. Unlike the Anthropic API, it is not text quoted from the source.
        - *oneOf* — Image block
          - `type` (string) **required** — Possible values: [image]
          - `source` (object) **required**
            - *oneOf* — Base64 image
              - `type` (string) **required** — Possible values: [base64]
              - `media_type` (string) **required** — Possible values: [image/jpeg, image/png, image/gif, image/webp]
              - `data` (string) **required** — The base64-encoded image bytes, without a data-URL prefix.
            - *oneOf* — Image URL
              - `type` (string) **required** — Possible values: [url]
              - `url` (uri) **required** — An HTTP or HTTPS URL from which the server can download the image.
            - *oneOf* — Uploaded image file
              - `type` (string) **required** — Possible values: [file]
              - `file_id` (string) **required** — The ID of an uploaded image file. See the [Files API Guide](../guides/files_api.md#anthropic-compatible-files-api).
        - *oneOf* — Document block
          - `type` (string) **required** — Possible values: [document]
          - `source` (object) **required**
            - *oneOf* — Uploaded file
              - `type` (string) **required** — Possible values: [file]
              - `file_id` (string) **required** — The ID of a file uploaded via the [Files API](../guides/files_api.md), of the form `file-api-...`.
            - *oneOf* — Inline text
              - `type` (string) **required** — Possible values: [text]
              - `media_type` (string) — Possible values: [text/plain]
              - `data` (string) **required** — The text of the document.
          - `title` (string) — Optional. The file name shown to the model for a `text` source.
        - *oneOf* — Tool-result block
          - `type` (string) **required** — Possible values: [tool_result]
          - `tool_use_id` (string) **required** — The ID of the corresponding `tool_use` block in the immediately preceding assistant message.
          - `content` (string | object[] | null) **nullable** — The tool output as a string or a list of text, image, and `tool_reference` blocks. If omitted or `null`, the result is empty.
            - *oneOf* — Text content — string
            - *oneOf* — Tool-result content blocks
              - *oneOf* — Text block
                - `type` (string) **required** — Possible values: [text]
                - `text` (string) **required** — The text content.
                - `citations` (object[]) **nullable** — Sources cited by this text. Returned when the answer cites results of the web tools; ignored on input. A source cited by the answer. Returned with the web tools.
                  - `type` (string) **required** — Possible values: [web_search_result_location]
                  - `url` (string) **required** — The URL of the cited source.
                  - `title` (string) **nullable** — The title of the cited source, or `null` when unknown.
                  - `encrypted_index` (string) — Always an empty string.
                  - `cited_text` (string) — The answer text of the current text block up to this citation. Unlike the Anthropic API, it is not text quoted from the source.
              - *oneOf* — Image block
                - `type` (string) **required** — Possible values: [image]
                - `source` (object) **required**
                  - *oneOf* — Base64 image
                    - `type` (string) **required** — Possible values: [base64]
                    - `media_type` (string) **required** — Possible values: [image/jpeg, image/png, image/gif, image/webp]
                    - `data` (string) **required** — The base64-encoded image bytes, without a data-URL prefix.
                  - *oneOf* — Image URL
                    - `type` (string) **required** — Possible values: [url]
                    - `url` (uri) **required** — An HTTP or HTTPS URL from which the server can download the image.
                  - *oneOf* — Uploaded image file
                    - `type` (string) **required** — Possible values: [file]
                    - `file_id` (string) **required** — The ID of an uploaded image file. See the [Files API Guide](../guides/files_api.md#anthropic-compatible-files-api).
              - *oneOf* — Tool-reference block
                - `type` (string) **required** — Possible values: [tool_reference]
                - `tool_name` (string) **required** — The name of a tool declared in the request's top-level `tools`.
            - *oneOf* — Null value — null
          - `is_error` (boolean) **nullable** — Ignored. Include any error details in `content`.
  - *oneOf* — Assistant message
    - `role` (string) **required** — Possible values: [assistant]
    - `content` (string | object[]) **required**
      - *oneOf* — Text content — string
      - *oneOf* — Assistant content blocks
        - *oneOf* — Text block
          - `type` (string) **required** — Possible values: [text]
          - `text` (string) **required** — The text content.
          - `citations` (object[]) **nullable** — Sources cited by this text. Returned when the answer cites results of the web tools; ignored on input. A source cited by the answer. Returned with the web tools.
            - `type` (string) **required** — Possible values: [web_search_result_location]
            - `url` (string) **required** — The URL of the cited source.
            - `title` (string) **nullable** — The title of the cited source, or `null` when unknown.
            - `encrypted_index` (string) — Always an empty string.
            - `cited_text` (string) — The answer text of the current text block up to this citation. Unlike the Anthropic API, it is not text quoted from the source.
        - *oneOf* — Thinking block
          - `type` (string) **required** — Possible values: [thinking]
          - `thinking` (string) **required** — Thinking content returned by the model. Pass it back unchanged when continuing a tool-call turn in thinking mode.
          - `signature` (string) **nullable** — The signature returned with the thinking block. Preserve it when passing back the block; the input signature is not validated.
        - *oneOf* — Tool-use block
          - `type` (string) **required** — Possible values: [tool_use]
          - `id` (string) **required** — The tool-call ID. Pass this ID back as `tool_result.tool_use_id`.
          - `name` (string) **required** — The name of the client tool.
          - `input` **nullable** **required** — The JSON arguments supplied to the tool, normally an object matching its `input_schema`.
        - *oneOf* — Server-tool-use block
          - `type` (string) **required** — Possible values: [server_tool_use]
          - `id` (string) **required** — The server-tool-call ID.
          - `name` (string) **required** — Possible values: [web_search, web_fetch, deepseek_web_search, deepseek_read_url]
          - `input` **nullable** **required** — The server-tool arguments as a JSON value, normally an object such as `{"query":"..."}`. Preserve them when passing back the assistant message.
          - `caller` (object) — Identifies a direct server-tool call.
            - `type` (string) **required** — Possible values: [direct]
          - `kind` (Web tools capability (string)) — Possible values: [search, deep_search, read_link, image_search, deep_image_search]. DeepSeek extension on blocks produced by the web tools: `search` for web search, `deep_search` for deep thinking search, `read_link` for URL reading, and `image_search` or `deep_image_search` (during deep thinking search) for image search. Pass it back unchanged.
        - *oneOf* — Web search result block
          - `type` (string) **required** — Possible values: [web_search_tool_result]
          - `tool_use_id` (string) **required** — The ID of the associated `server_tool_use` block.
          - `content` (object[]) **required** — Search results or search-error items. Pass the entire array back unchanged with the assistant message.
            - *oneOf* — Web search result
              - `type` (string) **required** — Possible values: [web_search_result]
              - `title` (string) **required** — The title of the result page.
              - `url` (uri) **required** — The URL of the result page.
              - `encrypted_content` (string) **required** — Opaque result content. Preserve this value unchanged when passing the result back.
              - `page_age` (string) **nullable** — Page-age metadata, when available; may be `null`.
              - `snippet` (string) **nullable** — DeepSeek extension. A plain-text summary of the result for display.
              - `site_name` (string) **nullable** — DeepSeek extension. The name of the site, or `null` when unknown.
              - `site_icon` (string) **nullable** — DeepSeek extension. The URL of the site icon, or `null` when unknown.
            - *oneOf* — Web search error
              - `type` (string) **required** — Possible values: [web_search_tool_result_error]
              - `error_code` (string) **required** — Possible values: [invalid_tool_input, unavailable, max_uses_exceeded, too_many_requests, query_too_long, request_too_large]. The reason the server-side search failed.
          - `kind` (Web tools capability (string)) — Possible values: [search, deep_search, read_link, image_search, deep_image_search]. DeepSeek extension on blocks produced by the web tools: `search` for web search, `deep_search` for deep thinking search, `read_link` for URL reading, and `image_search` or `deep_image_search` (during deep thinking search) for image search. Pass it back unchanged.
        - *oneOf* — Web fetch result block
          - `type` (string) **required** — Possible values: [web_fetch_tool_result]
          - `tool_use_id` (string) **required** — The ID of the associated `server_tool_use` block.
          - `content` (object) **required** — The fetched page, or the reason the fetch failed.
            - *oneOf* — Web fetch result
              - `type` (string) **required** — Possible values: [web_fetch_result]
              - `url` (string) **required** — The URL of the page.
              - `content` (object) **required** — The page as a text document.
                - `type` (string) — Possible values: [document]
                - `source` (object)
                  - `type` (string) — Possible values: [text]
                  - `media_type` (string) — Possible values: [text/plain]
                  - `data` (string) — Always an empty string: the page text is not returned. For `read_link`, the page is carried in `signature`.
                - `title` (string) **nullable** — The page title.
              - `published_at` (string) **nullable** — DeepSeek extension, in place of `retrieved_at`. The publication time of the page, or `null` when unknown. For a link read from the user message, the date found on the page, in no fixed format; for a page opened during deep thinking search, an RFC 3339 timestamp.
            - *oneOf* — Web fetch error
              - `type` (string) **required** — Possible values: [web_fetch_tool_result_error]
              - `error_code` (string) **required** — Possible values: [url_not_accessible, url_not_allowed, unavailable]. The reason the fetch failed. See the [Web Tools Guide](../guides/web_tools.md#response-blocks).
          - `kind` (Web tools capability (string)) — Possible values: [search, deep_search, read_link, image_search, deep_image_search]. DeepSeek extension on blocks produced by the web tools: `search` for web search, `deep_search` for deep thinking search, `read_link` for URL reading, and `image_search` or `deep_image_search` (during deep thinking search) for image search. Pass it back unchanged.
          - `signature` (string) — DeepSeek extension. Present on successful `read_link` results: the page that was read, encrypted. Pass it back unchanged to restore the page into the context.
  - *oneOf* — System message
    - `role` (string) **required** — Possible values: [system]
    - `content` (string | object[]) **required** — The message content, either a string or a list of text and `tool_addition` blocks.
      - *oneOf* — Text content — string
      - *oneOf* — System message blocks
        - *oneOf* — Text block
          - `type` (string) **required** — Possible values: [text]
          - `text` (string) **required** — The text content.
          - `citations` (object[]) **nullable** — Sources cited by this text. Returned when the answer cites results of the web tools; ignored on input. A source cited by the answer. Returned with the web tools.
            - `type` (string) **required** — Possible values: [web_search_result_location]
            - `url` (string) **required** — The URL of the cited source.
            - `title` (string) **nullable** — The title of the cited source, or `null` when unknown.
            - `encrypted_index` (string) — Always an empty string.
            - `cited_text` (string) — The answer text of the current text block up to this citation. Unlike the Anthropic API, it is not text quoted from the source.
        - *oneOf* — Tool-addition block
          - `type` (string) **required** — Possible values: [tool_addition]
          - `tool` (object) **required**
            - `type` (string) **required** — Possible values: [tool_reference]
            - `name` (string) **required** — The name of a tool declared in the request's top-level `tools`.
  - *oneOf* — Latest reminder message
    - `role` (string) **required** — Possible values: [latest_reminder]
    - `content` (string) **required** — `<date>,<weekday>,<location>,<platform>,<language>`, for example `2026-11-11,Wednesday,Singapore,Web,English`.
- `system` (string | object[] | null) **nullable** — The system prompt. Supports only a string, an array of text blocks, or `null`.
  - *oneOf* — Text content — string
  - *oneOf* — System text blocks
    - `type` (string) **required** — Possible values: [text]
    - `text` (string) **required** — The text content.
    - `citations` (object[]) **nullable** — Sources cited by this text. Returned when the answer cites results of the web tools; ignored on input. A source cited by the answer. Returned with the web tools.
      - `type` (string) **required** — Possible values: [web_search_result_location]
      - `url` (string) **required** — The URL of the cited source.
      - `title` (string) **nullable** — The title of the cited source, or `null` when unknown.
      - `encrypted_index` (string) — Always an empty string.
      - `cited_text` (string) — The answer text of the current text block up to this citation. Unlike the Anthropic API, it is not text quoted from the source.
  - *oneOf* — Null value — null
- `max_tokens` (integer) **nullable** — Possible values: >= 1. The requested output token limit, including thinking tokens. This field is optional at the HTTP API level; the Anthropic SDK requires it. The default and effective limit depend on the model, thinking mode, and reasoning effort. Values above the model limit are capped, and the input plus output must fit within the context window. For certain Claude Code or OpenCode main-agent requests in thinking mode, compatibility handling may raise the effective limit above the requested value, within model and context limits. See [Models & Pricing](../quick_start/pricing.md).
- `stream` (boolean) **nullable** — Default value: false. If `true`, return named server-sent events (SSE), ending with `message_stop`. There is no `data: [DONE]` message. Otherwise, return one complete message object.
- `thinking` (object) **nullable** — Controls thinking mode. An explicit `thinking.type` takes precedence over `output_config.effort` when selecting the mode. When omitted, `effort` determines the mode. If neither is set, thinking is enabled by default for `deepseek-flash` and `deepseek-v4-pro`.
  - `type` (string) **required** — Possible values: [enabled, disabled, adaptive]. `enabled` turns thinking on; `disabled` turns it off. `adaptive` is treated as `enabled`.
  - `budget_tokens` (integer) **nullable** — Possible values: >= 0. Ignored. This parameter does not set a thinking-token budget.
- `output_config` (object) **nullable** — Output configuration. Only `effort` is supported; output-format settings such as `format` are ignored.
  - `effort` (string) **nullable** — Possible values: [none, minimal, low, medium, high, xhigh, ultra, max, null]. Controls thinking mode and effort. `none` disables thinking unless `thinking.type` explicitly enables it. `low`, `high`, and `max` enable thinking, with `high` as the default effort. Compatibility aliases: `minimal` maps to `low`, `medium` and `xhigh` both map to `high`, and `ultra` maps to `max`. An explicit `thinking.type` determines whether thinking is enabled.
- `tools` (object[]) **nullable** — Tools available to the model. Supports client-defined tools, the web search server tool, and the `deepseek_web_search` and `deepseek_read_url` server tools. Client tools may set `defer_loading` to keep their definitions out of the prompt until they are loaded. Tool names must be unique. An empty list is treated as no tools. `cache_control` is ignored. See [Deferred Tool Loading](../guides/tool_calls.md#deferred-tool-loading).
  - *oneOf* — Client tool
    - `name` (string) **required** — **Minimum characters:** `1`. **Maximum characters:** `128`. Possible values: Value must match regular expression ^[a-zA-Z0-9_-]+$. A unique tool name containing letters, digits, underscores, or hyphens, up to 128 characters.
    - `description` (string) **nullable** — A description of what the tool does and when to use it.
    - `input_schema` (object) **required** — A valid JSON Schema describing the tool arguments. Its top-level `type` must be `object`.
      - `property name*` (any) **nullable**
    - `defer_loading` (boolean) **nullable** — If `true`, the tool is declared but not shown to the model until it is loaded by a `tool_reference` block (in a `tool_result`) or a `tool_addition` block (in a mid-conversation `system` message). Supported with `deepseek-flash`; ignored with `deepseek-v4-pro`. At least one tool in the request must not be deferred. See [Deferred Tool Loading](../guides/tool_calls.md#deferred-tool-loading).
  - *oneOf* — Web search server tool
    - `type` (string) **required** — Possible values: [web_search_20250305, web_search_20260209]
    - `name` (string) **required** — Possible values: [web_search]
    - `max_uses` (integer) **nullable** — Possible values: >= 0. Maximum searches allowed in this request. The default and service-side cap are normally 5; for Claude Code search-subagent compatibility requests, both are 1. Larger values are capped at the applicable limit. A search beyond this limit returns a `max_uses_exceeded` result.
  - *oneOf* — DeepSeek web search server tool
    - `type` (string) **required** — Possible values: [deepseek_web_search]
    - `name` (string) — Possible values: [deepseek_web_search]. Optional. The service does not check it.
  - *oneOf* — DeepSeek read URL server tool
    - `type` (string) **required** — Possible values: [deepseek_read_url]
    - `name` (string) — Possible values: [deepseek_read_url]. Optional. The service does not check it.
- `tool_choice` (object | null) **nullable** — Controls tool selection. Defaults to `auto`. `any` is treated as `auto` and does not force a tool call. Selecting a named client tool requires non-thinking mode. `disable_parallel_tool_use` is ignored.
  - *oneOf* — Automatic tool choice
    - `type` (string) **required** — Possible values: [auto]
    - `disable_parallel_tool_use` (boolean) **nullable** — Ignored; it does not disable parallel tool calls.
  - *oneOf* — Any tool (automatic)
    - `type` (string) **required** — Possible values: [any]
    - `disable_parallel_tool_use` (boolean) **nullable** — Ignored; it does not disable parallel tool calls.
  - *oneOf* — Named tool choice
    - `type` (string) **required** — Possible values: [tool]
    - `name` (string) **required** — The name of a tool present in `tools`.
    - `disable_parallel_tool_use` (boolean) **nullable** — Ignored; it does not disable parallel tool calls.
  - *oneOf* — Disable tool calls
    - `type` (string) **required** — Possible values: [none]
  - *oneOf* — Null value — null
- `stop_sequences` (string[]) **nullable** — **Minimum characters per item:** `1`. Maximum items: 16. Up to 16 non-empty strings that stop generation. Each string must be at most 512 bytes (UTF-8 encoded). If a string is matched, `stop_reason` is `stop_sequence` and `stop_sequence` contains the matched string.
- `temperature` (number) **nullable** — Possible values: >= 0 and <= 2. Default value: 1. Sampling temperature, between 0 and 2. Higher values produce more varied output. In thinking mode the value is fixed at 1, and the supplied value has no effect. We generally recommend changing either this or `top_p`, rather than both.
- `top_p` (number) **nullable** — Possible values: > 0 and <= 1. Nucleus sampling probability, greater than 0 and at most 1. For `deepseek-flash`, thinking mode defaults to 1 and clamps values below 0.95 to 0.95; non-thinking mode always uses 1. For `deepseek-v4-pro`, thinking mode uses 0.95 when tools are enabled and 1 otherwise, ignoring the supplied value; non-thinking mode uses the supplied value, defaulting to 1. Setting `tool_choice` to `{"type":"none"}` disables tool calling.
- `metadata` (object) **nullable** — Request metadata. Only `user_id` is supported; other metadata fields are ignored.
  - `user_id` (string) **nullable** — A custom end-user identifier. We recommend using only ASCII letters, digits, underscores (`_`), and hyphens (`-`). The UTF-8 encoded value must not exceed 512 bytes. Do not include personal information. See [Rate Limit & Isolation](../quick_start/rate_limit.md).
- `safety_check` (object) **nullable** — DeepSeek extension. Set `level` to `high` to turn on basic risk control, which reviews the model input and output. See the [Model Content Safety Guide](../guides/safety.md).
  - `level` (string) **required** — Possible values: [low, high]. `high`: basic risk control. `low`: the default checks, the same as omitting `safety_check`.
- `title` (object) **nullable** — DeepSeek extension. Set `{"enabled": true}` to have the response carry a short title for the conversation. See the [Conversation Title Guide](../guides/conversation_title.md).
  - `enabled` (boolean) **required** — Whether to return a conversation title.

## Responses

### 200 (No streaming)

OK, returns a `message` object. Its content may include text, thinking, and tool-use blocks.

**Schema**

- `id` (string) **required** — Unique identifier for this message.
- `type` (string) **required** — Possible values: [message]
- `role` (string) **required** — Possible values: [assistant]
- `model` (string) **required** — The model identifier supplied in the request. When using a Claude-compatible model name, the response retains that name.
- `content` (object[]) **required** — Generated content blocks. Preserve the full content when adding this assistant turn to the next request.
  - *oneOf* — Text block
    - `type` (string) **required** — Possible values: [text]
    - `text` (string) **required** — The text content.
    - `citations` (object[]) **nullable** — Sources cited by this text. Returned when the answer cites results of the web tools; ignored on input. A source cited by the answer. Returned with the web tools.
      - `type` (string) **required** — Possible values: [web_search_result_location]
      - `url` (string) **required** — The URL of the cited source.
      - `title` (string) **nullable** — The title of the cited source, or `null` when unknown.
      - `encrypted_index` (string) — Always an empty string.
      - `cited_text` (string) — The answer text of the current text block up to this citation. Unlike the Anthropic API, it is not text quoted from the source.
  - *oneOf* — Thinking output
    - `type` (string) **required** — Possible values: [thinking]
    - `thinking` (string) **required** — The generated thinking content. Return this block unchanged when continuing a thinking-mode tool conversation.
    - `signature` (string) **required** — Opaque signature returned with the thinking block; preserve it when replaying the block.
  - *oneOf* — Tool-use block
    - `type` (string) **required** — Possible values: [tool_use]
    - `id` (string) **required** — The tool-call ID. Pass this ID back as `tool_result.tool_use_id`.
    - `name` (string) **required** — The name of the client tool.
    - `input` **nullable** **required** — The JSON arguments supplied to the tool, normally an object matching its `input_schema`.
  - *oneOf* — Server tool use output
    - `type` (string) **required** — Possible values: [server_tool_use]
    - `id` (string) **required** — Identifier of the server tool call.
    - `name` (string) **required** — Name of the server tool: `web_search` for web search. With the web tools, the declared tool that enabled the capability: `deepseek_web_search` for searches and the steps of deep thinking search, or `deepseek_read_url` for URL reading.
    - `input` **nullable** **required** — Arguments supplied to the server tool as a JSON value, normally an object. With the web tools, `input.action` is `search`, `open_page`, `find_in_page` or `read_link`.
    - `caller` (object) **required**
      - `type` (string) **required** — Possible values: [direct]
    - `kind` (Web tools capability (string)) — Possible values: [search, deep_search, read_link, image_search, deep_image_search]. DeepSeek extension on blocks produced by the web tools: `search` for web search, `deep_search` for deep thinking search, `read_link` for URL reading, and `image_search` or `deep_image_search` (during deep thinking search) for image search. Pass it back unchanged.
  - *oneOf* — Web search result block
    - `type` (string) **required** — Possible values: [web_search_tool_result]
    - `tool_use_id` (string) **required** — The ID of the associated `server_tool_use` block.
    - `content` (object[]) **required** — Search results or search-error items. Pass the entire array back unchanged with the assistant message.
      - *oneOf* — Web search result
        - `type` (string) **required** — Possible values: [web_search_result]
        - `title` (string) **required** — The title of the result page.
        - `url` (uri) **required** — The URL of the result page.
        - `encrypted_content` (string) **required** — Opaque result content. Preserve this value unchanged when passing the result back.
        - `page_age` (string) **nullable** — Page-age metadata, when available; may be `null`.
        - `snippet` (string) **nullable** — DeepSeek extension. A plain-text summary of the result for display.
        - `site_name` (string) **nullable** — DeepSeek extension. The name of the site, or `null` when unknown.
        - `site_icon` (string) **nullable** — DeepSeek extension. The URL of the site icon, or `null` when unknown.
      - *oneOf* — Web search error
        - `type` (string) **required** — Possible values: [web_search_tool_result_error]
        - `error_code` (string) **required** — Possible values: [invalid_tool_input, unavailable, max_uses_exceeded, too_many_requests, query_too_long, request_too_large]. The reason the server-side search failed.
    - `kind` (Web tools capability (string)) — Possible values: [search, deep_search, read_link, image_search, deep_image_search]. DeepSeek extension on blocks produced by the web tools: `search` for web search, `deep_search` for deep thinking search, `read_link` for URL reading, and `image_search` or `deep_image_search` (during deep thinking search) for image search. Pass it back unchanged.
  - *oneOf* — Web fetch result block
    - `type` (string) **required** — Possible values: [web_fetch_tool_result]
    - `tool_use_id` (string) **required** — The ID of the associated `server_tool_use` block.
    - `content` (object) **required** — The fetched page, or the reason the fetch failed.
      - *oneOf* — Web fetch result
        - `type` (string) **required** — Possible values: [web_fetch_result]
        - `url` (string) **required** — The URL of the page.
        - `content` (object) **required** — The page as a text document.
          - `type` (string) — Possible values: [document]
          - `source` (object)
            - `type` (string) — Possible values: [text]
            - `media_type` (string) — Possible values: [text/plain]
            - `data` (string) — Always an empty string: the page text is not returned. For `read_link`, the page is carried in `signature`.
          - `title` (string) **nullable** — The page title.
        - `published_at` (string) **nullable** — DeepSeek extension, in place of `retrieved_at`. The publication time of the page, or `null` when unknown. For a link read from the user message, the date found on the page, in no fixed format; for a page opened during deep thinking search, an RFC 3339 timestamp.
      - *oneOf* — Web fetch error
        - `type` (string) **required** — Possible values: [web_fetch_tool_result_error]
        - `error_code` (string) **required** — Possible values: [url_not_accessible, url_not_allowed, unavailable]. The reason the fetch failed. See the [Web Tools Guide](../guides/web_tools.md#response-blocks).
    - `kind` (Web tools capability (string)) — Possible values: [search, deep_search, read_link, image_search, deep_image_search]. DeepSeek extension on blocks produced by the web tools: `search` for web search, `deep_search` for deep thinking search, `read_link` for URL reading, and `image_search` or `deep_image_search` (during deep thinking search) for image search. Pass it back unchanged.
    - `signature` (string) — DeepSeek extension. Present on successful `read_link` results: the page that was read, encrypted. Pass it back unchanged to restore the page into the context.
- `stop_reason` (string) **nullable** **required** — Possible values: [end_turn, max_tokens, stop_sequence, tool_use, refusal, null]. Why generation stopped: natural completion, output limit, a stop sequence, a client tool call, or content filtering. Null in message_start.
- `stop_sequence` (string) **nullable** **required** — The matched stop sequence, or null when no stop sequence was matched.
- `stop_details` (object) **nullable** — Present when the model content safety review refuses the response (`stop_reason` is `refusal`). See the [Model Content Safety Guide](../guides/safety.md#handling-refusals).
  - `type` (string) **required** — Possible values: [refusal]
  - `category` (string) **nullable** — Always `null`.
  - `explanation` (string) **nullable** — Names the blocked images when images in the request fail the review; otherwise `null`.
- `title` (string) — DeepSeek extension. The conversation title, present only when the request enabled `title` and a title was generated. Not related to the `title` of search results and citations.
- `usage` (object) **required**
  - `input_tokens` (integer) **required** — Possible values: >= 0. Input tokens not served from the context cache. Total input tokens equal input_tokens + cache_read_input_tokens + cache_creation_input_tokens.
  - `cache_creation_input_tokens` (integer) **required** — Possible values: [0]. Always 0. Anthropic-style cache creation is not used; context caching is automatic.
  - `cache_read_input_tokens` (integer) **required** — Possible values: >= 0. Input tokens served from the context cache.
  - `output_tokens` (integer) **required** — Possible values: >= 0. Generated output tokens, including thinking tokens when thinking is enabled. In message_delta this is the cumulative count, not an increment.
  - `output_tokens_details` (object) — Breakdown of `output_tokens`. Present when thinking is enabled or `safety_check` is `high`.
    - `thinking_tokens` (integer) — Possible values: >= 0. Thinking tokens, already included in `output_tokens`.
    - `safety_tokens` (integer) — Possible values: >= 0. DeepSeek extension. Tokens of the safety review, already included in `output_tokens`. Present only when `safety_check` is `high`.
  - `service_tier` (string) **required** — Possible values: [standard]
  - `server_tool_use` (object) — Server-side web search and fetch counts, separate from token usage. Present only when at least one of the counts is greater than zero; otherwise omitted. All fields are present when this object is returned. Read the final message's usage for non-streaming responses or the final message_delta.usage for streaming responses. These counts are cumulative, not deltas. See [Server tool usage](../guides/anthropic_api.md#server-tool-usage).
    - `web_search_requests` (integer) **required** — Possible values: >= 0. Number of server-side web search attempts, including failed attempts and attempts exceeding `max_uses`.
    - `tool_search` (integer) **required** — Possible values: >= 0. Number of successful server-side web searches that returned nonempty results.
    - `web_fetch_requests` (integer) — Possible values: >= 0. With the web tools. Number of fetch result blocks in the response, including errors. For display only.
    - `tool_fetch` (integer) — Possible values: >= 0. With the web tools. Number of page fetches.
    - `tool_image_search` (integer) — Possible values: >= 0. With the web tools. Number of image searches.

### 200 (Streaming)

OK, returns SSE events in the order `message_start` → content block events → `message_delta` → `message_stop`. A `ping` event or keep-alive comment may appear between events. There is no `data: [DONE]` message. Accumulate tool input JSON fragments until the content block ends before parsing them. See [Streaming](../guides/anthropic_api.md#streaming).

**Schema**

- *oneOf* — message_start
  - `type` (string) **required** — Possible values: [message_start]
  - `message` (object) **required**
    - `id` (string) **required** — Unique identifier for this message.
    - `type` (string) **required** — Possible values: [message]
    - `role` (string) **required** — Possible values: [assistant]
    - `model` (string) **required** — The model identifier supplied in the request. When using a Claude-compatible model name, the response retains that name.
    - `content` (object[]) **required** — Generated content blocks. Preserve the full content when adding this assistant turn to the next request.
      - *oneOf* — Text block
        - `type` (string) **required** — Possible values: [text]
        - `text` (string) **required** — The text content.
        - `citations` (object[]) **nullable** — Sources cited by this text. Returned when the answer cites results of the web tools; ignored on input. A source cited by the answer. Returned with the web tools.
          - `type` (string) **required** — Possible values: [web_search_result_location]
          - `url` (string) **required** — The URL of the cited source.
          - `title` (string) **nullable** — The title of the cited source, or `null` when unknown.
          - `encrypted_index` (string) — Always an empty string.
          - `cited_text` (string) — The answer text of the current text block up to this citation. Unlike the Anthropic API, it is not text quoted from the source.
      - *oneOf* — Thinking output
        - `type` (string) **required** — Possible values: [thinking]
        - `thinking` (string) **required** — The generated thinking content. Return this block unchanged when continuing a thinking-mode tool conversation.
        - `signature` (string) **required** — Opaque signature returned with the thinking block; preserve it when replaying the block.
      - *oneOf* — Tool-use block
        - `type` (string) **required** — Possible values: [tool_use]
        - `id` (string) **required** — The tool-call ID. Pass this ID back as `tool_result.tool_use_id`.
        - `name` (string) **required** — The name of the client tool.
        - `input` **nullable** **required** — The JSON arguments supplied to the tool, normally an object matching its `input_schema`.
      - *oneOf* — Server tool use output
        - `type` (string) **required** — Possible values: [server_tool_use]
        - `id` (string) **required** — Identifier of the server tool call.
        - `name` (string) **required** — Name of the server tool: `web_search` for web search. With the web tools, the declared tool that enabled the capability: `deepseek_web_search` for searches and the steps of deep thinking search, or `deepseek_read_url` for URL reading.
        - `input` **nullable** **required** — Arguments supplied to the server tool as a JSON value, normally an object. With the web tools, `input.action` is `search`, `open_page`, `find_in_page` or `read_link`.
        - `caller` (object) **required**
          - `type` (string) **required** — Possible values: [direct]
        - `kind` (Web tools capability (string)) — Possible values: [search, deep_search, read_link, image_search, deep_image_search]. DeepSeek extension on blocks produced by the web tools: `search` for web search, `deep_search` for deep thinking search, `read_link` for URL reading, and `image_search` or `deep_image_search` (during deep thinking search) for image search. Pass it back unchanged.
      - *oneOf* — Web search result block
        - `type` (string) **required** — Possible values: [web_search_tool_result]
        - `tool_use_id` (string) **required** — The ID of the associated `server_tool_use` block.
        - `content` (object[]) **required** — Search results or search-error items. Pass the entire array back unchanged with the assistant message.
          - *oneOf* — Web search result
            - `type` (string) **required** — Possible values: [web_search_result]
            - `title` (string) **required** — The title of the result page.
            - `url` (uri) **required** — The URL of the result page.
            - `encrypted_content` (string) **required** — Opaque result content. Preserve this value unchanged when passing the result back.
            - `page_age` (string) **nullable** — Page-age metadata, when available; may be `null`.
            - `snippet` (string) **nullable** — DeepSeek extension. A plain-text summary of the result for display.
            - `site_name` (string) **nullable** — DeepSeek extension. The name of the site, or `null` when unknown.
            - `site_icon` (string) **nullable** — DeepSeek extension. The URL of the site icon, or `null` when unknown.
          - *oneOf* — Web search error
            - `type` (string) **required** — Possible values: [web_search_tool_result_error]
            - `error_code` (string) **required** — Possible values: [invalid_tool_input, unavailable, max_uses_exceeded, too_many_requests, query_too_long, request_too_large]. The reason the server-side search failed.
        - `kind` (Web tools capability (string)) — Possible values: [search, deep_search, read_link, image_search, deep_image_search]. DeepSeek extension on blocks produced by the web tools: `search` for web search, `deep_search` for deep thinking search, `read_link` for URL reading, and `image_search` or `deep_image_search` (during deep thinking search) for image search. Pass it back unchanged.
      - *oneOf* — Web fetch result block
        - `type` (string) **required** — Possible values: [web_fetch_tool_result]
        - `tool_use_id` (string) **required** — The ID of the associated `server_tool_use` block.
        - `content` (object) **required** — The fetched page, or the reason the fetch failed.
          - *oneOf* — Web fetch result
            - `type` (string) **required** — Possible values: [web_fetch_result]
            - `url` (string) **required** — The URL of the page.
            - `content` (object) **required** — The page as a text document.
              - `type` (string) — Possible values: [document]
              - `source` (object)
                - `type` (string) — Possible values: [text]
                - `media_type` (string) — Possible values: [text/plain]
                - `data` (string) — Always an empty string: the page text is not returned. For `read_link`, the page is carried in `signature`.
              - `title` (string) **nullable** — The page title.
            - `published_at` (string) **nullable** — DeepSeek extension, in place of `retrieved_at`. The publication time of the page, or `null` when unknown. For a link read from the user message, the date found on the page, in no fixed format; for a page opened during deep thinking search, an RFC 3339 timestamp.
          - *oneOf* — Web fetch error
            - `type` (string) **required** — Possible values: [web_fetch_tool_result_error]
            - `error_code` (string) **required** — Possible values: [url_not_accessible, url_not_allowed, unavailable]. The reason the fetch failed. See the [Web Tools Guide](../guides/web_tools.md#response-blocks).
        - `kind` (Web tools capability (string)) — Possible values: [search, deep_search, read_link, image_search, deep_image_search]. DeepSeek extension on blocks produced by the web tools: `search` for web search, `deep_search` for deep thinking search, `read_link` for URL reading, and `image_search` or `deep_image_search` (during deep thinking search) for image search. Pass it back unchanged.
        - `signature` (string) — DeepSeek extension. Present on successful `read_link` results: the page that was read, encrypted. Pass it back unchanged to restore the page into the context.
    - `stop_reason` (string) **nullable** **required** — Possible values: [end_turn, max_tokens, stop_sequence, tool_use, refusal, null]. Why generation stopped: natural completion, output limit, a stop sequence, a client tool call, or content filtering. Null in message_start.
    - `stop_sequence` (string) **nullable** **required** — The matched stop sequence, or null when no stop sequence was matched.
    - `stop_details` (object) **nullable** — Present when the model content safety review refuses the response (`stop_reason` is `refusal`). See the [Model Content Safety Guide](../guides/safety.md#handling-refusals).
      - `type` (string) **required** — Possible values: [refusal]
      - `category` (string) **nullable** — Always `null`.
      - `explanation` (string) **nullable** — Names the blocked images when images in the request fail the review; otherwise `null`.
    - `title` (string) — DeepSeek extension. The conversation title, present only when the request enabled `title` and a title was generated. Not related to the `title` of search results and citations.
    - `usage` (object) **required**
      - `input_tokens` (integer) **required** — Possible values: >= 0. Input tokens not served from the context cache. Total input tokens equal input_tokens + cache_read_input_tokens + cache_creation_input_tokens.
      - `cache_creation_input_tokens` (integer) **required** — Possible values: [0]. Always 0. Anthropic-style cache creation is not used; context caching is automatic.
      - `cache_read_input_tokens` (integer) **required** — Possible values: >= 0. Input tokens served from the context cache.
      - `output_tokens` (integer) **required** — Possible values: >= 0. Generated output tokens, including thinking tokens when thinking is enabled. In message_delta this is the cumulative count, not an increment.
      - `output_tokens_details` (object) — Breakdown of `output_tokens`. Present when thinking is enabled or `safety_check` is `high`.
        - `thinking_tokens` (integer) — Possible values: >= 0. Thinking tokens, already included in `output_tokens`.
        - `safety_tokens` (integer) — Possible values: >= 0. DeepSeek extension. Tokens of the safety review, already included in `output_tokens`. Present only when `safety_check` is `high`.
      - `service_tier` (string) **required** — Possible values: [standard]
      - `server_tool_use` (object) — Server-side web search and fetch counts, separate from token usage. Present only when at least one of the counts is greater than zero; otherwise omitted. All fields are present when this object is returned. Read the final message's usage for non-streaming responses or the final message_delta.usage for streaming responses. These counts are cumulative, not deltas. See [Server tool usage](../guides/anthropic_api.md#server-tool-usage).
        - `web_search_requests` (integer) **required** — Possible values: >= 0. Number of server-side web search attempts, including failed attempts and attempts exceeding `max_uses`.
        - `tool_search` (integer) **required** — Possible values: >= 0. Number of successful server-side web searches that returned nonempty results.
        - `web_fetch_requests` (integer) — Possible values: >= 0. With the web tools. Number of fetch result blocks in the response, including errors. For display only.
        - `tool_fetch` (integer) — Possible values: >= 0. With the web tools. Number of page fetches.
        - `tool_image_search` (integer) — Possible values: >= 0. With the web tools. Number of image searches.
- *oneOf* — content_block_start
  - `type` (string) **required** — Possible values: [content_block_start]
  - `index` (integer) **required** — Possible values: >= 0. Zero-based index of the content block.
  - `content_block` (object) **required**
    - *oneOf* — Text block
      - `type` (string) **required** — Possible values: [text]
      - `text` (string) **required** — The text content.
      - `citations` (object[]) **nullable** — Sources cited by this text. Returned when the answer cites results of the web tools; ignored on input. A source cited by the answer. Returned with the web tools.
        - `type` (string) **required** — Possible values: [web_search_result_location]
        - `url` (string) **required** — The URL of the cited source.
        - `title` (string) **nullable** — The title of the cited source, or `null` when unknown.
        - `encrypted_index` (string) — Always an empty string.
        - `cited_text` (string) — The answer text of the current text block up to this citation. Unlike the Anthropic API, it is not text quoted from the source.
    - *oneOf* — Thinking output
      - `type` (string) **required** — Possible values: [thinking]
      - `thinking` (string) **required** — The generated thinking content. Return this block unchanged when continuing a thinking-mode tool conversation.
      - `signature` (string) **required** — Opaque signature returned with the thinking block; preserve it when replaying the block.
    - *oneOf* — Tool-use block
      - `type` (string) **required** — Possible values: [tool_use]
      - `id` (string) **required** — The tool-call ID. Pass this ID back as `tool_result.tool_use_id`.
      - `name` (string) **required** — The name of the client tool.
      - `input` **nullable** **required** — The JSON arguments supplied to the tool, normally an object matching its `input_schema`.
    - *oneOf* — Server tool use output
      - `type` (string) **required** — Possible values: [server_tool_use]
      - `id` (string) **required** — Identifier of the server tool call.
      - `name` (string) **required** — Name of the server tool: `web_search` for web search. With the web tools, the declared tool that enabled the capability: `deepseek_web_search` for searches and the steps of deep thinking search, or `deepseek_read_url` for URL reading.
      - `input` **nullable** **required** — Arguments supplied to the server tool as a JSON value, normally an object. With the web tools, `input.action` is `search`, `open_page`, `find_in_page` or `read_link`.
      - `caller` (object) **required**
        - `type` (string) **required** — Possible values: [direct]
      - `kind` (Web tools capability (string)) — Possible values: [search, deep_search, read_link, image_search, deep_image_search]. DeepSeek extension on blocks produced by the web tools: `search` for web search, `deep_search` for deep thinking search, `read_link` for URL reading, and `image_search` or `deep_image_search` (during deep thinking search) for image search. Pass it back unchanged.
    - *oneOf* — Web search result block
      - `type` (string) **required** — Possible values: [web_search_tool_result]
      - `tool_use_id` (string) **required** — The ID of the associated `server_tool_use` block.
      - `content` (object[]) **required** — Search results or search-error items. Pass the entire array back unchanged with the assistant message.
        - *oneOf* — Web search result
          - `type` (string) **required** — Possible values: [web_search_result]
          - `title` (string) **required** — The title of the result page.
          - `url` (uri) **required** — The URL of the result page.
          - `encrypted_content` (string) **required** — Opaque result content. Preserve this value unchanged when passing the result back.
          - `page_age` (string) **nullable** — Page-age metadata, when available; may be `null`.
          - `snippet` (string) **nullable** — DeepSeek extension. A plain-text summary of the result for display.
          - `site_name` (string) **nullable** — DeepSeek extension. The name of the site, or `null` when unknown.
          - `site_icon` (string) **nullable** — DeepSeek extension. The URL of the site icon, or `null` when unknown.
        - *oneOf* — Web search error
          - `type` (string) **required** — Possible values: [web_search_tool_result_error]
          - `error_code` (string) **required** — Possible values: [invalid_tool_input, unavailable, max_uses_exceeded, too_many_requests, query_too_long, request_too_large]. The reason the server-side search failed.
      - `kind` (Web tools capability (string)) — Possible values: [search, deep_search, read_link, image_search, deep_image_search]. DeepSeek extension on blocks produced by the web tools: `search` for web search, `deep_search` for deep thinking search, `read_link` for URL reading, and `image_search` or `deep_image_search` (during deep thinking search) for image search. Pass it back unchanged.
    - *oneOf* — Web fetch result block
      - `type` (string) **required** — Possible values: [web_fetch_tool_result]
      - `tool_use_id` (string) **required** — The ID of the associated `server_tool_use` block.
      - `content` (object) **required** — The fetched page, or the reason the fetch failed.
        - *oneOf* — Web fetch result
          - `type` (string) **required** — Possible values: [web_fetch_result]
          - `url` (string) **required** — The URL of the page.
          - `content` (object) **required** — The page as a text document.
            - `type` (string) — Possible values: [document]
            - `source` (object)
              - `type` (string) — Possible values: [text]
              - `media_type` (string) — Possible values: [text/plain]
              - `data` (string) — Always an empty string: the page text is not returned. For `read_link`, the page is carried in `signature`.
            - `title` (string) **nullable** — The page title.
          - `published_at` (string) **nullable** — DeepSeek extension, in place of `retrieved_at`. The publication time of the page, or `null` when unknown. For a link read from the user message, the date found on the page, in no fixed format; for a page opened during deep thinking search, an RFC 3339 timestamp.
        - *oneOf* — Web fetch error
          - `type` (string) **required** — Possible values: [web_fetch_tool_result_error]
          - `error_code` (string) **required** — Possible values: [url_not_accessible, url_not_allowed, unavailable]. The reason the fetch failed. See the [Web Tools Guide](../guides/web_tools.md#response-blocks).
      - `kind` (Web tools capability (string)) — Possible values: [search, deep_search, read_link, image_search, deep_image_search]. DeepSeek extension on blocks produced by the web tools: `search` for web search, `deep_search` for deep thinking search, `read_link` for URL reading, and `image_search` or `deep_image_search` (during deep thinking search) for image search. Pass it back unchanged.
      - `signature` (string) — DeepSeek extension. Present on successful `read_link` results: the page that was read, encrypted. Pass it back unchanged to restore the page into the context.
- *oneOf* — content_block_delta
  - `type` (string) **required** — Possible values: [content_block_delta]
  - `index` (integer) **required** — Possible values: >= 0. Zero-based index of the content block.
  - `delta` (object) **required**
    - *oneOf* — Text delta
      - `type` (string) **required** — Possible values: [text_delta]
      - `text` (string) **required** — Append this text to the current text block.
    - *oneOf* — Thinking delta
      - `type` (string) **required** — Possible values: [thinking_delta]
      - `thinking` (string) **required** — Append this text to the current thinking block.
    - *oneOf* — Signature delta
      - `type` (string) **required** — Possible values: [signature_delta]
      - `signature` (string) **required** — Signature for the completed thinking block.
    - *oneOf* — Tool input delta
      - `type` (string) **required** — Possible values: [input_json_delta]
      - `partial_json` (string) **required** — A fragment of the tool input JSON. Concatenate all fragments for this block, then parse the JSON after content_block_stop.
    - *oneOf* — Citations delta
      - `type` (string) **required** — Possible values: [citations_delta]
      - `citation` (object) **required** — A source cited by the answer. Returned with the web tools.
        - `type` (string) **required** — Possible values: [web_search_result_location]
        - `url` (string) **required** — The URL of the cited source.
        - `title` (string) **nullable** — The title of the cited source, or `null` when unknown.
        - `encrypted_index` (string) — Always an empty string.
        - `cited_text` (string) — The answer text of the current text block up to this citation. Unlike the Anthropic API, it is not text quoted from the source.
- *oneOf* — content_block_stop
  - `type` (string) **required** — Possible values: [content_block_stop]
  - `index` (integer) **required** — Possible values: >= 0. Zero-based index of the content block.
- *oneOf* — message_delta
  - `type` (string) **required** — Possible values: [message_delta]
  - `delta` (object) **required**
    - `stop_reason` (string) **required** — Possible values: [end_turn, max_tokens, stop_sequence, tool_use, refusal]. The final reason generation stopped.
    - `stop_sequence` (string) **nullable** **required** — The matched stop sequence, or null when no stop sequence was matched.
    - `stop_details` (object) **nullable** — Present when the model content safety review refuses the response (`stop_reason` is `refusal`). See the [Model Content Safety Guide](../guides/safety.md#handling-refusals).
      - `type` (string) **required** — Possible values: [refusal]
      - `category` (string) **nullable** — Always `null`.
      - `explanation` (string) **nullable** — Names the blocked images when images in the request fail the review; otherwise `null`.
    - `title` (string) — DeepSeek extension. The conversation title, present only when the request enabled `title` and a title was generated.
  - `usage` (object) **required**
    - `input_tokens` (integer) **required** — Possible values: >= 0. Input tokens not served from the context cache. Total input tokens equal input_tokens + cache_read_input_tokens + cache_creation_input_tokens.
    - `cache_creation_input_tokens` (integer) **required** — Possible values: [0]. Always 0. Anthropic-style cache creation is not used; context caching is automatic.
    - `cache_read_input_tokens` (integer) **required** — Possible values: >= 0. Input tokens served from the context cache.
    - `output_tokens` (integer) **required** — Possible values: >= 0. Generated output tokens, including thinking tokens when thinking is enabled. In message_delta this is the cumulative count, not an increment.
    - `output_tokens_details` (object) — Breakdown of `output_tokens`. Present when thinking is enabled or `safety_check` is `high`.
      - `thinking_tokens` (integer) — Possible values: >= 0. Thinking tokens, already included in `output_tokens`.
      - `safety_tokens` (integer) — Possible values: >= 0. DeepSeek extension. Tokens of the safety review, already included in `output_tokens`. Present only when `safety_check` is `high`.
    - `service_tier` (string) **required** — Possible values: [standard]
    - `server_tool_use` (object) — Server-side web search and fetch counts, separate from token usage. Present only when at least one of the counts is greater than zero; otherwise omitted. All fields are present when this object is returned. Read the final message's usage for non-streaming responses or the final message_delta.usage for streaming responses. These counts are cumulative, not deltas. See [Server tool usage](../guides/anthropic_api.md#server-tool-usage).
      - `web_search_requests` (integer) **required** — Possible values: >= 0. Number of server-side web search attempts, including failed attempts and attempts exceeding `max_uses`.
      - `tool_search` (integer) **required** — Possible values: >= 0. Number of successful server-side web searches that returned nonempty results.
      - `web_fetch_requests` (integer) — Possible values: >= 0. With the web tools. Number of fetch result blocks in the response, including errors. For display only.
      - `tool_fetch` (integer) — Possible values: >= 0. With the web tools. Number of page fetches.
      - `tool_image_search` (integer) — Possible values: >= 0. With the web tools. Number of image searches.
- *oneOf* — message_stop
  - `type` (string) **required** — Possible values: [message_stop]
- *oneOf* — ping
  - `type` (string) **required** — Possible values: [ping]

### 400 (Bad request)

Invalid request, for example an empty `messages` array or unpaired tool results. Errors use the Anthropic structure `{type: "error", error: {type, message}}`, where `error.type` follows the HTTP status: `invalid_request_error` (400, 422), `authentication_error` (401), `billing_error` (402), `permission_error` (403), `not_found_error` (404), `request_too_large` (413), `rate_limit_error` (429), `timeout_error` (408, 504), `overloaded_error` (503) and `api_error` (500 and others). See [Error Codes](../quick_start/error_codes.md) for the causes of each status.

**Schema**

- `type` (string) **required** — Possible values: [error]. Always `error`.
- `error` (object) **required**
  - `type` (string) **required** — The error type, such as `invalid_request_error` or `rate_limit_error`.
  - `message` (string) **required** — A description of the error.

**Example**

```json
{
  "type": "error",
  "error": {
    "type": "invalid_request_error",
    "message": "messages: at least one message is required"
  }
}
```

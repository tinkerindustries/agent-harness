# DeepSeek API documentation (vendored)

Local mirror of <https://api-docs.deepseek.com/>, converted to Markdown.

- Fetched: 2026-12-15
- Pages: every URL in the site's `sitemap.xml`, plus the pages below that the
  sitemap no longer lists.
- Each file carries `source:` frontmatter pointing at the page it came from.

On the 2026-12-15 refresh every page was re-fetched and re-converted by script,
and a second run against the written mirror reproduced every page byte for
byte. A diff on any page is therefore an upstream edit rather than a conversion
artefact. The `fetched:` date is the date of the last comparison, not of the
last edit.

The refresh covers three releases. On 2026-10-17 `deepseek-flash` moved to
DeepSeek-V4.1-Flash-1017 and DeepSeek opened its search API
(`news/news261017.md`). On 2026-11-13 DeepSeek released its application APIs:
hosted web search and URL reading (`deepseek_web_search`, `deepseek_read_url`),
file parsing and OCR, speech to text, text to speech, model content safety and
conversation titles (`news/news261113.md`, `guides/web_tools.md`). On
2026-12-14 `deepseek-flash` moved to DeepSeek-V4.1-Flash-1214, which makes more
use of parallel tool calls and improves computer use (`news/news261214.md`,
`guides/computer_use.md`). The model name, the calling method and the prices
are unchanged by both model updates. The API reference pages gained the new
request fields (`safety_check`, `title`, the web tools, `server_tool_calls`)
and tighter bounds, and `guides/tool_calls.md` gained a section on deferred
tool loading.

`news/news1226.md` and `news/news251201.md` are no longer re-converted. Both
URLs are still in the sitemap and still answer 200, but they render the docs
root, so converting one would replace the announcement with a copy of
`index.md`. `RETIRED` in the refresh script skips them and the mirror keeps the
posts.

Some pages here are no longer in the sitemap. The refresh fetches each of them
at its own address. `api/deepseek-api.md` is still served and is refreshed
as usual. Most of the agent-integration guides now serve a redirect to
DeepSeek's `awesome-deepseek-agent` repository on GitHub. The refresh follows
the redirect and converts the guide's raw Markdown from there, and the page's
`source:` names the GitHub file. The `api_samples/`
pages and `guides/coding_agents.md` now answer 404; the refresh reports them
as gone and keeps the copy here. The refresh script's output names which page
is in which group.

DeepSeek publishes no OpenAPI spec and no docs source repository, so this is
converted from the rendered site. Internal links are rewritten to relative
`.md` paths; links off-site stay absolute.

Images live in `_img/`, except those over the cap `IMAGE_CAP` sets in the
refresh script. A page links those at their address on the docs site, which
keeps release-post GIFs of several megabytes out of the repository.

The schemas under `api/` are served in the HTML, inside collapsible widgets whose
markup does not flatten into readable Markdown. They are serialised into a nested
bullet list — `` `field` (type) **required** — description ``, with `oneOf` variants
as their own branch. The serialiser reproduces `api/get-user-balance.md` and
`api/list-models.md` byte for byte, which is how it was checked.

`faq.md` carries no content of its own — it redirects to a separate app on
`static.deepseek.com`, which is not mirrored here. It is hand-written and is not
re-converted on a refresh. The image token calculator at the foot of
`quick_start/token_usage.md` is interactive and likewise has no static content.

The prompt library rendered from `/data/prompts.json` rather than from page
markup. The page now answers 404 upstream. `/data/prompts.json` is still served, and
matched `_data/prompts.json` byte for byte on the 2026-12-15 refresh. All 13 prompts are captured in `prompt-library.md`, with the raw JSON
kept at `_data/prompts.json`. They are published in Chinese only; the site
serves the same file on both locales.

Files with an `.en.` in the name are our English translations, not upstream
content: `prompt-library.en.md` and `_data/prompts.en.json`. The translated JSON
keeps the upstream structure, so it is a drop-in substitute.

## Top level

- [Your First API Call](index.md)
- [Change Log](updates.md)
- [FAQ](faq.md)
- [Prompt Library](prompt-library.md)

## Quick start

- [Models & Pricing](quick_start/pricing.md)
- [Rate Limit & Isolation](quick_start/rate_limit.md)
- [Error Codes](quick_start/error_codes.md)
- [Token & Token Usage](quick_start/token_usage.md)

## Guides

- [Thinking Mode](guides/thinking_mode.md)
- [Tool Calls](guides/tool_calls.md)
- [Multi-round Conversation](guides/multi_round_chat.md)
- [Context Caching](guides/kv_cache.md)
- [JSON Output](guides/json_mode.md)
- [Chat Prefix Completion (Beta)](guides/chat_prefix_completion.md)
- [FIM Completion (Beta)](guides/fim_completion.md)
- [Using the Responses API](guides/responses_api.md)
- [Using the Anthropic API](guides/anthropic_api.md)
- [Vision](guides/vision.md)
- [Files API](guides/files_api.md)
- [Build a Chatbot](guides/build_a_chatbot.md)
- [Web Tools](guides/web_tools.md)
- [Search & Fetch](guides/search.md)
- [Model Content Safety](guides/safety.md)
- [Conversation Title](guides/conversation_title.md)
- [User Metadata Marker](guides/latest_reminder.md)
- [File Parsing](guides/document_parsing.md)
- [OCR](guides/ocr.md)
- [Speech to Text](guides/asr.md)
- [Text to Speech](guides/tts.md)
- [Computer Use](guides/computer_use.md)
- [Integrate with AI Tools](guides/coding_agents.md) (gone upstream)

## API reference

- [DeepSeek API](api/deepseek-api.md)
- [Chat Completions API](api/create-chat-completion.md)
- [Responses API](api/create-response.md)
- [Messages API](api/create-message.md)
- [FIM Completion API (Beta)](api/create-completion.md)
- [Lists Models](api/list-models.md)
- [Upload File](api/create-file.md)
- [List Files](api/list-files.md)
- [Retrieve File](api/retrieve-file.md)
- [Delete File](api/delete-file.md)
- [Get User Balance](api/get-user-balance.md)
- [Search](api/search.md)
- [Fetch](api/fetch.md)
- [OCR](api/ocr.md)
- [Speech to Text](api/asr.md)
- [Text to Speech](api/tts.md)

## API samples (gone upstream)

- [chat_curl](api_samples/chat_curl.md)
- [chat_nodejs](api_samples/chat_nodejs.md)
- [chat_python](api_samples/chat_python.md)
- [thinking_mode_api_example_non_streaming](api_samples/thinking_mode_api_example_non_streaming.md)
- [thinking_mode_api_example_streaming](api_samples/thinking_mode_api_example_streaming.md)
- [thinking_mode_api_example_tool_call](api_samples/thinking_mode_api_example_tool_call.md)
- [thinking_mode_api_example_tool_call_output](api_samples/thinking_mode_api_example_tool_call_output.md)

## Agent integrations

- [Claude Code](quick_start/agent_integrations/claude_code.md)
- [Codex](quick_start/agent_integrations/codex.md)
- [OpenCode](quick_start/agent_integrations/opencode.md)
- [OpenClaw](quick_start/agent_integrations/openclaw.md)
- [Hermes Agent](quick_start/agent_integrations/hermes.md)
- [Qoder](quick_start/agent_integrations/qoder.md)
- [Reasonix](quick_start/agent_integrations/reasonix.md)
- [WorkBuddy/CodeBuddy](quick_start/agent_integrations/workbuddy.md)

Moved upstream to <https://github.com/deepseek-ai/awesome-deepseek-agent>, and
refreshed from there:

- [GitHub Copilot](quick_start/agent_integrations/github_copilot.md)
- [GitHub Copilot CLI](quick_start/agent_integrations/copilot_cli.md)
- [Crush](quick_start/agent_integrations/crush.md)
- [Kilo Code](quick_start/agent_integrations/kilo_code.md)
- [AstrBot](quick_start/agent_integrations/astrbot.md)
- [Deep Code](quick_start/agent_integrations/deepcode.md)
- [Langcli](quick_start/agent_integrations/langcli.md)
- [nanobot](quick_start/agent_integrations/nanobot.md)
- [Oh My Pi](quick_start/agent_integrations/oh_my_pi.md)
- [Pi](quick_start/agent_integrations/pi_mono.md)

## News / release notes

- [DeepSeek-V4.1-Flash-1214: More Autonomy, Less Effort](news/news261214.md)
- [The full DeepSeek App experience, now via API](news/news261113.md)
- [DeepSeek-V4.1-Flash-1017: Wish-Driven Programming Made Real](news/news261017.md)
- [DeepSeek-V4.1-Flash: Smarter, Faster, More Efficient](news/news260910.md)
- [DeepSeek-V4-Flash-Vision-Exp Release](news/news260821.md)
- [DeepSeek-V4-Pro GA Release](news/news260813.md)
- [DeepSeek V4 Preview Release](news/news260424.md)
- [DeepSeek-V3.2 Release](news/news251201.md)
- [Introducing DeepSeek-V3.2-Exp](news/news250929.md)
- [DeepSeek-V3.1-Terminus](news/news250922.md)
- [DeepSeek-V3.1 Release](news/news250821.md)
- [DeepSeek-R1-0528 Release](news/news250528.md)
- [DeepSeek-V3-0324 Release](news/news250325.md)
- [DeepSeek-R1 Release](news/news250120.md)
- [Introducing DeepSeek App](news/news250115.md)
- [Introducing DeepSeek-V3](news/news1226.md)
- [DeepSeek V2.5: The Grand Finale](news/news1210.md)
- [DeepSeek-R1-Lite-Preview](news/news1120.md)
- [DeepSeek-V2.5](news/news0905.md)
- [Context Caching on Disk](news/news0802.md)
- [DeepSeek API Upgrade](news/news0725.md)

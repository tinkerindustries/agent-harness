# DeepSeek Harness against this harness: what each sends deepseek-flash

Investigated 2026-12-15, after DeepSeek moved `deepseek-flash` to
DeepSeek-V4.1-Flash-1214. The question was what DeepSeek's advice to "upgrade
to DeepSeek Harness v0.2.1-rc.1 or later for the best experience with the new
model" means for this harness.

[DSH-COMPARISON.md](../DSH-COMPARISON.md) compares the two harnesses'
architecture at dsh 0.1.0-rc.5. This report covers the model-facing surface:
the request, the system prompt, the tool array and where context lands in the
message array.

Claims are marked **observed** (read in code, docs or release notes) or
**inferred**. dsh citations are at tag `dsh-v0.3.0-rc.2` unless a tag is
named.

## Where the advice comes from

- The "upgrade to DeepSeek Harness v0.2.1-rc.1" line is in the 1017
  announcement, dated 2026-10-17
  (`third_party/deepseek-docs/news/news261017.md:15`). The 1214 announcement
  names no dsh version. It lists DeepSeek Harness as one of the frameworks
  that support computer use (`third_party/deepseek-docs/updates.md`)
  (**observed**).
- dsh tagged `dsh-v0.2.1-rc.1` on 2026-10-17 (commit `1600d8a`, dated
  2026-10-16) (**observed**).
- dsh's "Add support for DeepSeek-V4.1-Flash-1017" is in `dsh-v0.2.1-rc.2`.
  The commits between rc.1 and rc.2 only append "1017" to the bundled model's
  display name, revert that, and show a temporary "1017" badge in the web UI
  (`7d844abc8`, `32efe36a4`, `3c937cd0b`). One unrelated commit adds DeepSeek
  Search and Fetch behind a settings switch (`fda98dadd`) (**observed**).
- dsh made no request change for the model. The likely reading is that
  DeepSeek tuned the model against what dsh sends from 0.2.1-rc.1 onward
  (**inferred**). Nothing in dsh's source or DeepSeek's docs states this.
- dsh's request body did not change between 0.2.1-rc.1 and the 1017 date. If
  the version matters, the cause is earlier: the switch to the Messages API,
  in-history system updates, or the argument-order hints (**inferred**).

dsh's release notes from 0.2.1-alpha.1 to 0.3.0-rc.2 are mostly about UI,
plugins, code review, subagents and computer use. Notes that touch the model
(**observed**):

| Tag | Note |
| --- | --- |
| 0.2.1-alpha.5 | "align model identity prompts across SDK, Web, and headless profiles" |
| 0.2.1-rc.1 | in-conversation system prompt updates and dynamic tool additions on pi-ai routes; per-model reasoning levels in the UI |
| 0.2.1-rc.2 | "Add support for DeepSeek-V4.1-Flash-1017" (display name and badge only) |
| 0.2.2-rc.1 | "Reuse existing context-prefix caches for new model requests when the system prompt is unchanged"; "Activate tools conditionally per step with consistent model declarations" |
| 0.2.2-rc.5 | "DeepSeek models use DeepSeek server-side search with no per-search charge" |
| 0.2.3-alpha.1 | "Update system instructions incrementally by source and rebuild them after compaction"; optional on-demand MCP tool loading |
| 0.3.0-rc.1 | "DeepSeek Messages and pi-ai adapters retry requests with invalid tool arguments"; "Fix missing system-reminder markers on injected time readings" |
| 0.3.0-rc.2 | computer use enabled from built-in plugin configuration; a `cua-mcp` profile template |

## Method

dsh was cloned into `/tmp/dsh-src/repo` and read without running anything.
Code was read at three points: commit `47f9438` (0.1.0-rc.5, which has no tag),
tag `dsh-v0.2.1-rc.1` (`1600d8a`) and tag `dsh-v0.3.0-rc.2` (`3c8592f`).
"Standard preset" means `packages/bundle/web-app/presets/standard.patch.yml`,
the default (`packages/bundle/web-app/cordis.patch.yml:714`, `default:
standard`) (**observed**).

dsh commits a captured model-facing surface for the standard preset:
`snapshots/web/fresh-round-trip/system-prompt.expected.md` (the rendered
system prompt) and `tool-schemas.expected.json` (the tool array). Both exist at
0.2.1-rc.1 and 0.3.0-rc.2, and the tag-to-tag diffs below use them. The fixture
names the model `deepseek-v4-flash` because it was recorded under the old id. A
live session would interpolate `deepseek-flash` (**inferred**).

Three claims were checked by hand in the clone after the comparison:

- `PUBLIC_BASE_URL = 'https://api.deepseek.com/anthropic'` at 0.2.1-rc.1
  (`packages/llm/llm-deepseek/src/config.ts:115`).
- The grep schema is `pattern`, `path` and `include`, with `pattern`
  required. The bash schema lists `description` then `command`, both
  required. Both come from `tool-schemas.expected.json` at 0.3.0-rc.2.
- read and grep declare `isConcurrencySafe` (`read.ts:159`, `grep.ts:303`).
  tool-bash declares none, and the pipeline schedules a tool without it as
  exclusive (`packages/core/tools/src/pipeline.ts:173`).

## (a) Request parameters

### dsh

dsh at 0.2.1-rc.1 and 0.3.0-rc.2 uses the Anthropic Messages API only:
`https://api.deepseek.com/anthropic` + `/v1/messages`
(`packages/llm/llm-deepseek/src/config.ts:125`, `messages-api.ts:14-17`,
`adapter.ts:130,151`). At `47f9438` it used Chat Completions at
`https://api.deepseek.com` with `reasoning_effort` (`serialize.ts:151-186`,
`index.ts:104`). It became Messages-only in `99e22ebbeb` (2026-09-20)
(**observed**).

The body is built at `serialize.ts:147-167`. That code is the same at
0.2.1-rc.1, lines 147-168 (**observed**):

- `thinking: {type: "enabled"}`, plus `output_config: {effort}`. Effort is
  `options.reasoningEffort`, then the configured default, then `'high'`
  (`:147,155-156`). The allowed values are off, low, high and max.
- `max_tokens` is `options.maxTokens ?? model.maxTokens ??
  connection.maxTokens` (`:154`). The default is 256,000 (`defaults.ts:10`),
  and the core loop sets no `maxTokens` of its own.
- `temperature` is sent only when a caller sets it (`:158`). The core agent
  loop sets none. Only experimental packages do (grep).
- `system` is one top-level string (`:151,157`).
- `tools` are `{name, description, input_schema, defer_loading?}`
  (`:160-166`).
- No `tool_choice` and no parallel setting is sent. DeepSeek's Messages guide
  says `disable_parallel_tool_use` is ignored
  (`third_party/deepseek-docs/guides/anthropic_api.md:146`).
- The tool array is sorted alphabetically unless `toolOrder` is configured
  (`packages/core/system-prompt/src/index.ts:281-300,336-340`).
- Headers: `anthropic-version`, `x-deepseek-harness-user-id`,
  `x-deepseek-harness-session-id`, `x-deepseek-harness-compact` on compaction
  requests, and the beta header `mid-conversation-tool-changes-2026-07-01`
  when tool add or remove blocks are present (`adapter.ts:145-163`,
  `messages-api.ts:7`).

DeepSeek extensions (**observed**, by grep):

- dsh sends no `latest_reminder` role, `safety_check`, `server_tool_calls`,
  `deepseek_web_search` or `title`. A test asserts that `safety_check` is
  absent (`llm-deepseek/tests/loader-composition.spec.ts:378`).
- It merges two telemetry fields into the body: `dsh_session_log`, an
  incremental session-event log
  (`packages/session/session-log-deepseek/src/types.ts:116-120`), and
  `dsh_plugin_packages` (`plugin-package-inventory-deepseek/src/types.ts:15-18`).
  Uploads appear limited to official or operator-listed hosts
  (`session-log-deepseek/src/custom-endpoints.ts`); this was inferred from
  the file's purpose and not traced. Neither field is model-facing
  (**inferred**).
- A `latest-reminder` plugin exists. It writes a user-role
  `<system-reminder>` line, not the wire `latest_reminder` role
  (`packages/context/latest-reminder/src/index.ts:56-61`). Only the `chat`
  preset mounts it (`web-app/presets/chat.patch.yml:17`).

### This harness

It uses the Responses API, `POST /responses`
(`internal/deepseek/responses.go:43-51`). The body is `model`,
`instructions` (the system prompt), `input` items, `reasoning.effort`,
`max_output_tokens`, `tools` (flat `{type, name, description, parameters}`)
and `stream` (`responses.go:84-94,113-127`) (**observed**).

- Thinking is always on (`internal/stdiosession/server.go:890`).
- Effort defaults to `high` (`server.go:1484-1488`, `responses.go:101-109`).
  The advertised efforts are low, high and max
  (`internal/deepseek/modelinfo.go:25-27`).
- `max_output_tokens` is the parent's `max_output_tokens`, and is otherwise
  absent (`server.go:891`, `responses.go:48`). It is doubled on a
  reasoning-starved retry (`internal/session/turn.go:383`).
- No `temperature`, no `tool_choice` (`responses.go:38-39`) and no
  `parallel_tool_calls`, which DeepSeek ignores anyway
  (`third_party/deepseek-docs/guides/responses_api.md:136`). No DeepSeek
  extensions.
- The tool array is in definition order
  (`internal/tools/definitions.go:31-122,329-330`).

### Differences

- API surface: Messages against Responses.
- `max_tokens`: dsh sends 256,000. This harness omits it unless the parent
  sets it, which leaves DeepSeek's effort-dependent default.
- Tool order: alphabetical against definition order.
- dsh's extra headers and telemetry fields.

Thinking on, effort default `high`, no temperature and no `tool_choice` are
the same in both.

## (b) System prompt

### dsh

The prompt is assembled from sections that plugins contribute, ordered by a
central table (`packages/core/system-prompt/src/index.ts:192-228`) and joined
with blank lines (`:346-359`). The rendered standard prompt is about 6.6 KB
(`snapshots/web/fresh-round-trip/system-prompt.expected.md`) (**observed**).

It opens with two identity lines:

- "You are an AI agent powered by DeepSeek Harness." (`index.ts:520-524`)
- "You are a coding agent powered by the {{model}} model."
  (`standard.patch.yml:14`)

Then come terse rules, one per tool (**observed**):

- `@` path handling.
- "Check the [exit code: N] marker on every bash result; investigate failures
  before moving on." (`shell/tool-bash/src/index.ts:323`)
- "Use the read tool — not shell commands like cat, sed, head, or tail — to
  inspect text files..." (`fs/tool-fs/src/read.ts:99`)
- Read before write or edit (`write.ts:69`, `edit.ts:82`).
- When to prefer `apply_patch` (`apply-patch.ts:24`).
- "Use the glob tool — not shell find" (`tool-fs-search/src/glob.ts:327`).
- "Use the grep tool — not shell grep or rg" (`grep.ts:290`).
- Background jobs: "do not busy-poll or sleep".
- Rules for web, goals, schedules, workflows, `present` and file-link
  formatting.
- Lines for checkouts and the web GUI.

Parallel guidance. The only instruction to run things together is about
subagents (**observed**):

> "Start independent delegations with `subagent` or `subagent_fork` together
> in one assistant message and continue useful work while they run. The
> concurrency limit of all the subagents is 8. When only waiting for their
> results remains, end your turn instead of sleeping or polling..."
> (`packages/subagent/tool-subagent/src/index.ts:225`)

A grep of the core, fs, shell and context packages finds no instruction to
batch read, grep, glob or bash calls (**observed**).

Argument-order hints arrived in `4166dbd140` (2026-09-30, "guide argument
generation order"), and bash's schema now lists `description` before
`command` (**observed**):

- "Provide `description` before `command` in the arguments."
  (`tool-bash/src/index.ts:133`)
- "Provide `file_path` before `old_string` and `new_string`" (edit)
- "Provide `file_path` before `content`" (write)

Execution. dsh runs up to 10 concurrency-safe calls from one message at once
(`packages/core/tools/src/batch.ts`, `DEFAULT_MAX_PARALLEL_TOOL_CALLS = 10`).
read and grep opt in. bash does not, so each bash call runs exclusive, in
model order (**observed**).

### This harness

The system prompt is `internal/session/prompt.go:35-38` (preamble) plus an
inventory and a fragment table (`:223-449`). It is rendered for
deepseek-flash in `internal/session/testdata/prompt_deepseek_flash.golden.txt`
(**observed**).

- It says "You are a headless coding agent" and names neither the model nor
  DeepSeek.
- It has an explicit batching rule (`prompt.go:241-249`):

  > "Send independent tool calls together in one message. Several read
  > calls, a grep beside a glob, bash commands that do not depend on each
  > other — batched, they run concurrently and cost one round trip instead
  > of five..."

- Every call in a message dispatches concurrently, bash included. Only calls
  that rewrite the same file are serialised
  (`internal/session/tooldispatch.go:20-43`).

### Differences

- Identity: dsh names DeepSeek Harness and the model. This harness names
  neither.
- Coverage: dsh has many terse per-tool rules. This harness has fewer.
- Parallel calls: this harness asks for batched calls in general and runs bash
  concurrently. dsh asks for it only for subagents, and runs bash exclusive.
- Argument order: dsh has hints. This harness has none.

## (c) Default tool set (standard preset, native mode)

dsh defaults to native tools, not PTC (`run_code`): `tool-registry-native` is
mounted and `tool-registry-ptc` is `disabled: true`
(`packages/bundle/base/cordis.patch.yml:544-549`). At 0.2.1-rc.1 the mode is
the schema default, native, unless `DSH_TOOLS_MODE` is set
(`web-app/cordis.patch.yml:32-38` at that tag) (**observed**).

dsh's tools at 0.3.0-rc.2, from the snapshot, alphabetical (**observed**):
apply_patch, ask_user_question, bash, cordis_inspect, create_goal, edit,
get_goal, glob, grep, job_kill, job_list, job_output, list_agents,
list_subagent_models, plugin_manager, present, read, read_image,
schedule_create, schedule_edit, schedule_list, schedule_view, send_message,
skill, subagent, subagent_fork, todo_write, update_goal, wait_agent,
web_fetch, web_search, workflow, write.

This harness's DeepSeek array: read, write, edit, apply_patch, bash,
job_output, job_kill, job_list, glob, grep, web_fetch
(`internal/tools/definitions.go:31-122`, hosted array `:329-330`)
(**observed**).

| Tool | dsh arguments | This harness's arguments |
| --- | --- | --- |
| read | file_path, offset, limit | same |
| write | file_path, content, sandbox_permissions, justification | file_path, content |
| edit | file_path, old_string, new_string, replace_all, sandbox_permissions, justification | file_path, old_string, new_string, replace_all |
| apply_patch | input, sandbox_permissions, justification | input |
| bash | description (required), command (required), timeoutMs, workdir, run_in_background, sandbox_permissions, justification | command (required, listed first), timeoutMs, description (optional), run_in_background, workdir |
| grep | pattern, path, include. Returns matching lines with line numbers, up to 250 | Claude Code's shape: pattern, path, glob, type, output_mode (default files_with_matches), -i, -n, -A, -B, -C, multiline, head_limit (`definitions.go:105-122`) |
| glob | pattern, path. Up to 100 paths, newest first | pattern, path |
| web_fetch | url | url, prompt (`definitions.go:186-190`) |
| job_output | (not compared) | adds `filter` |

### Differences

- grep differs most, in both its schema and its default output (matching
  lines against file paths).
- bash differs in argument order and in whether `description` is required.
- web_fetch takes a `prompt` here.
- This harness has no todo_write, web_search, read_image, subagent, skill,
  goal or ask-user tools.

## (d) Where tool results and context land

### dsh

- Tool results are user-role `tool_result` blocks, moved to the front of their
  user turn (`serialize.ts:121,143`). Consecutive same-role messages merge
  into one wire message (`:125-128`) (**observed**).
- Context arrives as separate user-role text, each piece wrapped in
  `<system-reminder>` (**observed**):
  - runtime context (cwd, sandbox, approval, subagent delegation), sent only
    when it changes (`packages/core/agent-loop/src/runtime-context.ts:19,76-80`;
    `agent.ts:299-305,446-459`);
  - AGENTS.md and CLAUDE.md
    (`packages/context/agent-instructions/src/index.ts:515-524`,
    `render.ts:16-17`);
  - the skill catalogue;
  - a clock reading, at most every 10 minutes by default
    (`packages/context/time-context/src/index.ts:52,216-223`).
- Message order in the fresh snapshot: system prompt, user prompt, runtime
  context, skill catalogue, time context
  (`snapshots/web/fresh-round-trip/session.v4.jsonl`) (**observed**).
- dsh catalogues deepseek-flash as `systemPromptUpdate: 'in-history'` and
  `toolUpdate: 'addition-only'` (`llm-deepseek/src/models.ts:9-16`)
  (**observed**). So:
  - a changed system section goes out as a mid-conversation `role: "system"`
    message, after the preceding user or tool-result turn and before the next
    assistant turn (`serialize.ts:84-90,107-116,124`);
  - added tools are declared with `defer_loading: true` and activated by a
    `system` message carrying a `tool_addition` block (`serialize.ts:92-101`;
    `packages/llm/llm/src/content.ts:309-320`).
- Thinking blocks are replayed with their signatures on assistant turns
  (`serialize.ts:27-35`) (**observed**).

### This harness

- Tool results are `function_call_output` items
  (`internal/fold/fold.go:236-245`), and reasoning is replayed as a reasoning
  item ahead of the calls (`fold.go:150-160`) (**observed**).
- The opening user message carries the workspace, the CLAUDE.md block, the
  skill catalogue, the MCP block and the task. It has no date or time
  (`internal/session/prompt.go:610-637`) (**observed**).
- Steers are user items, or system items when flagged
  (`fold.go:263-278`). Background-exit notices are user items, held until
  tool outputs land (`fold.go:280-293`) (**observed**).
- Reminder cadences exist, but production uses none
  (`internal/promptvariant/reminders.go`, `NoReminders`) (**observed**).
- Nothing is framed as `<system-reminder>`, and there is no clock reading
  (**observed**).
- The system prompt and tool array are frozen for the session
  (`prompt.go:16-21`) (**observed**).

### Differences

- dsh tags every piece of injected context with `<system-reminder>`.
- dsh sends a periodic clock reading.
- dsh uses in-history `system` messages and `tool_addition` blocks on
  deepseek-flash.
- This harness puts all context in one plain opening user message and never
  updates the system prompt.

## (e) Changes between dsh versions

### 0.1.0-rc.5 (`47f9438`) to 0.2.1-rc.1 (**observed**)

- Chat Completions became Messages-only (`99e22ebbeb`, 2026-09-20).
- The `deepseek-flash` id and the in-history system-update capability arrived
  (`6a137ea702`, `bc5fd3b8dc`, 2026-09-10).
- Tool add and remove blocks and `defer_loading` arrived (`bc8c0dbf40`,
  2026-09-23).
- `low` effort arrived (`226600147e`).
- Argument-order hints arrived, and bash's `description` moved before
  `command` (`4166dbd140`).
- At `47f9438` the cwd sat in the system prompt
  (`agent-loop/tests/loop.spec.ts:272` at that commit). By 0.2.1-rc.1 it is a
  runtime-context user message.
- The read, write and edit argument names did not change.

### 0.2.1-rc.1 to 0.3.0-rc.2 (**observed**)

- The serializer and body barely changed. The diff only joins multiple system
  texts and drops empty ones (`git diff` on `serialize.ts`).
- `<system-reminder>` framing was added to runtime context (`ce85be0a44`,
  first in `dsh-v0.2.2-rc.2`) and to time context (`1f44b874a4`, first in
  `dsh-v0.2.3-alpha.3`). At 0.2.1-rc.1 both were plain user text.
- `apply_patch` joined the standard array, with its prompt rule (first in
  `dsh-v0.2.2-rc.1`).
- The read rule now names "cat, sed, head, or tail" and "a line range".
- The subagent guidance gained the concurrency limit and the "end your turn
  instead of sleeping or polling" sentence.
- fs-observation-policy (read-before-write enforcement) is mounted at
  0.2.1-rc.1 (`base/cordis.patch.yml:292-293` at that tag) and
  `disabled: true` at 0.3.0-rc.2 (`base/cordis.patch.yml:311-313`). The
  prompt dropped "(the default fs-observation-policy requires it)" to match.
- Tools removed: working_directory, exit_plan_mode (plan mode is now an
  isolated group), interrupt_agent, schedule_delete, schedule_update.
- Tools added: cordis_inspect, plugin_manager, list_subagent_models,
  wait_agent, schedule_edit, schedule_view.
- The schedule, subagent and send_message schemas changed. The read, write,
  edit, bash, grep and glob schemas did not.

## Differences most likely to matter for deepseek-flash here

1. **Bash concurrency.** dsh runs each bash call in a message on its own, in
   model order. This harness runs them concurrently. If the model, tuned in
   dsh, sends two dependent bash commands in one message (a `mkdir` and a
   write into the new directory, say), dsh gets them in order and this
   harness races them. 1214 sends more parallel calls, which makes this more
   likely (**inferred**; not yet seen in a session log).
2. **API surface.** If the model was tuned on dsh traffic, it saw
   Anthropic-format turns: `system`, `tool_result` blocks and signed thinking
   blocks. DeepSeek does not document how Responses items map onto the same
   internal template (**inferred**).
3. **grep.** dsh's grep returns matching lines. This harness's grep returns
   file paths by default. A model expecting lines may call grep again or fall
   back to bash (**inferred**).
4. **Injected context.** dsh frames context and the clock as user messages
   tagged `<system-reminder>`. This harness sends untagged text once, in the
   opening message.
5. **Identity lines.** dsh's prompt names DeepSeek Harness and the model. This
   matters only if the model keys behaviour to that header (**inferred**).
6. **Bash argument order.** dsh asks for `description` before `command` and
   requires it. This harness lists `command` first and makes `description`
   optional.
7. **`max_tokens`.** dsh sends 256,000. This harness leaves it to DeepSeek's
   default unless the parent sets it.
8. **Tool array.** dsh sends about 33 tools, sorted alphabetically. This
   harness sends 11 in definition order (**inferred** to matter, from how a
   tuned model sees its catalogue).

## What could not be determined

- Whether deepseek-flash was trained on dsh's prompts or traffic. Nothing
  states it.
- Why DeepSeek names 0.2.1-rc.1 in particular.
- How DeepSeek's server renders a Responses `function_call_output` or a
  mid-input `system` item, compared with Messages `tool_result` blocks and
  system turns.
- The exact live rendering of dsh's runtime-context text at each tag. Only
  the truncated snapshot form was read.
- Whether `dsh_session_log` reaches `api.deepseek.com` for API-key users. The
  host gating was inferred, not traced.
- dsh's headless CLI profile may use a different preset. This report compares
  the web and SDK `standard` preset, the declared default.

## Options

| Option | Cost | Effect |
| --- | --- | --- |
| Leave it | None | Nothing is known to be broken. |
| Run a message's bash calls one at a time, in model order, as dsh does | Small change in `internal/session/tooldispatch.go`; independent bash calls lose concurrency | Removes the race in difference 1. |
| Build a dsh-style prompt variant with `internal/promptvariant` (identity lines, bash `description` first, dsh-shaped grep) and compare it with the shipped prompt on real tasks against 1214 | Needs `DEEPSEEK_API_KEY` and some API spend; the shipped prompt and tool array stay frozen until the comparison says otherwise | Evidence for or against differences 3, 5 and 6. |
| Move DeepSeek sessions to the Messages API | Largest change; the Responses choice is argued in [DEEPSEEK-RESPONSES.md](../DEEPSEEK-RESPONSES.md) | Addresses difference 2, with no measurement yet saying it helps. |

## Recommendation

First check whether difference 1 happens. Look through recent DeepSeek
session logs for messages that carry more than one bash call where a later
call depends on an earlier one. If any turn up, run bash calls in model order.
The prompt variant comparison is the next step after that.

## Sources

- dsh repository: <https://github.com/deepseek-ai/deepseek-harness>, release
  notes for `dsh-v0.2.1-alpha.1` through `dsh-v0.3.0-rc.2`.
- DeepSeek's 1017 and 1214 announcements:
  `third_party/deepseek-docs/news/news261017.md`,
  `third_party/deepseek-docs/news/news261214.md`.

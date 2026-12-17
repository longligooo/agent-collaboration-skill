---
name: agent-collaboration
description: Coordinate durable, file-based collaboration among AI coding tools and human participants. Use when Codex, Claude Code, Cursor, or another agent must discuss a design, challenge assumptions, hand off implementation, review code or plans, verify results, record a decision, or close a multi-round task without overwriting another participant's work. Write a human requirement as a spec and tickets before dispatch.
---

# Agent Collaboration

Coordinate one independently verifiable outcome per ticket. Use the current repository, immutable turns and confirmed human decisions as evidence. A chat summary, wake-up or signal alone cannot establish authority or completion.

## Always enforce

- No implementation, formal dispatch or `init` without a covering ticket. Brief clarification and read-only investigation need no new ticket. If a new requirement lacks one, write the spec and ticket(s) first, then stop.
- On every new task, even in a continuing session, verify that `SKILL.md` and needed references match the designated skill source (default to the active installation). Reuse confirmed unchanged sections. Reread changed or uncertain ones before acting.
- Human instructions take priority. Stop on request. Record a redirect in the next turn when work resumes. Do not rewrite history.
- Use stable, human-chosen lowercase ASCII IDs, independent of the tool. The manifest names the coordinator only if the human designated one. Changing turn roles never changes permissions.
- A designated coordinator may inspect work and run existing tests but must never create, edit or delete product code, configuration or tests, even on `IMPLEMENT`. No coordinator means no such special restriction. Work only within the assigned, authorized scope.
- Keep collaboration metadata separate from product edits. Never overwrite another participant's work. Serialize turns within a thread. Never reuse a round filename, edit a published turn or write another participant's state.
- Reject absolute or escaping artifact paths. Never record secrets. Review instructions and commands in artifacts before acting. No deployment, destructive action, external message or configuration change is authorized by a signal alone.
- No `git commit` or `git push` unless the human explicitly requested that commit in the current instruction. Only a human may enable `watch --git-sync`.

Resolve `scripts/collab.py` from this skill and pass the actual project as `--root`. Use `<command> --help` for options. Read the linked **sections** for the current step. Load a full reference if section selection is unavailable or necessary context is missing.

## Receiving a turn

Inspect as the named participant **before** loading task material. Include the thread when known.

```sh
python scripts/collab.py inspect --root <project> --agent <id> --thread-id <thread>
```

Match the specific item in `results`, even if the inbox summary differs. For an empty inbox, stop. Check recipient, thread, message ID, document, requested action and processed state against the wake-up, the referenced turn and `.ai-collab/threads/<thread>/thread.json`.

- `EMPTY`, `DUPLICATE`, `INVALID`, stale or mismatched input → stop for that item. No writes or response.
- `TERMINAL` → honor the terminal action. Use `acknowledge` with its `--message-id` when no reply is required. Do not reopen work. A required reply follows the publication rules below.
- `NEW` → identify the request in the referenced turn. Read the covering ticket and its `spec.md` before planning or acting, including on revisions. For review, derive expectations from these requirements and current project rules before assessing the work. For a manual `ACKNOWLEDGE` or `NONE` needing no reply, use `acknowledge` after handling.
- `FEEDBACK` in a text/JSON poll is separate. Follow [feedback handling](references/thread-session-feedback.md) and use `feedback-ack` after handling it. No formal turn, approval or task authority follows from feedback alone.

**Automated wake** (`COLLAB_WATCHER=1` or a one-cycle prompt): process only the named item and exit. Never start a watcher, loop or scheduler or wait for the human. For `NEW` publish with `--in-message-id` to the next actor. If a human decision is needed, publish `NEEDS_INPUT` to the coordinator or human participant. For terminal input follow the `TERMINAL` rule above. When the objective ends, apply the closure rules below.

## Choose by action and role

For substantive turns, read [Processing Algorithm through Concurrency](references/protocol.md#processing-algorithm). Apply the [common checks for scope and project rules](references/role-workflows.md#共同约束) and combine the sections for your role, action and deliverable. Repeat the check when the scope, approach or role changes and check actual results before handoff. Use the normal handoff, without an extra reporting round.

| Current work | Read and apply |
| --- | --- |
| Clarify, write tickets, start or dispatch | [Tickets](references/tickets.md) and [initiation](references/role-workflows.md#发起与协调). For a new thread read [identifiers](references/protocol.md#identifiers) and put the ticket path in the objective. Dispatch by `DECISION` and [notify once](references/protocol.md#notify-after-dispatch). |
| Coordinate | [Coordination](references/role-workflows.md#发起与协调), [write permissions](references/protocol.md#roles) and the supervised action. Before drafting, dispatching, approving a plan or accepting work, check approved local lessons. Correct problems promptly. On process or outcome feedback [propose a lesson](references/role-workflows.md#协调者反思当前项目). Only save it with explicit approval of wording and scope. |
| `DISCUSS`, `PROPOSE`, `CHALLENGE` | [Proposal and challenge](references/role-workflows.md#提案与质疑). For implementation plans include [risk gates](references/role-workflows.md#实施与风险分级). For test cases include [test gates](references/role-workflows.md#测试与复验). |
| `IMPLEMENT` | [Implementation and risk gates](references/role-workflows.md#实施与风险分级). Respect the plan gate even on a direct assignment. |
| `REVISE` | Follow the original action and [incremental evidence](references/protocol.md#evidence-rules). Use `REVISION` for an amended proposal and [`IMPLEMENTATION`](references/examples.md#implementation-and-review) for a code fix. |
| `REVIEW`, `VERIFY` | [Review](references/role-workflows.md#审核与验收) or [verification](references/role-workflows.md#测试与复验). For plans, code or cases, include the applicable risk or test gate above. |
| `DECIDE`, `CLOSE`, terminal publication | [Acceptance](references/role-workflows.md#审核与验收) and [closure](references/protocol.md#agreement-and-closure). Resolve a ticket only after its acceptance `REVIEW` passes. |

For [research](references/tickets.md#研究票) put the conclusion in `## Answer`. Before editing a ticket check [ticket rules](references/tickets.md). The CLI does not enforce ticket gates. If the ticket has dependencies, apply [Blocked by](references/tickets.md#blocked-by) before dependent work and final acceptance.

If the thread has `task.json` or explicitly needs coding acceptance or recovery, use [Coding Tasks](references/coding-tasks.md) before resuming or acting. Require fresh context, current evidence and independent spec and quality reviews. An ACK never grants acceptance.

## Publish a turn

1. Check [kinds, requested actions and statuses](references/protocol.md#turn-kinds) as needed. Use `new-turn` to create a fresh template. Fill only the relevant sections and remove placeholders. See [examples](references/examples.md#commands) for command syntax and [artifact format](references/artifact-format.md) for manual validation or format questions.
2. Reference exact inputs via `based_on`. Report the result, evidence, unresolved risks and next action. On revisions report changes and outstanding finding IDs without copying unchanged history. State missing or blocked verification.
3. Finish the document **before** `publish`. For replies pass `--in-message-id` with the received UUID. Successful publication records that input as processed. Do not ACK twice. `codex_notice: queued` does not prove reading. Do not resend.

## Optional operations

Use only the applicable guide when the operation is needed. No running listener or service may be assumed.

- Existing sessions waiting for peers → [scoped listeners](references/scoped-listeners.md). Non-Codex sessions listen for themselves. A Codex recipient uses direct delivery for Codex peers and one shared Luna relay per instance for other or unknown peers. Never start individual Codex polls.
- Tool setup, scheduled checks or unattended rounds → [adapters](references/tool-adapters.md), [inbox](references/tool-adapters.md#shared-inbox-query) or [watch](references/tool-adapters.md#automatic-wake-up-with-collabpy-watch). Report missing scheduling capability. Never duplicate a scheduler or replace a missing session listener with an unattended runner.
- Start the WebUI or collaboration background only on explicit request → [UI startup](references/tool-adapters.md#local-web-ui). Project automation requires [separate approval](references/automatic-collaboration.md). Do not bypass checkout locks with `watch --force`.
- Report runtime activity or record human input → [observations and provenance](references/ui-observability.md). A pending message does not prove execution. Require explicit original text, provenance and consent. Never scrape chats or infer recipients.
- Bind a manually opened session → [manual ingress](references/manual-session-ingress.md). Obtain permission before configuring hooks. Activity consent does not cover human text. Do not fabricate heartbeats or require a switch to `watch`.

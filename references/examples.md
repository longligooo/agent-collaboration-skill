# Collaboration Examples

These sequences start only after the requirement is already a spec and a ticket. The thread objective names that ticket. See [Tickets](tickets.md).

## New And Known Collaborators

After dispatch, follow [Notify After Dispatch](protocol.md#notify-after-dispatch). For a new participant in a Chinese conversation, send one message such as

```text
你是协作者 frontend。请使用 agent-collaboration skill，加入仓库 /path/to/repo 的线程 config-redesign（配置改造）。先读 SKILL.md，再运行 python scripts/collab.py inspect --root /path/to/repo --agent frontend --thread-id config-redesign，并处理本轮 `CHALLENGE`。除非人类在当前指令明确要求，不要 git commit 或 git push。
```

For a known participant, use just the assignment, for example “协作线程「配置改造」(`config-redesign`) 已派给 backend，请执行 `REVIEW`。”

## Design Discussion

1. `lead`, the coordinator, publishes a `PROPOSAL` requesting `CHALLENGE` from `frontend`. `lead` does not edit product code.
2. `frontend` inspects the current architecture and publishes a `CHALLENGE` requesting `REVISE`.
3. `lead` publishes a `REVISION` requesting `REVIEW` from `backend`.
4. `backend` verifies the revised constraints and publishes a `DECISION` with `AGREED`. None of them commit unless the human explicitly asked for a commit.

## Implementation And Review

1. An implementer publishes an `IMPLEMENTATION` turn with the changed files and tests, requesting `REVIEW`. The turn does not include a commit unless the human explicitly requested one.
2. A reviewer publishes a `REVIEW` with stable finding IDs such as `P1-1` and `P2-3`.
3. The implementer publishes another `IMPLEMENTATION`, retaining every prior finding ID and its claimed disposition.
4. The reviewer re-runs targeted evidence and publishes `VERIFICATION` or another `REVIEW`.
5. The coordinator publishes `CLOSURE` only after blocking findings are closed or explicitly accepted by a human.

## Independent Verification

1. A proposer publishes a benchmark claim and requests `VERIFY`.
2. The verifier reconstructs the environment from repository artifacts, not the proposal's conclusion.
3. The verifier publishes commands, raw results, limitations, and a `READY` or `NEEDS_CHANGES` status.

## Human Redirect

1. Agents are discussing a database migration.
2. A human removes the migration from scope and asks for an API-only plan.
3. The active agent stops the old action, publishes a `REVISION` that records the human override, and requests a new `CHALLENGE` against the reduced scope.

## Duplicate Signal

1. After successful publication with `--in-message-id` or an explicit acknowledgement, a scanner encounters the processed ID again.
2. `collab.py inspect` returns `DUPLICATE` on the second scan.
3. The agent exits without creating a turn, modifying code, or rewriting state.

## Commands

Use the actual paths and IDs. These are separate examples for stages of an English-language thread. Use the declared ticket root when present. Pass `--coordinator` only when explicitly designated.

### Create the thread

```bash
python scripts/collab.py init \
  --root . \
  --thread-id config-redesign \
  --topic "Configuration redesign" \
  --objective "Ticket .ai-collab/tickets/config-redesign/issues/01-migration-plan.md: agree on and verify the configuration migration plan" \
  --coordinator lead \
  --participants lead frontend backend
```

After initialization the dispatcher creates and publishes the first `DECISION` turn. The next example assumes the participant subsequently received a proposal for challenge.

### Respond to a proposal

```bash
python scripts/collab.py new-turn \
  --root . \
  --thread-id config-redesign \
  --author frontend \
  --role challenger \
  --kind CHALLENGE \
  --status NEEDS_CHANGES \
  --requested-action REVISE \
  --based-on .ai-collab/threads/config-redesign/turns/round-0002-from-lead-proposal.md \
  --title "Configuration redesign challenge"
```

Complete the generated document before publishing. Use its actual filename, the next recipient and the incoming signal UUID.

```bash
python scripts/collab.py publish \
  --root . \
  --thread-id config-redesign \
  --agent frontend \
  --to lead \
  --document .ai-collab/threads/config-redesign/turns/round-0003-from-frontend-challenge.md \
  --requested-action REVISE \
  --in-message-id 550e8400-e29b-41d4-a716-446655440000
```

### Terminal input without a required reply

Use the terminal signal ID. Do not acknowledge a message twice.

```bash
python scripts/collab.py acknowledge \
  --root . \
  --thread-id config-redesign \
  --agent frontend \
  --message-id e4600fbf-38e4-41f1-b3bd-13e1cf0b7181
```

<a name="top"></a>

<h1 align="center">Agent Collaboration Skill</h1>

<p align="center"><strong>Hand off work between Codex, Claude Code and Cursor without copying chat history.</strong></p>

<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.fr.md">Français</a> · <a href="README.ko.md">한국어</a> · <a href="README.ja.md">日本語</a>
</p>

<p align="center">
  <a href="#readme-quick-start">Run the demo</a> · <a href="#readme-installation">Install</a> · <a href="#readme-validation">Benchmark</a> · <a href="#readme-reference">Reference</a>
</p>

Agents leave decisions, review findings and assignments in Markdown and JSON files in your project. Both sessions work from the same files, even when they use different tools.

<a name="readme-quick-start"></a>

## See a handoff in action

A reviewer catches a bug. A developer fixes it. Then the developer’s session restarts and sees the original assignment again. **Should it repeat the work?**

Try this local demo with Git and Python 3.9+. It runs a real regression check in a temporary project, without a model, an API key or a background service.

```sh
git clone https://github.com/longligooo/agent-collaboration-skill.git agent-collaboration
cd agent-collaboration
python benchmarks/demo.py
```

```text
lead -> scout      NEW
scout -> builder   NEW
builder restarts   DUPLICATE
lead inbox         NEW REVIEW
```

The developer has already answered. The lead still owes a review. A scheduler can check who needs to act before waking a model.

<a name="readme-installation"></a>

## Use it on your project

1. **Point your tools at [SKILL.md](SKILL.md).** Copy or link the cloned folder into `~/.agents/skills/agent-collaboration/` for Codex or `~/.claude/skills/agent-collaboration/` for Claude Code. In Cursor, reference its absolute path in a project rule. See [tool setup](references/tool-adapters.md).
2. **Open the same project in two sessions.** Both need access to the same working files, including the local `.ai-collab/` directory. Separate clones do not share this state automatically.
3. **Give each participant a stable name.** Try the following prompts on a small change you can verify.

<a name="readme-tickets"></a>

**Session 1 · lead**

> Use agent-collaboration. You are lead, the coordinator. Write a spec and one ticket for removing duplicate labels while preserving the order of first appearance. Require a regression test in the ticket. Stop after writing the ticket.

After checking the ticket, continue in the same session.

> Assign this ticket to builder in a new thread called label-order. Publish the assignment and review the result yourself. Do not edit product files or commit.

**Session 2 · builder**

> Use agent-collaboration. You are builder. Inspect label-order, read the ticket and spec, then implement and test the assigned change. Send evidence to lead for review. Do not commit.

Return to **lead** and ask it to inspect `label-order` and check the diff and test results against the ticket. For a manual session, a short wake-up prompt is enough. You need not copy the other chat’s answer.

<a name="readme-workflow"></a>

## What survives a restart?

| Question | Where to look |
| --- | --- |
| What did we agree to build? | The [spec and ticket](references/tickets.md), with the acceptance criteria and decisions. |
| What failed review? | Immutable Markdown turns with evidence and stable finding IDs. |
| Who acts next? | A JSON signal for the recipient and their own record of processed messages. |
| Can we accept this version? | The review and required tests. Optional [coding tasks](references/coding-tasks.md) bind evidence and independent reviews to the current work. |

Use separate threads for parallel work. Within one thread, publish in order. A recipient’s signal points to the latest turn. Acknowledging it does not approve the code.

<a name="readme-validation"></a>

## What we measured

We ran **54 small Python handoffs** with Codex subagents. Each group repeated nine tasks three times, with a fresh session between review and implementation. Both groups could leave files for the next agent.

| Outcome | Shared files | With skill |
| --- | ---: | ---: |
| Deliveries passing every hidden check | 27/27 | 27/27 |
| Seeded defects exposed by valid examples | 18/18 | 18/18 |
| Fresh sessions preserving earlier decisions | 9/9 | 9/9 |
| Duplicate assignments skipped without writes | 9/9 | 9/9 |
| Requests to relay missing information | 0 | 0 |
| Original review file unchanged¹ | 9/27 | 27/27 |

Each group passed **180/180 checks**. The experiment supplied the wake-ups. We observed no delivery-quality difference on these tasks and did not measure human time.

¹ In a follow-up audit, two plain-file batches combined the review and the delivery in one file. Their review sections remained. The skill kept each published review separate, so its original bytes could still be verified.

[Read the experiment and limitations](benchmarks/README.md) · [Recorded trials](benchmarks/results/observations.json) · [Recompute the table](benchmarks/score.py)

<a name="readme-automatic-multi-round-collaboration"></a>
<a name="readme-security-and-scope"></a>

## When you want automatic handoffs

Writing a file alone does not wake a chat. Start manually, then choose [existing-session delivery](references/scoped-listeners.md) or [unattended rounds](references/tool-adapters.md#automatic-wake-up-with-collabpy-watch). Check each tool’s permissions first. Keep secrets out of shared files. A message never grants permission to deploy, commit or push.

<a name="readme-reference"></a>

[Worked examples](references/examples.md) · [Role guide](references/role-workflows.md) · [Protocol](references/protocol.md) · [File formats](references/artifact-format.md) · [MIT license](LICENSE)

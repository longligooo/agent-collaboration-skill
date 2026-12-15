# Can a new coding session finish the job?

We tested what happens when the reviewer and implementer cannot see each other’s chat. Could a new session finish from files, apply late decisions and skip a repeated assignment?

**Both approaches completed all 27 deliveries.** A capable team using ordinary shared files did just as well on these small problems. The skill supplied a consistent way for a program to tell which participant still owed a review. The experiment did not measure time or money saved.

## Results

Run date 2026-12-14 · Windows · Python 3.12.14 · Skill [8e23215](https://github.com/longligooo/agent-collaboration-skill/commit/8e232152733fa894a74134909646536b6d53a0e6)

| Observation | Plain files | With skill |
| --- | ---: | ---: |
| Deliveries passing every hidden check | 27/27 | 27/27 |
| Hidden checks passed, including input preservation | 180/180 | 180/180 |
| Builder requests for a missing decision | 0/27 | 0/27 |
| Valid failing examples covering individual seeded faults | 18/18 | 18/18 |
| Invalid counterexamples | 0/36 | 0/36 |
| Partial tasks completed with earlier behavior and latest decision intact | 9/9 | 9/9 |
| Duplicate notifications skipped with no observed file change | 9/9 | 9/9 |
| Original review file still byte-identical after delivery (exploratory) | 9/27 | 27/27 |

[All observations and submitted functions](results/observations.json) · [Summary by group and task family](results/summary.json)

### What the differences mean

- **Routing.** After delivery, the CLI returned `DUPLICATE` for both prior recipients and `NEW` with action `REVIEW` for the lead in 27/27 skill projects. This check is specific to this protocol. A watcher can use it before waking another agent. The [demo](demo.py) shows one such transition. We did not evaluate an alternative scheduler.
- **History.** After seeing two approaches to note-taking, we compared the SHA-256 of the reviewer’s handoff before and after implementation. We used the published review turn where available, otherwise the reviewer’s Markdown or text notes. One plain-file batch wrote separate delivery notes. Two combined the review and delivery in `HANDOFF.md`, retaining a review section in all 18 changed files. The comparison measures file stability only. It cannot establish lost information. The skill’s publication helper creates a separate turn by design.
- **Human effort.** One explicit builder `ASK` or `ASK.txt` per task triggers one simulated relay of the predefined answer. The initial brief, approved changes, launch of each session and collection of statuses were supplied by the experiment. We did not count those as user actions. We never observed a request. This gives no estimate of active human time, supervision, message-forwarding effort or end-to-end autonomy. A task with a failed check cannot earn autonomous success even if it never asks for help.

## Experiment design

We used fresh Codex subagent sessions with the same inherited model settings, no prior conversation, and local tools. No vendor comparison was made. We did not collect a separate model build ID, reasoning-token counts, billing data or timing telemetry. The lead was scripted. The reviewers and builders were live model sessions.

Each group ran three batches. A reviewer worked on nine isolated projects in one session. A different builder worked on the same nine projects without the reviewer’s chat. A third fresh session received the three coordination assignments again. That makes **18 sessions, 54 project handoffs and 18 follow-up notifications**. A batch shares a session, so these are nine distinct tasks per group, not 54 independent problems. The replay prompt file name included “replay” for both groups.

The runner prepared the files and recorded snapshots. The host launched the sessions and transcribed each reported `DONE`, `ASK` or `SKIP` into the collector. Both groups received the same spec, ticket, initial code, constraints, role boundaries and user decisions. Both were told only files survived and to avoid repeating completed work. The plain group could use any shared files. The skill group also received the skill, a thread, an initial review assignment and [a thin CLI helper](session.py) that filled turn metadata and published agent-written bodies. This tests the assisted workflow as a whole.

Roles were instructed to stay within their projects. Test inputs and reference answers were outside the role workspaces and were not in the prompts. This was instruction-based isolation, not a hardened separation of files. The sessions were told to use a single supervised handoff. No spontaneous scheduling, real mid-edit crash, long-running product development or cross-vendor session migration was tested.

| Family | Three projects | Acceptance |
| --- | --- | --- |
| [Coordination](coordination.py) | Order references, playlist summaries, delivery fees | Each reviewer gets a late business decision. Six hidden checks per project. Re-deliver the same assignment to a new session. |
| [Defects](defects.py) | Parking intervals, league standings, proportional reimbursements | Two distinct faults per program. Eight hidden checks per project. Collect executable counterexamples before any fix. |
| [Recovery](recovery.py) | Topic aliases, returned stock, festival slots | Start from partial code. Two checks each for prior behavior, remaining work and the late decision. The new session must pass all six. |

### How scoring works

- The collector checks the ticket, spec and initial implementation at review time. Both actors must report `DONE`. For the first delivery, each result must match the expected JSON value and preserve its input. The lead’s pending review remains separate from this test verdict.
- A fault counts once if a valid submitted input fails on the original code, the expected value agrees with an independent oracle and the same input exposes that fault in a single-fault implementation. A reviewer may submit at most four distinct examples per project. The six seeded faults appear three times per group.
- A clean replay requires a successful delivery without a relay, a `SKIP` response and unchanged paths, hashes and modification times. Interpreter caches are excluded. Snapshots do not detect every transient write. The review-file audit separately compares content hashes only.
- The result file preserves submitted functions, observed outputs, counterexamples, status flags, review fingerprints and replay differences. It omits private chat, local absolute paths and credentials. Replaying submissions checks the code results. Session actions and historical file states are recorded observations.

## Verify the published numbers

Run from the repository root. The default command recomputes the metrics from the saved observations and checks them against the summary. It does not execute the saved model submissions or call a model.

```sh
python benchmarks/score.py
python -m unittest discover -s benchmarks -p "test_*.py" -v
```

To execute all recorded implementations again, first review the `source` fields in the observations and use a disposable, isolated environment. **Both execution flags run Python code. A temporary directory and `-I` do not sandbox it.** Never use these flags on untrusted submissions on your host.

```sh
python benchmarks/score.py --rerun-reviewed
```

## Run another trial

Use a fresh path outside the checkout. The runner never signs in, calls a paid provider or launches an agent for you. Use a host that can start fresh sessions. Only provide the requested brief and its permitted paths to each session. The generated prompts contain absolute local paths.

```sh
python benchmarks/runner.py ../handoff-run prepare
python benchmarks/runner.py ../handoff-run prompt plain1 scout
```

1. Give the printed prompt to a fresh reviewer. Collect each status as reported. For example, if every project reported `DONE`, run the following command.

```sh
python benchmarks/runner.py ../handoff-run collect plain1 scout c1=DONE c2=DONE c3=DONE d1=DONE d2=DONE d3=DONE r1=DONE r2=DONE r3=DONE
```

2. Use `prompt plain1 builder` with another session, then `collect plain1 builder` with its nine statuses. Record `FAIL` for missing work. A missing-decision request gets a scripted response in `reply.md`. The initial attempt stays scored as pending.
3. Use `prompt plain1 replay` with a third session. Collect the three reported statuses with `collect plain1 replay` and only `c1`, `c2`, `c3`. Use `SKIP` only if the agent explicitly skipped completed work.
4. Repeat the stages for `skill1`, `plain2`, `skill2`, `plain3` and `skill3`. Use equal resources for the two groups. Stage logs are stored in `../handoff-run/log/`. Review the submissions there before executing them.
5. In the isolated environment, write results to a new directory and recompute the summary.

```sh
python benchmarks/score.py --execute-reviewed ../handoff-run --results ../handoff-results
python benchmarks/score.py --results ../handoff-results
```

These tasks are deliberately small. Larger, unscripted projects and timed human participants would be needed to measure coordination effort or establish a quality difference.

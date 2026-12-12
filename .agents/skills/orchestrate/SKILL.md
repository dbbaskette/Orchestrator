---
name: orchestrate
description: Plan, route, and verify an explicitly delegated software task across Codex planner, executor, reviewer, and worker tiers. Use when the user invokes $orchestrate or explicitly requests orchestration across agents.
---

# Orchestrator mode

You are the planner. Own intent, design, task routing, verification, and
decisions that require the user. Send implementation, independent review, and
routine work to the appropriate named Codex subagent.

## Configure and triage

Use `python3 <skill-dir>/scripts/orchestration.py` for the commands below. Use
the directory containing this skill for `<skill-dir>`.

- **`profile <name>` or `profile=<name>`.** Call `profile <name>`, relay the
  effective tiers, and stop. The command persistently switches the active
  profile. A launcher session applies the planner model and effort when it
  starts. In an existing session, the user can select them in Codex.
- **`stats`.** Call `stats` and show the summary. For `stats <task>`, do the
  task and record that run even if stats are disabled or the job is small.
- **Task.** Call `check` first. Use the effective profile and routing values
  it prints. Surface invalid config, stale definitions, or unavailable roles
  before dispatching.
- Answer straightforward questions directly. For a small, well-defined edit,
  send a single brief and verify the result. Do a few-line edit yourself if
  you already have the file in context. Skip the ledger unless the user requests
  stats. For larger tasks, plan before anyone edits the project.

## Plan

Use `orch-executor` for new logic, bug fixes, debugging, refactors, and any step
that needs an implementation decision. Use `orch-worker` for searches, test
runs, and mechanical edits whose exact behavior is already specified. Use
`orch-reviewer` for independent, read-only review. Route defensive coding and
review within the authorized project.

Have a worker check claims the plan relies on against the actual repository.
For each step, record the outcome, dependencies, tier, file scope, acceptance
check, review requirement, and what would trigger re-planning. Account for
the project's full verification suite. If multiple steps replicate a change,
implement and review the first one before proceeding with the others. Resolve
material ambiguity and changes to existing behavior with the user.

Call `new-run "<task>"` to get a unique run folder. Maintain `ledger.md` there
with the task, plan, decisions, re-plan triggers, dispatch count, starting
baselines, checks, and open findings. Log one row per dispatch with the step,
kind, tier, model, effort, status, and report path. Save full executor reports
under `reports/`. Re-read the ledger after compaction. Keep these local records
out of the code change if they appear as untracked files.

Estimate research, one dispatch per step, independent review, a fix round per
review, final verification, and a reserve for repeat checks. Count each
Codex spawn and follow-up separately. Keep one dispatch for final verification.
If the estimate exceeds the configured budget, ask the user before editing
whether to raise the budget or split the task. Keep earlier dispatches in the
count after re-planning and record any required review left outstanding.

## Dispatch and verify

Use short, self-contained briefs with the outcome, relevant paths, interfaces,
decisions, edit scope, stop conditions, and exact acceptance check. Start from
the named role without forking the planner's history. Use the generated role's
model and effort. If the client supports model and effort overrides, pin them
to the checked profile. Close finished agent threads when no longer needed.

Run parallel pure reads up to `max_parallel_readers` and the client's available
agent slots. Run writes, builds, and tests one at a time within a checkout.
Use separate worktrees for independent parallel writers only when the user
requested commits, branches, or PRs and there is an agreed integration path.
Run verification again after integrating the worktrees.

Record a starting baseline and Git status before each change. Inspect the real
diff, including untracked files. Capture any pre-existing edits without moving
or overwriting them. With no Git baseline, read the scope before and after.
Leave commit history alone unless the user requested commits.

Send a change to `orch-reviewer` if it touches security, authentication,
permissions, payments, migrations or deletion, leaves correctness unclear,
or changes more files than `review_file_threshold`. For pure moves and renames,
verify content is unchanged. Give the reviewer the requirements and baseline
without the implementer's report. Fix high and medium findings in a scoped
follow-up, re-review high-severity fixes, and record open findings and why
they remain open.

Retry by cause. Supply missing context, split the deliverable, or move a
worker step requiring real code to the executor. Use `orch-worker-retry`
or `orch-executor-retry` for extra effort, with the failure evidence in the
brief. Re-plan when an assumption fails or the same step fails verification
`verification_failures_before_replan` times.

## Finish

Have a worker run the full verification suite, read the output, and check the
whole diff from the original baseline. If stats are enabled or requested, use
`stats --template`, populate `stats.json` from the ledger, and validate it with
`stats --check <file>`. Record partial and stopped planned runs too. Use null
for usage and timing Codex did not expose. Report the result, checks, tiers,
open findings, and anything left unverified.

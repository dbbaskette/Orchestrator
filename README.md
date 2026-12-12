# Orchestrate

Orchestrate delegates coding tasks across four model tiers in Claude Code and Codex.
The main thread plans the work and verifies the result. An executor implements
changes, an independent reviewer checks risky diffs, and a worker handles searches,
test runs, and prescribed mechanical edits.

## Install

Use macOS or Linux with Python 3.10+, Git, and either client. From this checkout,
run the installer once.

```sh
./install.sh
```

The installer detects `claude` and `codex` on your PATH. If both are present,
it installs both. Each client gets its own native skill, agents, and model
settings. A fresh checkout starts on `default`. Reinstalling preserves each
client's current profile.

Choose a client explicitly or select a profile during installation.

```sh
./install.sh claude
./install.sh codex profile=work
./install.sh both --profile default
```

Start a new session in the project you want to change. Keep this checkout at
its installed path because the installer creates symlinks. Claude uses
`~/.claude` or `$CLAUDE_CONFIG_DIR`. Codex uses `~/.agents/skills` for the skill
and `~/.codex/agents` or `$CODEX_HOME/agents` for agent definitions.

To migrate symlinks from the standalone repositories, use
`./install.sh both --replace-links`. Select a single client if appropriate.
The installer reports conflicts with existing regular files or directories so
you can preserve custom settings before moving those paths aside.

## Use

In Claude Code, invoke the skill with a task.

```text
/orchestrate add rate limiting to the public API and cover it with tests
```

In Codex, use the same task with the native skill prefix.

```text
$orchestrate add rate limiting to the public API and cover it with tests
```

| Action | Claude Code | Codex |
| --- | --- | --- |
| Switch to work | `/orchestrate profile=work` | `$orchestrate profile=work` |
| Switch back | `/orchestrate profile default` | `$orchestrate profile default` |
| Summarize runs | `/orchestrate stats` | `$orchestrate stats` |
| Force recording | `/orchestrate stats <task>` | `$orchestrate stats <task>` |

Both clients accept `profile=name` and `profile name`. A switch updates only
that client's configuration and generated roles in the checkout. All projects
using that installation share the selected profile.

For long sessions use `claude --agent orchestrator` or run this checkout's
`./orchestrate` launcher from the target directory by its absolute path.
The launcher starts Codex with the configured planner model and effort and
accepts an optional task. A skill invoked inside an existing Codex session
inherits that session's planner model. Use `/model` or start a fresh launcher
session to change it.

## Profiles

| Tier | Claude default | Claude work | Codex default | Codex work |
| --- | --- | --- | --- | --- |
| Planner | Fable high | Opus high | GPT-6.2 Astra high | GPT-6.2 Sol high |
| Executor | Opus high | Opus medium | GPT-6.2 Sol high | GPT-6.2 Sol medium |
| Reviewer | Opus medium | Opus low | GPT-6.2 Sol medium | GPT-6.2 Sol low |
| Worker | Sonnet medium | Sonnet medium | GPT-6 Luna medium | GPT-6 Luna medium |

Select models available to your account. Each configuration defines the
default tiers and named overrides. After editing one, run its sync command
from this repository.

| Configuration | Apply changes | Check for drift |
| --- | --- | --- |
| [Claude](.claude/orchestration.json) | `python3 .claude/skills/orchestrate/scripts/sync_models.py` | Add `--check` |
| [Codex](.agents/skills/orchestrate/orchestration.json) | `./orchestrate sync` | `./orchestrate check` |

Both profiles ship with a 12-dispatch budget, up to four parallel readers,
a review threshold of 20 changed files, and re-planning after two failed
checks. The detailed routing and verification instructions live in the
[Claude skill](.claude/skills/orchestrate/SKILL.md) and
[Codex skill](.agents/skills/orchestrate/SKILL.md). The client's sandbox and
approval settings govern actual permissions.

## Stats

Planned tasks save a ledger, reports, and optional stats under the target
project's `.claude/orchestrate/` or `.codex/orchestrate/` folder. The shared
reporter reads both and counts each recorded file once. It supports profile
filters and multiple projects.

```sh
./orchestrate stats --profile work ~/Projects/app-one ~/Projects/app-two
```

The planner records token counts and durations when the client exposes them.
Use these figures to compare runs. Billing comes from the model provider.

## License

[MIT](LICENSE). Adapted from Dan Baskette's
[Claude Orchestration](https://github.com/dbbaskette/Claude-Orchestration/tree/58577871c9f9e9f8536be72514335d75e602384d).

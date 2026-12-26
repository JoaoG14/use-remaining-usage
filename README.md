# use-remaining-usage

Put your remaining coding allowance to work before it resets. Your agent finds unfinished tasks, checks that they still matter, and works through them one at a time. You get tested changes on local branches to review.

Works with [Agent Skills](https://agentskills.io/home) clients that can run Git and edit files, including Claude Code, Codex, Antigravity and Gemini CLI. It uses the agent you’re already in.

## Install

```sh
npx skills add JoaoG14/use-remaining-usage -g
```

Choose your agents in the [installer](https://github.com/vercel-labs/skills), or append `-a '*'` to install for every supported agent. You can also clone this repository into a folder named `use-remaining-usage` in your agent’s skills directory.

## Try it

Open a trusted project and ask your agent in plain language.

> Run use-remaining-usage in this repo. Fix one failing test and show me the commit.

> Work through open bugs with use-remaining-usage. Leave 10% of my allowance.

> Schedule use-remaining-usage once, six hours before my next reset.

You can also invoke the skill from your agent’s skills menu, with `/use-remaining-usage` in Claude Code or `$use-remaining-usage` in Codex.

## What happens

1. **Choose when to run.** Run now, schedule once for six hours before reset, do both, or cancel. Scheduling requires a known reset time and a compatible scheduler. Keep the host available for a local scheduled run.
2. **Find useful work.** Your agent checks available memory, recent requests, local repos and connected issues or CI. It skips work that’s already done or needs a product decision.
3. **Review the results.** Each task has an isolated Git worktree. The agent tests changes, makes local commits on `usage/…` branches and reports what passed. You decide what to push or merge.

## Usage limits

**A live plan meter is optional.** If the agent can’t read your allowance, give it a task count or deadline. It won’t guess your remaining percentage from the context window or start an unlimited run. If a live meter stops working, the run stops.

| Agent | How the skill checks usage |
| --- | --- |
| Codex | Reads ChatGPT plan limits through the local Codex app server. The optional `codex exec --worktree` worker checks about once a minute during tasks. |
| Antigravity | Checks the active model group using [`agy usage --json`](https://antigravity.google/docs/cli/commands/usage/). |
| Claude Code | Can use fresh [status line limits](https://code.claude.com/docs/en/statusline) when the session exposes them. The skill leaves your status line settings alone. |
| Gemini CLI and other agents | Uses the host’s plan meter when accessible, or a task count or deadline you choose. |

Without a reserve, a metered run can use your entire remaining allowance. A reserve is a target. Requests already in progress can overshoot it. The agent stops when it reaches a limit or runs out of worthwhile work and keeps a local record of the results.

<details>
<summary>Optional quota checks for integrations</summary>

The [Python 3 reader](scripts/usage.py) requires an explicit source. From the skill directory, run the command for your agent. Checking usage starts no project work.

```sh
python3 scripts/usage.py --source codex
python3 scripts/usage.py --source antigravity --group "Gemini Models"
```

The Codex adapter requires macOS or Linux. For Antigravity, use the group that matches your active model.

For Claude Code, pipe fresh status line JSON containing `rate_limits` to `python3 scripts/usage.py --source claude`. Other integrations can pipe JSON with `remaining` (percent) and `reset` (Unix seconds) to `python3 scripts/usage.py --source native`. These commands read one snapshot. Supply new data on every check.

</details>

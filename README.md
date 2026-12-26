# use-remaining-usage

A Codex skill that finds useful work in your projects and tackles one task at a time before your usage resets. Each task gets a separate Git worktree. You review the resulting local commits and decide what to ship.

## Install

Use a Mac or Linux machine with Python 3, Git and a Codex CLI that supports `codex exec --worktree`. Sign in to Codex with ChatGPT.

```sh
git clone https://github.com/JoaoG14/use-remaining-usage.git ~/.codex/skills/use-remaining-usage
```

Open a new Codex session in a trusted repository. For a first run, try

```text
$use-remaining-usage only in this repo, focus on failing tests, leave 10%
```

## How it works

- Choose **run now**, **schedule once**, **both** or **cancel**. Scheduling needs T3 Code or a compatible scheduler. The one-time run starts six hours before the next reset if that time is still ahead.
- Codex looks for unresolved requests in available memory, recent conversations and local repositories. It can also check GitHub issues and CI when connected.
- It verifies each task against the code, works in an isolated checkout, runs checks and saves reviewed changes on local `usage/…` branches. The skill instructs Codex to leave pushing, merging and deploying to you.
- It stops when the allowance reaches your reserve, the reset changes, your deadline arrives, usage becomes unavailable or there’s no useful work left. The local journal lives in `~/.codex/use-remaining-usage/`.

Without a reserve, the skill can use your entire remaining allowance. It checks usage about once a minute during tasks, so a request in progress can overshoot your target. Keep the machine awake and the scheduler available for unattended runs.

To check your remaining usage and the proposed start time without starting work, run

```sh
python3 ~/.codex/skills/use-remaining-usage/scripts/usage.py
```

# 🦞 DeadlineClaw — an OpenClaw deadline concierge

**Track: 🎁 All I Want for Clawmas** (OpenClaw Challenge: Round 2)

I live on my phone and juggle deadlines announced in three timezones
(PST hackathons, WIB daily life, UTC quests). The recurring headache:
*"wait, when is that actually due for me — and did I already write it down?"*

DeadlineClaw is an OpenClaw **skill** backed by a small deterministic engine.
OpenClaw does the collecting, judging, and messaging; the engine does the
timezone math, dedupe, urgency scoring, and reminder planning — so the agent
never has to remember arithmetic, and I only get interrupted when something
is overdue, due within 24 hours, or needs my approval.

## What it does

- **Messy in, ranked out** — `Submit post | 2026-12-23 23:59 PST | value 5 | 45m`
  becomes a scored task due **24 Dec 14:59 WIB**. Relative dates work too
  (`tomorrow`, `in 3 days`).
- **Dedupe** — pasting the same deadline twice merges instead of nagging twice.
- **Approval gates** — anything paid (`pay`, `deposit`, `buy`…) or irreversible
  (`publish`, `submit`, `delete`…) is flagged and listed under
  *"Needs your yes first"*. The agent may prepare, never execute, those alone.
- **Reminder plan** — T-72h / T-24h / T-3h schedule as JSON for OpenClaw cron.
- **One digest a day** — heartbeat stays silent (`HEARTBEAT_OK`) unless
  something is overdue, due today, or gated.

## Run it (no API keys, stdlib only)

```bash
python3 -m deadlineclaw --tz Asia/Jakarta add \
  "Submit OpenClaw DEV post | 2026-12-23 23:59 PST | value 5 | 45m" \
  "Pay electricity bill tomorrow | value 4 | 10m"
python3 -m deadlineclaw digest
python3 -m deadlineclaw reminders
python3 -m pytest tests -q        # 8 tests
```

## Use it with OpenClaw

Copy `skills/deadline-claw/` into your OpenClaw workspace skills folder
(`~/.openclaw/workspace/skills/`). The `SKILL.md` tells the agent when to
capture a deadline, how to run the morning digest cron, when a heartbeat may
interrupt you, and the hard approval-gate rules. Any model works, including
local ones — the engine needs no network and no paid service.

## Layout

```
deadlineclaw/   core engine + CLI (parse, dedupe, score, plan, digest)
skills/         OpenClaw SKILL.md (the agent-facing workflow)
examples/       sample messy task list
tests/          8 tests: timezone conversion, gates, dedupe, buckets, reminders
demo/           demo script + rendered demo video
DEV-POST.md     ready-to-publish DEV submission draft
```

MIT licensed. Built for the OpenClaw Challenge: Round 2 (Dec 2026).

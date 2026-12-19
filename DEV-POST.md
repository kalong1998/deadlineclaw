<!-- READY TO PUBLISH — do not publish before demo video is uploaded/embedded.
Title: DeadlineClaw: I gave my OpenClaw agent my deadlines, it gave me my mornings back
Tags: openclawchallenge (required) + ai, productivity, python
Cover: demo/cover.png -->

*This is a submission for the [OpenClaw Challenge: Round 2](https://dev.to/challenges/openclaw-2026-12-16).*

## What it does

I live on my phone in Bandung, Indonesia (WIB), but my deadlines are announced
in PST, UTC, and WIB — hackathon submissions, bills, bookings, weekly posts.
The recurring headache was never the work itself. It was: *"wait, when is that
actually due for me, and did I already write it down somewhere?"*

**DeadlineClaw** is an OpenClaw skill that turns messy deadline mentions into
one calm, ranked daily digest:

- `Submit post | 2026-12-23 23:59 PST` becomes **due 24 Dec 14:59 WIB** — the
  timezone conversion I used to do in my head, wrong, at midnight.
- Pasting the same deadline twice **merges** instead of nagging twice.
- Anything **paid** (pay, deposit, buy…) or **irreversible** (publish, submit,
  delete…) is flagged under *"Needs your yes first"*. The agent prepares;
  it never pays or publishes on its own.
- Heartbeats stay **silent** unless something is overdue, due within 24h, or
  gated. One digest in the morning, then peace.

## How it works

OpenClaw does the human-facing work — collecting deadlines from chat, judging
value/effort, deciding when to interrupt me, messaging the digest. A small
deterministic Python engine (stdlib only, no API keys, no network) does the
parts models are bad at remembering: timezone math, dedupe, urgency scoring,
and the T-72h / T-24h / T-3h reminder plan that feeds OpenClaw cron.

The skill file (`skills/deadline-claw/SKILL.md`) teaches the agent:

1. **Capture** — whenever I mention a deadline, extract title, due time *with
   its stated timezone*, value, effort; run the engine; confirm in one line
   with the converted local time.
2. **Morning cron** — send the digest once at 07:00 local.
3. **Heartbeat** — check silently; only interrupt for OVERDUE / due-today /
   gated items, otherwise `HEARTBEAT_OK`.
4. **Approval gates (hard rules)** — paid or irreversible tasks are never
   executed without my explicit yes; free reversible work proceeds and is
   reported with proof.

Try it without OpenClaw first:

```bash
git clone https://github.com/kalong1998/deadlineclaw
cd deadlineclaw
python3 -m deadlineclaw --tz Asia/Jakarta add \
  "Submit OpenClaw DEV post | 2026-12-23 23:59 PST | value 5 | 45m" \
  "Pay electricity bill tomorrow | value 4 | 10m"
python3 -m deadlineclaw digest
```

With OpenClaw: copy `skills/deadline-claw/` into
`~/.openclaw/workspace/skills/` and tell your agent a deadline. Any model
works, including local ones — there is no paid service anywhere in the loop.

## Demo

<!-- Embed uploaded demo video here (demo/demo.mp4, 29s, rendered locally
     from real CLI output). Walkthrough: messy add -> PST->WIB conversion ->
     ranked digest -> approval gates -> quiet heartbeat. -->

Real output from the engine:

```text
🦞 DeadlineClaw digest — Sat 19 Dec 2026 20:29 WIB
3 open task(s), 0 overdue

## TODAY
- [111.08] Pay electricity bill tomorrow — due 20 Dec 09:00 WIB (12.5h left, ~10m, value 4/5)  ⚠ paid: confirm price before acting

## LATER
- [28.12] Submit OpenClaw DEV post — due 24 Dec 14:59 WIB (114.5h left, ~45m, value 5/5)  ⚠ irreversible: confirm before acting

## Needs your yes first
- Pay electricity bill tomorrow: paid: confirm price before acting
- Submit OpenClaw DEV post: irreversible: confirm before acting
```

## Track

**🎁 All I Want for Clawmas.** This is personal administration that gives me
time back: no more mental timezone conversion, no duplicate reminders, no
agent acting on a bill or a publish button without asking. Practical
usefulness and ease of adoption were the design goals — one skill folder,
stdlib Python, works with any model.

## Setup

Public repo: https://github.com/kalong1998/deadlineclaw
(includes engine, OpenClaw `SKILL.md`, examples, 8 passing tests, demo video
and its render script). No login, no credentials, no paid service required
to test.

## Agent Session

<!-- Optional: upload transcript at https://dev.to/agent_sessions/new and embed. -->

Disclosure: built with AI assistance during the challenge period; all code in
the repo is original and MIT licensed. No third-party code, no pre-existing
project, no paid service. The North Pole Security section is removed — I am
not entering that award.

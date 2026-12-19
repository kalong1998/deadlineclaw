"""Core engine: parse messy tasks, dedupe, score, plan reminders, digest.

Pure standard library. No network, no API keys. OpenClaw drives this engine
through the bundled skill (skills/deadline-claw/SKILL.md): the agent collects
tasks from chat, runs the CLI, reads the digest, and only pings the human for
items that are due soon or blocked on an approval gate.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

PAID_WORDS = ("pay", "paid", "deposit", "buy", "purchase", "subscribe", "top up", "top-up", "fee")
IRREVERSIBLE_WORDS = ("delete", "send", "publish", "submit", "transfer", "sign", "post")
DONE_WORDS = ("done", "completed", "finished", "submitted", "claimed", "selesai")


@dataclass
class Task:
    title: str
    due: str  # ISO 8601 with offset
    source: str = "chat"
    effort_min: int = 30
    value: int = 3  # 1..5
    status: str = "open"  # open | done
    id: str = ""
    gates: list = field(default_factory=list)

    def __post_init__(self):
        self.title = " ".join(self.title.strip().split())
        if not self.id:
            self.id = hashlib.sha1(f"{self.title.lower()}|{self.due}".encode()).hexdigest()[:10]
        if not self.gates:
            self.gates = detect_gates(self.title)

    @property
    def due_dt(self) -> datetime:
        return datetime.fromisoformat(self.due)


def detect_gates(title: str) -> list:
    """Approval gates: anything paid or irreversible needs a human yes first."""
    low = title.lower()
    gates = []
    if any(w in low for w in PAID_WORDS):
        gates.append("paid: confirm price before acting")
    if any(w in low for w in IRREVERSIBLE_WORDS):
        gates.append("irreversible: confirm before acting")
    return gates


def parse_line(line: str, tz: ZoneInfo, default_days: int = 7) -> Task | None:
    """Parse one messy line like:
    'Submit hackathon post | 2026-12-23 23:59 PST | value 5 | 45m'
    or 'Pay electricity bill tomorrow' (relative words supported).
    """
    line = line.strip(" -\t")
    if not line or line.startswith("#"):
        return None
    parts = [p.strip() for p in line.split("|")]
    title = parts[0]
    due = None
    value, effort = 3, 30
    now = datetime.now(tz)
    for part in parts[1:]:
        m = re.match(r"value\s*([1-5])", part, re.I)
        if m:
            value = int(m.group(1)); continue
        m = re.match(r"(\d+)\s*m(?:in)?$", part, re.I)
        if m:
            effort = int(m.group(1)); continue
        due = _parse_when(part, tz, now) or due
    if due is None:
        due = _parse_when(title, tz, now)
    if due is None:
        due = now + timedelta(days=default_days)
    status = "done" if any(w in title.lower() for w in DONE_WORDS) else "open"
    return Task(title=title, due=due.isoformat(), value=value, effort_min=effort, status=status)


_TZ_ABBR = {"PST": "America/Los_Angeles", "PDT": "America/Los_Angeles",
            "UTC": "UTC", "WIB": "Asia/Jakarta", "EST": "America/New_York",
            "EDT": "America/New_York", "CET": "Europe/Berlin", "JST": "Asia/Tokyo"}


def _parse_when(text: str, tz: ZoneInfo, now: datetime) -> datetime | None:
    low = text.lower()
    if "tomorrow" in low:
        return (now + timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0)
    if "today" in low or "tonight" in low:
        return now.replace(hour=21, minute=0, second=0, microsecond=0)
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})(?:[ t](\d{1,2}):(\d{2}))?\s*([A-Z]{3,4})?", text)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        hh, mm = int(m.group(4) or 23), int(m.group(5) or 59)
        zone = ZoneInfo(_TZ_ABBR[m.group(6)]) if m.group(6) in _TZ_ABBR else tz
        return datetime(y, mo, d, hh, mm, tzinfo=zone)
    m = re.search(r"in (\d+) (hour|day)s?", low)
    if m:
        n = int(m.group(1))
        return now + (timedelta(hours=n) if m.group(2) == "hour" else timedelta(days=n))
    return None


def dedupe(tasks: list[Task]) -> list[Task]:
    seen, out = {}, []
    for t in tasks:
        key = (re.sub(r"\W+", " ", t.title.lower()).strip(), t.due[:13])
        if key in seen:
            keep = seen[key]
            keep.value = max(keep.value, t.value)
            keep.effort_min = min(keep.effort_min, t.effort_min)
            continue
        seen[key] = t
        out.append(t)
    return out


def score(task: Task, now: datetime) -> float:
    """Higher = do sooner. Urgency dominates, value breaks ties, effort penalises."""
    hours = (task.due_dt - now).total_seconds() / 3600
    if task.status == "done":
        return -1.0
    urgency = 100.0 if hours < 0 else max(0.0, 100.0 - hours)  # overdue pins at top
    return round(urgency + task.value * 6 - min(task.effort_min, 240) / 24, 2)


def plan(tasks: list[Task], now: datetime) -> list[dict]:
    rows = []
    for t in sorted((t for t in tasks if t.status == "open"),
                    key=lambda t: -score(t, now)):
        hours = (t.due_dt - now).total_seconds() / 3600
        if hours < 0:
            bucket = "OVERDUE"
        elif hours <= 24:
            bucket = "TODAY"
        elif hours <= 72:
            bucket = "THIS WEEK"
        else:
            bucket = "LATER"
        rows.append({"task": t, "score": score(t, now), "bucket": bucket,
                     "hours_left": round(hours, 1)})
    return rows


def reminders(tasks: list[Task], now: datetime) -> list[dict]:
    """Reminder schedule OpenClaw cron/heartbeat can execute: T-72h, T-24h, T-3h."""
    out = []
    for t in tasks:
        if t.status != "open":
            continue
        for lead_h in (72, 24, 3):
            at = t.due_dt - timedelta(hours=lead_h)
            if at > now:
                out.append({"task_id": t.id, "title": t.title,
                            "remind_at": at.isoformat(), "lead_hours": lead_h})
    return sorted(out, key=lambda r: r["remind_at"])


def digest(tasks: list[Task], now: datetime, tz: ZoneInfo) -> str:
    rows = plan(tasks, now)
    lines = [f"🦞 DeadlineClaw digest — {now.astimezone(tz):%a %d %b %Y %H:%M %Z}",
             f"{len(rows)} open task(s), {sum(1 for r in rows if r['bucket']=='OVERDUE')} overdue", ""]
    for bucket in ("OVERDUE", "TODAY", "THIS WEEK", "LATER"):
        group = [r for r in rows if r["bucket"] == bucket]
        if not group:
            continue
        lines.append(f"## {bucket}")
        for r in group:
            t = r["task"]
            due_local = t.due_dt.astimezone(tz)
            gate = f"  ⚠ {'; '.join(t.gates)}" if t.gates else ""
            lines.append(f"- [{r['score']}] {t.title} — due {due_local:%d %b %H:%M %Z} "
                         f"({r['hours_left']}h left, ~{t.effort_min}m, value {t.value}/5){gate}")
        lines.append("")
    gated = [r["task"] for r in rows if r["task"].gates]
    if gated:
        lines.append("## Needs your yes first")
        lines += [f"- {t.title}: {'; '.join(t.gates)}" for t in gated]
    return "\n".join(lines).rstrip() + "\n"


def load_state(path: Path) -> list[Task]:
    if not path.exists():
        return []
    return [Task(**d) for d in json.loads(path.read_text())]


def save_state(path: Path, tasks: list[Task]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps([asdict(t) for t in tasks], indent=2))

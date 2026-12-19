"""CLI the OpenClaw agent calls: add / list / digest / reminders / done."""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .core import Task, dedupe, digest, load_state, parse_line, plan, reminders, save_state

DEFAULT_STATE = Path.home() / ".deadlineclaw" / "tasks.json"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="deadlineclaw")
    p.add_argument("--state", default=str(DEFAULT_STATE))
    p.add_argument("--tz", default="Asia/Jakarta")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.add_argument("lines", nargs="+")
    sub.add_parser("digest")
    sub.add_parser("reminders")
    d = sub.add_parser("done"); d.add_argument("task_id")
    args = p.parse_args(argv)
    tz = ZoneInfo(args.tz)
    state = Path(args.state)
    tasks = load_state(state)
    now = datetime.now(tz)

    if args.cmd == "add":
        new = [t for t in (parse_line(x, tz) for x in args.lines) if t]
        tasks = dedupe(tasks + new)
        save_state(state, tasks)
        print(f"added {len(new)} line(s); {len(tasks)} task(s) tracked")
        print(digest(tasks, now, tz))
    elif args.cmd == "digest":
        print(digest(tasks, now, tz))
    elif args.cmd == "reminders":
        print(json.dumps(reminders(tasks, now), indent=2))
    elif args.cmd == "done":
        hit = [t for t in tasks if t.id == args.task_id]
        if not hit:
            print(f"no task {args.task_id}", file=sys.stderr); return 1
        hit[0].status = "done"
        save_state(state, tasks)
        print(f"done: {hit[0].title}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

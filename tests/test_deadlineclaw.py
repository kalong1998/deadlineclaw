import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from deadlineclaw.core import Task, dedupe, detect_gates, digest, parse_line, plan, reminders, score

TZ = ZoneInfo("Asia/Jakarta")
NOW = datetime(2026, 12, 19, 20, 30, tzinfo=TZ)


def test_parse_pst_deadline_converts_to_wib():
    t = parse_line("Submit post | 2026-12-23 23:59 PST | value 5 | 45m", TZ)
    assert t.due_dt.astimezone(TZ).strftime("%Y-%m-%d %H:%M") == "2026-12-24 14:59"
    assert t.value == 5 and t.effort_min == 45


def test_parse_relative_and_default():
    assert parse_line("Call mom tomorrow", TZ).due_dt.day == 20
    assert parse_line("Someday task", TZ).due_dt > NOW + timedelta(days=6)


def test_gates_paid_and_irreversible():
    assert any("paid" in g for g in detect_gates("Pay the bill"))
    assert any("irreversible" in g for g in detect_gates("Publish the post"))
    assert detect_gates("Read a book") == []


def test_dedupe_merges_duplicates():
    a = parse_line("Submit post | 2026-12-23 23:59 PST | value 3", TZ)
    b = parse_line("Submit post | 2026-12-23 23:59 PST | value 5", TZ)
    out = dedupe([a, b])
    assert len(out) == 1 and out[0].value == 5


def test_overdue_scores_highest_and_buckets():
    overdue = Task("Late thing", (NOW - timedelta(hours=2)).isoformat())
    soon = Task("Soon thing", (NOW + timedelta(hours=5)).isoformat())
    far = Task("Far thing", (NOW + timedelta(days=30)).isoformat())
    rows = plan([far, soon, overdue], NOW)
    assert [r["bucket"] for r in rows] == ["OVERDUE", "TODAY", "LATER"]
    assert score(overdue, NOW) > score(soon, NOW) > score(far, NOW)


def test_done_tasks_excluded():
    t = Task("Finished", NOW.isoformat(), status="done")
    assert plan([t], NOW) == [] and score(t, NOW) == -1.0


def test_reminders_future_only_sorted():
    t = Task("Deadline", (NOW + timedelta(days=4)).isoformat())
    rs = reminders([t], NOW)
    assert [r["lead_hours"] for r in rs] == [72, 24, 3]
    assert all(datetime.fromisoformat(r["remind_at"]) > NOW for r in rs)


def test_digest_shows_gates_and_local_time():
    t = parse_line("Pay rent | 2026-12-20 09:00 WIB | value 5", TZ)
    text = digest([t], NOW, TZ)
    assert "Needs your yes first" in text and "20 Dec 09:00" in text

#!/usr/bin/env python3
"""Reference unlock + streak logic for daily learning check-ins. Stdlib only.

Usage:
  python3 streak.py responses.json --now "YYYY-MM-DD HH:MM:SS" --tz-offset 7 [--days 14]
  python3 streak.py --self-test

responses.json: [{"day": 1, "submitted_at": "YYYY-MM-DD HH:MM:SS"}, ...]  (UTC, no Z)
"""
import datetime as dt
import json
import sys

FMT = "%Y-%m-%d %H:%M:%S"


def local_date(stamp_utc, offset_h):
    t = dt.datetime.strptime(stamp_utc.replace("T", " ").rstrip("Z")[:19], FMT)
    return (t + dt.timedelta(hours=offset_h)).date()


def state(responses, now_utc, offset_h, total_days):
    """Return (status, current_day, opens_on). status in
    available | waiting_for_tomorrow | finished."""
    done = {r["day"]: local_date(r["submitted_at"], offset_h) for r in responses}
    today = local_date(now_utc, offset_h)
    nxt = next((d for d in range(1, total_days + 1) if d not in done), None)
    if nxt is None:
        return "finished", None, None
    prev = done.get(nxt - 1)
    if prev is not None and prev >= today:
        return "waiting_for_tomorrow", nxt, prev + dt.timedelta(days=1)
    return "available", nxt, None


def streak(responses, now_utc, offset_h):
    dates = {local_date(r["submitted_at"], offset_h) for r in responses}
    day = local_date(now_utc, offset_h)
    if day not in dates:  # today still pending keeps yesterday's run alive
        day -= dt.timedelta(days=1)
    n = 0
    while day in dates:
        n += 1
        day -= dt.timedelta(days=1)
    return n


def report(responses, now_utc, offset_h, total_days):
    out = []
    for r in sorted(responses, key=lambda r: r["day"]):
        ld = local_date(r["submitted_at"], offset_h)
        naive = r["submitted_at"][:10]
        note = "" if naive == ld.isoformat() else f"; naive slice says {naive}"
        out.append(f"day {r['day']} -> local {ld} (UTC {r['submitted_at']}{note})")
    out.append(f"now local date: {local_date(now_utc, offset_h)}")
    st, cur, opens = state(responses, now_utc, offset_h, total_days)
    if st == "finished":
        out.append("state: finished")
    elif st == "waiting_for_tomorrow":
        out.append(f"state: waiting_for_tomorrow (day {cur} opens on {opens})")
    else:
        out.append(f"state: available (day {cur})")
    out.append(f"streak: {streak(responses, now_utc, offset_h)} day(s)")
    return "\n".join(out)


def self_test():
    T = 7
    # no answers
    assert state([], "2026-03-01 01:00:00", T, 14) == ("available", 1, None)
    # 17:30 UTC is next local day in UTC+7
    assert str(local_date("2026-03-03 17:30:00", T)) == "2026-03-04"
    assert str(local_date("2026-03-03 16:30:00", T)) == "2026-03-03"
    # answered day 1 today -> day 2 waits
    r = [{"day": 1, "submitted_at": "2026-03-01 02:00:00"}]
    s = state(r, "2026-03-01 10:00:00", T, 14)
    assert s[0] == "waiting_for_tomorrow" and s[1] == 2, s
    # next local day -> available
    assert state(r, "2026-03-01 17:30:00", T, 14) == ("available", 2, None)
    # missed days: still owe day 2, streak 0
    assert state(r, "2026-03-05 02:00:00", T, 14) == ("available", 2, None)
    assert streak(r, "2026-03-05 02:00:00", T) == 0
    # today pending keeps yesterday's run alive
    r2 = [{"day": 1, "submitted_at": "2026-03-01 02:00:00"}, {"day": 2, "submitted_at": "2026-03-02 02:00:00"}]
    assert streak(r2, "2026-03-03 02:00:00", T) == 2
    # finished
    r3 = [{"day": d, "submitted_at": f"2026-03-{d:02d} 02:00:00"} for d in range(1, 4)]
    assert state(r3, "2026-03-10 02:00:00", T, 3)[0] == "finished"
    # no skip-ahead: answering day 3 without day 2 does not open day 4
    r4 = [{"day": 1, "submitted_at": "2026-03-01 02:00:00"}, {"day": 3, "submitted_at": "2026-03-02 02:00:00"}]
    assert state(r4, "2026-03-04 02:00:00", T, 14)[1] == 2
    print("SELF-TEST PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif a and "--now" in a:
        resp = json.load(open(a[0], encoding="utf-8"))
        now = a[a.index("--now") + 1]
        off = float(a[a.index("--tz-offset") + 1]) if "--tz-offset" in a else 0.0
        days = int(a[a.index("--days") + 1]) if "--days" in a else 14
        print(report(resp, now, off, days))
    else:
        print(__doc__)
        sys.exit(2)

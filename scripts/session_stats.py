"""Aggregate project-scoped JSONL session events over a Git report's weeks."""
import argparse
from bisect import bisect_right
from collections import defaultdict
from datetime import date, datetime, time, timedelta
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo


def summarize(events, git, project, idle_minutes=15):
    if not idle_minutes > 0:
        raise ValueError("idle minutes must be positive")
    weeks = sorted(git["daily"])
    zone = ZoneInfo(git["timezone"])
    dates = [date.fromisoformat(w) for w in weeks]
    bounds = [datetime.combine(d, time(), zone).timestamp()
              for d in [*dates, dates[-1] + timedelta(weeks=1)]]
    weekly = {w: {"tokens": None, "by_source": {}, "active_seconds": None} for w in weeks}
    activity = defaultdict(set)
    snapshots = defaultdict(dict)
    requests = {}

    def row_at(t):
        i = bisect_right(bounds, t) - 1
        return weekly[weeks[i]] if 0 <= i < len(weeks) else None

    def add_tokens(t, amount, source):
        row = row_at(t)
        if row is not None:
            row["tokens"] = (row["tokens"] or 0) + amount
            sources = row["by_source"]
            sources[source] = sources.get(source, 0) + amount

    for number, line in enumerate(events, 1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
            if event["project"] != project:
                continue
            session = event["session"]
            if not isinstance(session, str) or not session:
                raise ValueError("session must be a nonempty string")
            stamp = datetime.fromisoformat(event["at"].replace("Z", "+00:00"))
            if stamp.utcoffset() is None:
                raise ValueError("timestamp needs a UTC offset")
            t = stamp.timestamp()
            source = event.get("source", session.partition("/")[0] if "/" in session else "Sessions")
            if not isinstance(source, str) or not source:
                raise ValueError("source must be a nonempty string")
            kind = event["kind"]
            if kind == "activity":
                activity[session].add(t)
                continue
            amount = event["tokens"]
            if type(amount) is not int or amount < 0:
                raise ValueError("tokens must be a nonnegative integer")
            if kind == "usage":
                key = event["id"]
                if not isinstance(key, str) or not key:
                    raise ValueError("usage needs a stable request id")
                if requests.setdefault(key, (t, amount, source))[:2] != (t, amount):
                    raise ValueError("conflicting duplicate request")
            elif kind == "counter":
                if snapshots[(source, session)].setdefault(t, amount) != amount:
                    raise ValueError("conflicting snapshots at the same timestamp")
            else:
                raise ValueError(f"unknown kind {kind}")
        except (KeyError, ValueError, TypeError, AttributeError) as exc:
            raise ValueError(f"input line {number}: {exc}") from exc

    for t, amount, source in requests.values():
        add_tokens(t, amount, source)
    for (source, session), readings in snapshots.items():
        previous = None
        for t, amount in sorted(readings.items()):
            if previous is not None:
                if amount < previous:
                    raise ValueError(f"counter reset in {session}: use a new session segment")
                if amount > previous:
                    add_tokens(t, amount - previous, source)
            previous = amount

    intervals = []
    for timestamps in activity.values():
        ordered = sorted(timestamps)
        for t in ordered:
            row = row_at(t)
            if row is not None and row["active_seconds"] is None:
                row["active_seconds"] = 0
        for start, stop in zip(ordered, ordered[1:]):
            if stop - start <= idle_minutes * 60 and stop > bounds[0] and start < bounds[-1]:
                intervals.append((max(start, bounds[0]), min(stop, bounds[-1])))
    merged = []
    for start, stop in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], stop)
        else:
            merged.append([start, stop])
    for start, stop in merged:
        while start < stop:
            i = bisect_right(bounds, start) - 1
            boundary = min(stop, bounds[i+1])
            row = weekly[weeks[i]]
            row["active_seconds"] = (row["active_seconds"] or 0) + boundary - start
            start = boundary
    return dict(project=project, revision=git["revision"], timezone=str(zone),
                idle_minutes=idle_minutes, weekly=weekly)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--git", type=Path, required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--idle-minutes", type=int, default=15)
    args = parser.parse_args()
    with args.events.open(encoding="utf-8") as stream:
        try:
            report = summarize(stream, json.loads(args.git.read_text()), args.project, args.idle_minutes)
        except ValueError as exc:
            parser.error(str(exc))
    json.dump(report, sys.stdout, indent=2)
    print()

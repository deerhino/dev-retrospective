"""Export commit evidence and daily counts for a development retrospective."""
import argparse
import collections
import datetime as dt
import json
import os
import subprocess
import sys
from zoneinfo import ZoneInfo


def collect(repo, ref, timezone, first_week=None, last_week=None):
    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args])

    tip = git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
    records = git("log", "--reverse", "-z", "--format=%H%x00%P%x00%at%x00%s", tip)
    fields = records[:-1].split(b"\0")
    commits = []
    weeks = collections.defaultdict(lambda: [0] * 7)
    for index in range(0, len(fields), 4):
        raw_hash, parents, timestamp, subject = fields[index:index + 4]
        commit = raw_hash.decode()
        date = dt.datetime.fromtimestamp(int(timestamp), timezone).date()
        monday = date - dt.timedelta(days=date.weekday())
        if (first_week and monday < first_week) or (last_week and monday > last_week):
            continue
        weeks[monday.isoformat()][date.weekday()] += 1
        revisions = [parents.split()[0].decode(), commit] if parents else ["--root", commit]
        paths = git("diff-tree", "-r", "-z", "--name-only", "--no-commit-id",
                    "--no-renames", *revisions, "--").split(b"\0")
        commits.append(dict(hash=commit, date=date.isoformat(), week=monday.isoformat(),
                            subject=subject.decode("utf-8", "replace"),
                            paths=[os.fsdecode(path) for path in paths if path]))
    if not weeks:
        raise ValueError("No commits in the selected weeks")
    first = first_week or dt.date.fromisoformat(min(weeks))
    last = last_week or dt.date.fromisoformat(max(weeks))
    while first <= last:
        weeks.setdefault(first.isoformat(), [0] * 7)
        first += dt.timedelta(weeks=1)
    return dict(revision=tip, timezone=str(timezone), daily=dict(sorted(weeks.items())),
                commits=commits)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".")
    parser.add_argument("--ref", default="HEAD")
    parser.add_argument("--timezone", required=True)
    for bound in ("first-week", "last-week"):
        parser.add_argument("--" + bound, type=dt.date.fromisoformat, help="Inclusive Monday, YYYY-MM-DD")
    args = parser.parse_args()
    if any(d and d.weekday() != 0 for d in (args.first_week, args.last_week)):
        parser.error("week bounds must be Mondays")
    try:
        result = collect(args.repo, args.ref, ZoneInfo(args.timezone), args.first_week, args.last_week)
    except ValueError as exc:
        parser.error(str(exc))
    json.dump(result, sys.stdout)
    print()

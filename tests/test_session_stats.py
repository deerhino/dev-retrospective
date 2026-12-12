import json
import unittest

from scripts.session_stats import summarize


class SessionStatsTest(unittest.TestCase):
    def test_overlap_week_split_missing_and_request_dedup(self):
        git = dict(timezone="Asia/Shanghai", revision="ref",
                   daily={w: [] for w in ["2026-01-05", "2026-01-12", "2026-01-19"]})
        def item(at, session, kind="activity", **rest):
            return json.dumps(dict(project="demo", at=at+"+08:00", session=session, kind=kind, **rest))
        request = item("2026-01-12T00:02", "b", "usage", id="r1", tokens=50)
        events = [item("2026-01-11T23:56","a"), item("2026-01-12T00:06","a"),
                  item("2026-01-12T00:02","b"), item("2026-01-12T00:10","b"),
                  item("2026-01-12T01:00","b"), request, request,
                  item("2026-01-04T21:00","c","counter",tokens=100),
                  item("2026-01-05T01:00","c","counter",tokens=150)]
        rows = summarize(events, git, "demo")["weekly"]
        self.assertEqual([v["active_seconds"] for v in rows.values()], [240, 600, None])
        self.assertEqual([v["tokens"] for v in rows.values()], [50, 50, None])


if __name__ == "__main__":
    unittest.main()

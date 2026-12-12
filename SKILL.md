---
name: dev-retrospective
description: Create visual development retrospectives from Git history and project-linked session records. Use for weekly feature activity, token usage, estimated development hours, milestone timelines with commit distributions, or a matching cover.
---

# Development retrospective

For a single chart, collect only the evidence it needs. For a series, fix the repository, revision, date window, reporting timezone and week boundary once. Build the cover last from the same unrounded aggregates. If the user is exploring possible metrics, inspect the available evidence and suggest feasible charts first.

## Collect evidence

Default to commits reachable from the current HEAD, the user's local timezone and Monday-start weeks. Include empty weeks. Distinguish the first and last commit dates from the number of calendar weeks they span. Match the window of any existing charts. Flag shallow history when relevant.

Run the bundled helper with Git and Python 3.9+ (IANA timezone data required). Replace the paths and timezone with the ones for the report.

```sh
python3 /path/to/dev-retrospective/scripts/git_activity.py --repo /path/to/project --ref HEAD --timezone Asia/Shanghai > commits.json
```

The JSON contains the revision, daily counts by week and individual commits with dates, hashes, subjects and changed paths. Apply any requested date filter to the individual records and recompute counts. For token usage and hours, follow [Session evidence](references/sessions.md). Keep intermediate data local and include only the details needed for the requested output.

## Build the figures

| Figure | What to show |
| --- | --- |
| Weekly feature activity | Map paths to product features using the repository structure. Inspect ambiguous and unmatched paths. State how docs, tests and generated files are treated. Count distinct commit hashes per feature per week. A commit can touch several features. For an interactive heatmap, let the reader open a cell to inspect dates, short hashes, subjects and matched paths. Insert repository strings as text. |
| Weekly tokens | Group attributable usage by week. If splitting by source helps, use consistent colors and a legend. Label the recorded total, peak and coverage. Keep application runtime usage separate from development usage. |
| Weekly active time | Chart the union of session intervals in hours. Show the idle threshold and the peak week. Round after summing seconds. |
| Milestones and commits | Put dated features and fixes on a timeline beside aligned Monday–Sunday commit cells and weekly totals. Verify each milestone against its diff. Count distinct commits even when subjects match. Combine commits for the same feature into one milestone. Use release wording only with release evidence. |
| Cover | Show calendar span, recorded tokens, estimated hours and commit count. An optional sparkline can reuse weekly commit totals. Identify unavailable metrics. |

## Render and verify

Follow the requested format and language. For this portrait series, use 1080 × 1440 PNGs with a dark background (#14131B), ivory text (#F4F1E7), lime highlights (#D7FF3D), violet (#A886FF) and pink (#FF69BD). Label units directly, use fonts that cover the output language, and paginate longer periods with consistent scales. Render charts with a plotting or graphics library so labels and values remain exact.

Reconcile daily, weekly and unique commit counts, check the time-interval union, and compare cover totals to the source aggregates. Inspect every export at phone size for clipped text or unreadable legends. Deliver the requested images and any requested interactive or vector editions.

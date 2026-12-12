# Session evidence

Identify records through a workspace ID, resolved repository or worktree path, or a verified former project location. A matching folder name alone can conflate projects. Use project-linked exports or local logs the user has made available. For database-backed logs, read a consistent snapshot including committed write-ahead log data. Avoid collecting message bodies when metadata suffices.

## Recorded tokens

Inspect the schema before adding counters. Per-request logs and cumulative session snapshots need different treatment.

- **Per-request usage:** Deduplicate by stable request or usage ID. Use the documented total, or add non-overlapping input and output fields. Check whether cached input, cache writes and reasoning tokens are already included. Attribute usage to the request's recorded timestamp.
- **Cumulative snapshots:** Order records within each session and compute deltas before filtering to the reporting window. Repeated snapshots add zero. Use zero as the baseline only for a complete, newly started session. For truncated logs, counter resets, forks or inherited history, use verified request-level increments or mark the interval as unknown.
- **Multiple sources:** Reconcile shared request IDs before adding exports that may mirror one another. Record source coverage and timezone. Keep undated usage separate. Missing telemetry and placeholder zeroes indicate unknown coverage. A measured zero requires evidence.

## Estimated active time

Use dated user actions, assistant responses, tool activity, or request start and finish records. Exclude heartbeats and duplicate events. Check time units and distinguish wall-clock timestamps from relative timers.

1. Sort unique timestamps within each session. Keep an adjacent interval when its duration is positive and at most 15 minutes. Drop longer intervals in full. One isolated event adds no measurable duration.
2. Clip retained intervals to the reporting window. Merge overlapping intervals across all sessions and sources, then split the union at local Monday midnights. Divide elapsed seconds by 3,600.
3. Label hours as an estimate. It includes observed assistant runtime and can miss offline work. When threshold sensitivity matters, compare the totals at 10 and 20 minutes. Distinguish weeks with missing records from weeks with only isolated events.

For example, 09:00, 09:07, 09:30 and 09:35 give 12 minutes at the default threshold. If a second session ran from 09:04 to 09:10, the combined estimate is 15 minutes.

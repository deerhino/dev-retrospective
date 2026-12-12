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

## Normalized input

Each nonblank JSONL line has a project key, a source-namespaced session ID, an ISO timestamp with offset and a kind. These three lines describe one request and seven measurable minutes:

```jsonl
{"project":"My project","session":"editor/123","at":"2025-11-03T09:00:00+08:00","kind":"activity"}
{"project":"My project","session":"editor/123","at":"2025-11-03T09:07:00+08:00","kind":"activity"}
{"project":"My project","session":"editor/123","at":"2025-11-03T09:07:00+08:00","kind":"usage","id":"request-42","tokens":1200}
```

A usage ID identifies one request across the project's exports. Mirrored records must agree on time and amount. For cumulative streams use `"kind":"counter","tokens":12345` instead. The first reading is a baseline. Supply an initial zero only for a verified fresh session. A repeated reading adds no usage. Start a new session segment after a verified reset. Choose either requests or snapshots for a given usage stream to avoid double counting. Activity is supplied independently of usage. Weeks without measurements get JSON null; isolated activity gives zero measurable seconds.

The optional adapter reads two concrete layouts: JSONL transcripts beginning with session_meta (activity items and token_count usage snapshots), and a workspace-indexed SQLite message store with a composer index and bubble records. Use explicit local paths. Pass verified historical workspace paths with --alias. For other schemas map their metadata to the JSONL contract above. Never upload the input logs with published figures.

An optional source label groups weekly token totals by tool or export. By default the script uses the session prefix before the first slash, or “Sessions” when no prefix is present. Up to four sources receive separate colors in the token chart; larger sets display the weekly total.

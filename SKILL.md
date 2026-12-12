---
name: dev-retrospective
description: Identify feature activity and implementation milestones in Git history, and use the bundled scripts to produce a visual development retrospective.
---

# Development retrospective

The assistant makes two editorial decisions: which features each commit touched and which changes deserve a dated milestone. The scripts calculate daily and weekly counts, deduplicate usage, estimate active time, paginate charts and render the cover. Follow the [command-line workflow](README.md#command-line-workflow) for the requested figures.

1. Resolve the requested project, revision and timezone. Use one Git export for all figures. The scripts group by local Monday and cover the full weeks spanned by that revision. For a narrower report pass inclusive Monday dates with --first-week and --last-week.
2. Read the Git export and inspect relevant diffs. Use product-facing feature names. Deduplicate the full commit hashes assigned to each feature. Document how docs, tests and generated files were treated. A commit can touch multiple features; verify representative matches and unmatched files.
3. Select meaningful implementations and fixes. Consolidate repeated commits on the same change. Write a short label and cite a full hash for each milestone. Only describe a release when release evidence supports it. Save both decisions in the annotations format in the README. The renderer obtains dates from the cited commits.
4. For usage and hours, select project-linked session sources. Use the supplied adapters or a normalized metadata-only export. Follow [Session evidence](references/sessions.md) for coverage and schema details. For Git-only requests omit the session inputs.
5. Run the requested scripts. Check missing-data coverage, reconcile totals and inspect rendered PNGs at phone size. For interactive heatmaps or other explicitly requested formats use the same annotations and counts as the portrait series.

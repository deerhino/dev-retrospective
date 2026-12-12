# Development retrospective

[简体中文](README.zh-CN.md)

Turn a repository's history into a visual account of what changed each week, which features drew the most commits, and how much recorded time and token usage went into the work. The skill can produce one chart or a coordinated five-image series.

## Install

You need Git and Python 3.9+ with IANA timezone data for the bundled Git helper. Token and time charts also need project-linked session records or a usage export. The PNG renderer uses Pillow.

Clone this repository into your assistant's skills directory under the name `dev-retrospective`. For example, to install it for your local Claude Code projects, run the following in a terminal. [Claude Code skill locations](https://code.claude.com/docs/en/skills)

```sh
mkdir -p ~/.claude/skills
git clone https://github.com/deerhino/dev-retrospective.git ~/.claude/skills/dev-retrospective
```

For an assistant that reads local files, you can also clone the repository anywhere it can access and explicitly ask it to follow the cloned `SKILL.md`. Keep the `scripts/` and `references/` directories alongside it.

Install the rendering dependency (macOS / Linux). Set `SKILL` to your clone if you chose a different location.

```sh
SKILL="$HOME/.claude/skills/dev-retrospective"
python3 -m venv "$SKILL/.venv"
"$SKILL/.venv/bin/python" -m pip install -r "$SKILL/requirements.txt"
```

## Use

If you share the skill on its own, the assistant first asks which language to use for the charts and accompanying text. You can also specify the language in your initial request.

Open the repository to analyze and ask:

> /dev-retrospective Review the diffs, classify the commits by feature and select implementation milestones. Run the scripts in Asia/Shanghai time and generate all five English portrait cards in reports/. Mark missing session data.

The assistant supplies editorial annotations. The scripts collect evidence, aggregate it and render the images. For a Git-only report, ask for just the heatmap and milestones.

## Command-line workflow

Run these commands from the target repository. To limit the window, pass inclusive Monday dates with `--first-week` and `--last-week`.

```sh
PY="$SKILL/.venv/bin/python"
mkdir -p report-input
"$PY" "$SKILL/scripts/git_activity.py" --repo . --timezone Asia/Shanghai > report-input/git.json
```

Ask the assistant to write `report-input/annotations.json` using full hashes from the export. Replace the placeholders below. A commit may belong to multiple features.

```json
{
  "project": "My project",
  "features": {"Search": ["FULL_COMMIT_HASH"]},
  "milestones": [{"commit": "FULL_COMMIT_HASH", "label": "Added saved searches"}]
}
```

Select project-linked sources. This example reads JSONL transcripts with a session_meta header. If you already have normalized events.jsonl, start at the statistics step. For a workspace-indexed SQLite store, use `--workspace DIRECTORY --global-db FILE` instead of or alongside `--rollouts`. Use `--alias` for a verified former project path. [Event format and calculations](references/sessions.md)

```sh
"$PY" "$SKILL/scripts/session_events.py" --repo . --project "My project" \
  --rollouts /path/to/transcripts > report-input/events.jsonl
"$PY" "$SKILL/scripts/session_stats.py" --project "My project" \
  --git report-input/git.json --events report-input/events.jsonl > report-input/stats.json
"$PY" "$SKILL/scripts/render.py" --git report-input/git.json \
  --annotations report-input/annotations.json --stats report-input/stats.json --out reports
```

Use the same project key for annotations, events and statistics. The default idle threshold is 15 minutes; pass `--idle-minutes 10` to the statistics script to change it. Render only selected charts with `--cards features milestones`; Git-only charts can omit `--stats`. Output is English 1080 × 1440 PNG. Use `--font /path/to/font.ttf` for labels that need additional glyphs. Longer reports paginate; use a fresh output directory when rerunning to avoid stale pages. Keep raw logs and intermediate files local.

## Example · Project Color

Across 11 calendar weeks, the project logged 70 commits and 149.1 million tokens. Session activity yields an estimated 98.9 hours. The token and time peaks fell in the week of November 24, one week before the commit peak. Select an image for the full-size PNG.

<p><a href="examples/cover.png"><img src="examples/cover.png" alt="Series cover" width="285"></a></p>

<p><a href="examples/features.png"><img src="examples/features.png" alt="Weekly feature activity" width="285"></a>
<a href="examples/tokens.png"><img src="examples/tokens.png" alt="Recorded tokens" width="285"></a></p>

<p><a href="examples/hours.png"><img src="examples/hours.png" alt="Estimated active time" width="285"></a>
<a href="examples/milestones.png"><img src="examples/milestones.png" alt="Feature milestones and daily commits" width="285"></a></p>

A heatmap cell counts distinct commits touching a feature that week. A commit touching two features appears in both cells. The time estimate joins adjacent events up to 15 minutes apart and counts overlapping sessions once. Milestone dates come from commits. [Session calculation details](references/sessions.md)

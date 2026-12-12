# Development retrospective

[简体中文](README.zh-CN.md)

Turn a repository's history into a visual account of what changed each week, which features drew the most commits, and how much recorded time and token usage went into the work. The skill can produce one chart or a coordinated five-image series.

## Install

You need Git and Python 3.9+ with IANA timezone data for the bundled Git helper. Token and time charts also need project-linked session records or a usage export. The assistant handles rendering using the graphics tools available in its environment.

Clone this repository into your assistant's skills directory under the name `dev-retrospective`. For example, to install it for your local Claude Code projects, run the following in a terminal. [Claude Code skill locations](https://code.claude.com/docs/en/skills)

```sh
mkdir -p ~/.claude/skills
git clone https://github.com/chestnutsea/dev-retrospective.git ~/.claude/skills/dev-retrospective
```

For an assistant that reads local files, you can also clone the repository anywhere it can access and explicitly ask it to follow the cloned `SKILL.md`. Keep the `scripts/` and `references/` directories alongside it.

## Use

Open the **project you want to analyze** in your assistant. In Claude Code, enter this prompt:

```text
/dev-retrospective Create a five-image development retrospective for the current repository.
Use Monday-start weeks in Asia/Shanghai. Export English 1080 × 1440 PNGs to reports/.
Mark weeks with missing session records.
```

For a smaller request, try “Use dev-retrospective to plot the last eight weeks of feature milestones with daily commits. Use Git history only.” You can specify a branch, time window, timezone, chart language and output folder.

## Example · Project Color

Across 11 calendar weeks, the project logged 70 commits and 149.1 million tokens. Session activity yields an estimated 98.9 hours. The token and time peaks fell in the week of November 24, one week before the commit peak. Select an image for the full-size PNG.

<p><a href="examples/cover.png"><img src="examples/cover.png" alt="Series cover" width="285"></a></p>

<p><a href="examples/features.png"><img src="examples/features.png" alt="Weekly feature activity" width="285"></a>
<a href="examples/tokens.png"><img src="examples/tokens.png" alt="Recorded tokens" width="285"></a></p>

<p><a href="examples/hours.png"><img src="examples/hours.png" alt="Estimated active time" width="285"></a>
<a href="examples/milestones.png"><img src="examples/milestones.png" alt="Feature milestones and daily commits" width="285"></a></p>

A heatmap cell counts distinct commits touching a feature that week. A commit touching two features appears in both cells. The time estimate joins adjacent events up to 15 minutes apart and counts overlapping sessions once. Milestone dates come from commits. [Session calculation details](references/sessions.md)

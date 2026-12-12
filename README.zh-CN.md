# 项目开发复盘

[English](README.md)

用 Git 历史和项目会话记录回看开发过程：每周做了哪些功能，哪些模块改动最集中，投入了多少时间和 token。可以只做一张图，也可以生成带封面的五张系列图。

## 安装

自带的 Git 统计脚本需要 Git、Python 3.9 或更高版本，以及 IANA 时区数据。制作 token 和时长图还需要能归属到项目的会话记录或用量导出。PNG 渲染脚本使用 Pillow。

把仓库克隆到助手的技能目录下，目录名保留为 `dev-retrospective`。例如，要在本机的 Claude Code 项目中使用，在终端运行以下命令。[Claude Code 技能目录说明](https://code.claude.com/docs/en/skills)

```sh
mkdir -p ~/.claude/skills
git clone https://github.com/deerhino/dev-retrospective.git ~/.claude/skills/dev-retrospective
```

其他能读取本地文件的助手，也可以直接读取克隆目录中的 `SKILL.md`。保留同目录下的 `scripts/` 和 `references/`，在提示中写明技能文件的路径即可。

安装绘图依赖（macOS / Linux）。如果克隆到其他位置，把 `SKILL` 改成实际路径。

```sh
SKILL="$HOME/.claude/skills/dev-retrospective"
python3 -m venv "$SKILL/.venv"
"$SKILL/.venv/bin/python" -m pip install -r "$SKILL/requirements.txt"
```

## 使用

只发来这个技能时，助手会先问「你希望复盘图和配套说明用什么语言？」等你回答后再开始分析。也可以直接在请求中指定语言。

在要分析的项目中输入：

> /dev-retrospective 分析当前仓库，核对代码改动后给提交归类、选出功能里程碑。用脚本按上海时间统计会话，生成五张英文竖图到 reports/。会话缺失的周标明缺少数据。

助手负责改动归类与节点文案；Git 导出、会话去重、时长估算与绘图交给脚本。只需 Git 图时可直接要求「只画功能热力图和里程碑」。

## 手动运行脚本

在目标仓库运行下面的命令。可以用 `--first-week` 和 `--last-week` 指定首末周的周一日期。

```sh
PY="$SKILL/.venv/bin/python"
mkdir -p report-input
"$PY" "$SKILL/scripts/git_activity.py" --repo . --timezone Asia/Shanghai > report-input/git.json
```

请助手用导出的完整哈希填写 `report-input/annotations.json`。以下是格式示意，同一哈希可以属于多个功能。

```json
{
  "project": "My project",
  "features": {"Search": ["FULL_COMMIT_HASH"]},
  "milestones": [{"commit": "FULL_COMMIT_HASH", "label": "Added saved searches"}]
}
```

从已确认归属该项目的日志提取活动和用量。下例读取以 session_meta 开头的 JSONL 文件。如果已经有符合约定的 events.jsonl，直接从统计步骤开始。SQLite 消息库可用 `--workspace 目录 --global-db 文件` 代替或搭配 `--rollouts`，经核实的旧项目路径用 `--alias` 指定。[输入格式与计算口径](references/sessions.md)

```sh
"$PY" "$SKILL/scripts/session_events.py" --repo . --project "My project" \
  --rollouts /path/to/transcripts > report-input/events.jsonl
"$PY" "$SKILL/scripts/session_stats.py" --project "My project" \
  --git report-input/git.json --events report-input/events.jsonl > report-input/stats.json
"$PY" "$SKILL/scripts/render.py" --git report-input/git.json \
  --annotations report-input/annotations.json --stats report-input/stats.json --out reports
```

三个输入中的项目名须一致。时长默认累计同一会话中不超过 15 分钟的相邻活动间隔；可向统计脚本传入 `--idle-minutes 10`。渲染器支持 `--cards features milestones` 单独选图，Git 图可以省略 `--stats`。默认输出 1080 × 1440 英文 PNG；中文功能名可通过 `--font /path/to/font.ttf` 指定中文字体。长报告会分页，每次重跑可选新的输出目录，避免混入旧页。原始日志与中间文件请保留在本地。

## 示例 · Project Color

项目横跨 11 个自然周，共 70 次提交，记录到约 1.491 亿 tokens，按会话活动估算投入 98.9 小时。token 和时长都在 11 月 24 日当周达到峰值，commit 峰值则出现在下一周。点击图片可查看英文原图。

<p><a href="examples/cover.png"><img src="examples/cover.png" alt="系列封面" width="285"></a></p>

<p><a href="examples/features.png"><img src="examples/features.png" alt="每周功能投入" width="285"></a>
<a href="examples/tokens.png"><img src="examples/tokens.png" alt="每周 token 用量" width="285"></a></p>

<p><a href="examples/hours.png"><img src="examples/hours.png" alt="每周开发时长估算" width="285"></a>
<a href="examples/milestones.png"><img src="examples/milestones.png" alt="功能里程碑与每日提交" width="285"></a></p>

热力图按每周触及模块的唯一提交数着色。同一次提交涉及两个模块时，两格都会计入。时长只累计同一会话中相隔不超过 15 分钟的相邻活动，重叠时段只计一次。里程碑采用代码提交日期。[会话统计口径（英文）](references/sessions.md)

# 项目开发复盘

[English](README.md)

用 Git 历史和项目会话记录回看开发过程：每周做了哪些功能，哪些模块改动最集中，投入了多少时间和 token。可以只做一张图，也可以生成带封面的五张系列图。

## 安装

自带的 Git 统计脚本需要 Git、Python 3.9 或更高版本，以及 IANA 时区数据。制作 token 和时长图还需要能归属到项目的会话记录或用量导出。助手会使用当前环境可用的绘图工具生成图片。

把仓库克隆到助手的技能目录下，目录名保留为 `dev-retrospective`。例如，要在本机的 Claude Code 项目中使用，在终端运行以下命令。[Claude Code 技能目录说明](https://code.claude.com/docs/en/skills)

```sh
mkdir -p ~/.claude/skills
git clone https://github.com/chestnutsea/dev-retrospective.git ~/.claude/skills/dev-retrospective
```

其他能读取本地文件的助手，也可以直接读取克隆目录中的 `SKILL.md`。保留同目录下的 `scripts/` 和 `references/`，在提示中写明技能文件的路径即可。

## 使用

在助手里打开**要复盘的项目**。如果使用 Claude Code，可以直接输入：

```text
/dev-retrospective 给当前项目做一组五张开发复盘图。
按上海时间从周一分周，导出英文 1080 × 1440 PNG 到 reports/。
没有会话记录的周请标明缺少数据。
```

只想回顾功能演进时，可以说「用 dev-retrospective 画最近八周的功能里程碑，旁边标出每日 commit 分布，只使用 Git 历史」。分支、日期范围、时区、图片语言和输出目录都可以指定。

## 示例 · Project Color

项目横跨 11 个自然周，共 70 次提交，记录到约 1.491 亿 tokens，按会话活动估算投入 98.9 小时。token 和时长都在 11 月 24 日当周达到峰值，commit 峰值则出现在下一周。点击图片可查看英文原图。

<p><a href="examples/cover.png"><img src="examples/cover.png" alt="系列封面" width="285"></a></p>

<p><a href="examples/features.png"><img src="examples/features.png" alt="每周功能投入" width="285"></a>
<a href="examples/tokens.png"><img src="examples/tokens.png" alt="每周 token 用量" width="285"></a></p>

<p><a href="examples/hours.png"><img src="examples/hours.png" alt="每周开发时长估算" width="285"></a>
<a href="examples/milestones.png"><img src="examples/milestones.png" alt="功能里程碑与每日提交" width="285"></a></p>

热力图按每周触及模块的唯一提交数着色。同一次提交涉及两个模块时，两格都会计入。时长只累计同一会话中相隔不超过 15 分钟的相邻活动，重叠时段只计一次。里程碑采用代码提交日期。[会话统计口径（英文）](references/sessions.md)

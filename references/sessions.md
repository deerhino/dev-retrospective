# 从本地会话归集开发投入

先检查实际存在的日志类型和字段。以下是本地 Cursor 和 Codex 日志的一种已用布局，版本不同可采用等价的用量导出。只归集能通过项目工作区标识、规范路径或有证据的历史路径关联的会话。迁移过的项目可核对旧工作区、Git 历史或项目专属文件；同名目录本身不足以确认归属。

## Cursor

1. 从 Cursor 用户数据目录里的 `User/workspaceStorage/*/workspace.json` 匹配项目 URI，先做 URL 解码。macOS 默认用户数据目录为 `~/Library/Application Support/Cursor`。
2. 只读查询该工作区 `state.vscdb` 的 `ItemTable`，从键 `composer.composerData` 的 `allComposers[].composerId` 建立会话集合。用这些 ID 在 `User/globalStorage/state.vscdb` 的 `cursorDiskKV` 中读取 `bubbleId:<composerId>:*`。数据库有活跃 WAL 时使用一致的只读快照，避免只复制主文件。
3. 从带时间的用量记录累加 `tokenCount.inputTokens + outputTokens`。用 `usageUuid` 或可核验的消息 ID 去重；只有真实消息 ID 才作为去重依据。优先采用 `createdAt`，缺失时可用 `timingInfo.clientRpcSendTime`（Unix 毫秒）。缺时间的用量另计，不能归到某周。只有无计量消息或占位零值时标“缺少记录”。
4. 估时可用用户与助手消息的 `createdAt`、请求发送与完成时间（`clientRpcSendTime`、`clientSettleTime`）。区分毫秒时间戳与客户端相对计时。

## Codex

1. 在 Codex 数据目录的 `sessions/**/*.jsonl` 中先匹配 `session_meta.payload.cwd`。辨认工作树和历史路径，并按会话 ID 避免重复读取同一日志。
2. 从 `event_msg` 中选 `payload.type == token_count` 且带 `info` 的记录。对同一会话按时间取 `total_token_usage.total_tokens` 的相邻差值，相同快照增量为零。先计算差值，再按事件时间过滤区间。缓存和推理子项已经包含时不重复相加。
3. 完整的新会话可以从零起算。截断、继承父会话基线、计数器回退时，先核对请求级增量；无法确认的部分记为覆盖缺口。避免把窗口外的大段历史一次归入窗口内。
4. 估时选用户消息、助手响应、工具活动或任务开始与完成事件；排除纯遥测、心跳和重复镜像。

## 小时数的统一算法

每个会话分别排序并去重事件时间。保留相邻事件间 **大于零且不超过 15 分钟** 的完整间隔，更长的间隔整个跳过。单个孤立事件不补时。先构造会话区间，再裁到报告窗口；把各工具各会话的重叠区间合并，按本地周一零时切开，用实际经过的秒数除以 3600。这样同时运行两个助手只计一次，也能正确分摊跨周会话。

在图上写明阈值和来源。该方法包含助手运行时间，难以覆盖离线编码、阅读和思考。需要衡量估算对参数的敏感度时，用 10、20 分钟分别复算。没有会话记录的周标“缺少记录”，有事件但没有可计时区间的周可标“仅孤立事件”。部分工具有数据时标为已记录量。缺少历史数据时照常完成 Git 图，并说明其他指标的覆盖边界。

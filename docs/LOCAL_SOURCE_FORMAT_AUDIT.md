# 本地来源格式取证记录

日期：2026-12-01。仅记录结构与结论，不保存真实对话正文。

| 来源 | 取证结果 | 角色 / 时间字段 | 结论 |
|---|---|---|---|
| DSH | 找到 `session.v4.jsonl.zstd`；当前可用样本仅含 session、permission/preset、sandbox/mode、approval/policy 初始化事件 | 无消息事件可验证 | 暂停消息解码；解码器返回 `DECODE_UNVERIFIED`，不猜测字段 |
| Claude Code | 当前目录未发现 `projects/**/*.jsonl` 会话样本 | 无 | 待验证 |
| Codex CLI | 目录存在，本轮未确认会话事件格式 | 无 | 待验证，不进入首版 |
| Gemini CLI | 未发现会话文件 | 无 | 暂缓 |
| WorkBuddy | 应用与日志目录存在，未确认独立会话存储格式 | 无 | 待验证 |
| Cursor | 未验证聊天库与表结构 | 无 | P2，暂缓 |
| 通用 JSONL | 实现明确的 role/content/timestamp 格式契约，使用合成夹具验证 | `role`、`content`、`timestamp` | 可作为本地扫描基础设施的测试来源 |

## 安全约束

- 不复制真实会话到仓库、日志、测试夹具或导出样本。
- DSH 解压依赖 `zstandard` 已加入项目依赖，但依赖可用不代表消息格式已验证。
- 取得含 user/assistant 消息的脱敏样本后，再补充 DSH 专用适配器与固定夹具；在此之前界面必须显示“待验证”。

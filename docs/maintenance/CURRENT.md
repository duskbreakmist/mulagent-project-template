# 母模板维护记录

写入前先 git status 确认 HEAD 与共享文件未变；提交只 add 自己改动的文件，不用 git add .。职责见 [COORDINATION](COORDINATION.md)，旧摘要保留在 [维护历史](history/CURRENT-2026-10.md)。

## 便携命令与看板组件（已完成）

2026-12-19 [TPL011-CODEX](tasks/TPL011-CODEX.md) / codex-portable。安装目录由用户选择，手动将 bin 加入 PATH。母仓库使用维护任务和单独的空种子校验，业务工程共享本机看板。Windows 回归 141 项及后续 12 项定向检查通过。[使用说明](../../components/dashboard/README.md)。发布复核已修正 Windows 默认日志编码下的看板复用测试，补充[新电脑命令指南](../optional/quickstart.md)。

## 任务进度字段（已完成）

2026-12-19 [TPL010-CODEX](tasks/TPL010-CODEX.md) / codex-progress。两种任务模板和检查器共用版本 1 进度约定，独立看板按叶任务汇总。Windows Python 3.13.8 首跑 132/134，修复后定向复跑 4 项通过，35 项分发检查通过。旧摘要见 [11 月历史](history/CURRENT-2026-11.md)。

## 明确需求文件和交付物入口（已完成）

2026-12-07 [TPL009-CODEX](tasks/TPL009-CODEX.md) / codex-template-20261207。业务 README 明示需求和正式交付位置，任务记录和完成回复指向实际文件。独立新装与更新保留业务资料的演练通过，Windows／Python 3.13.8 通过 132 项回归和 35 项分发检查。

## 后续验收

真实客户端额度与停写契约、worktree 并行整合、跨机器恢复及权限隔离的验收标准见 [评估报告](reviews/AUDIT001-CODEX.md#后续验收边界)。发布时按维护 README 核对目标提交的实际 CI，不沿用历史结果。

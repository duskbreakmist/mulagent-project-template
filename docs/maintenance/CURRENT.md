# 母模板维护记录

写入前先 git status 确认 HEAD 与共享文件未变；提交只 add 自己改动的文件，不用 git add .。职责见 [COORDINATION](COORDINATION.md)，旧摘要保留在 [维护历史](history/CURRENT-2026-10.md)。

## 明确需求文件和交付物入口（已完成）

2026-12-07 [TPL009-CODEX](tasks/TPL009-CODEX.md) / codex-template-20261207。业务 README 明示需求和正式交付位置，任务记录和完成回复指向实际文件。独立新装与更新保留业务资料的演练通过，Windows／Python 3.13.8 通过 132 项回归和 35 项分发检查。

## 用复现用例验证模板改进（已完成）

2026-11-21 [TPL008-CODEX](tasks/TPL008-CODEX.md) / codex-eval-20261121。在模板使用说明中增加经验检索与新旧版对照步骤，用分发副本复现并修正任务索引和 CURRENT 的重名分区漏报。Windows 上 Python 3.9.25、3.13.8 各通过 132 项回归。跨客户端接手效率尚未实测。

推送后的 CI 修正见同一任务记录。Windows 检查器测试显式使用 UTF-8，Linux 的 Python 3.9 检查固定在 Ubuntu 24.04。

## 任务约束继承与验收记录（已完成）

2026-11-21 [TPL007-CODEX](tasks/TPL007-CODEX.md) / codex-template-20261121：实现 task 约束继承、首写核对、证据记录与标准索引／CURRENT 校验。分发清单 35 项，根状态种子为空。Windows／Python 3.9.25 和 3.13.8 各通过 130 项回归；跨客户端接手与 Ubuntu 未实测。

## 后续验收

真实客户端额度与停写契约、worktree 并行整合、跨机器恢复及权限隔离的验收标准见 [评估报告](reviews/AUDIT001-CODEX.md#后续验收边界)。发布时按维护 README 核对目标提交的实际 CI，不沿用历史结果。

# 2026-11 母模板维护完成摘要

## 任务约束继承与验收记录（已完成）

2026-11-21 [TPL007-CODEX](../tasks/TPL007-CODEX.md) / codex-template-20261121：实现 task 约束继承、首写核对、证据记录与标准索引／CURRENT 校验。分发清单 35 项，根状态种子为空。Windows／Python 3.9.25 和 3.13.8 各通过 130 项回归；跨客户端接手与 Ubuntu 未实测。

## 用复现用例验证模板改进（已完成）

2026-11-21 [TPL008-CODEX](../tasks/TPL008-CODEX.md) / codex-eval-20261121。在模板使用说明中增加经验检索与新旧版对照步骤，用分发副本复现并修正任务索引和 CURRENT 的重名分区漏报。Windows 上 Python 3.9.25、3.13.8 各通过 132 项回归。跨客户端接手效率尚未实测。

推送后的 CI 修正见同一任务记录。Windows 检查器测试显式使用 UTF-8，Linux 的 Python 3.9 检查固定在 Ubuntu 24.04。

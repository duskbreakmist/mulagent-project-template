# 母模板维护记录

写入前先 git status 确认 HEAD 与共享文件未变；提交只 add 自己改动的文件，不用 git add .。职责见 [COORDINATION](COORDINATION.md)，旧摘要保留在 [维护历史](history/CURRENT-2026-10.md)。

## 用复现用例验证模板改进（已完成）

2026-11-21 [TPL008-CODEX](tasks/TPL008-CODEX.md) / codex-eval-20261121。在模板使用说明中增加经验检索与新旧版对照步骤，用分发副本复现并修正任务索引和 CURRENT 的重名分区漏报。Windows 上 Python 3.9.25、3.13.8 各通过 132 项回归。跨客户端接手效率尚未实测。

推送后的 CI 修正见同一任务记录。Windows 检查器测试显式使用 UTF-8，Linux 的 Python 3.9 检查固定在 Ubuntu 24.04。

## 任务约束继承与验收记录（已完成）

2026-11-21 [TPL007-CODEX](tasks/TPL007-CODEX.md) / codex-template-20261121：实现 task 约束继承、首写核对、证据记录与标准索引／CURRENT 校验。分发清单 35 项，根状态种子为空。Windows／Python 3.9.25 和 3.13.8 各通过 130 项回归；跨客户端接手与 Ubuntu 未实测。

## SIDECAR001 设计评审（已完成）

2026-10-21 [SIDECAR002-WB](tasks/SIDECAR002-WB.md) / wb-hy4-20261011：只读评审旁路安装设计。方向合理（零侵入、边界诚实、防护完整），三个代价：绑定仪式重（BOOT005“移动后失效”的加强版）、双仓四次跳转日常税、可发现性靠 entry+AGENTS 自觉存在静默失效面。
四条改进候选（单行指针文件、finish 助手、协作仓远程备份指南、doctor 自检）与替代方案 orphan collab 分支+worktree（消灭 bind 但记录随业务远端公开）均未实施，立任务与否由用户裁决。UPDATE001 旧摘要归入维护历史。

## 后续验收

真实客户端额度与停写契约、worktree 并行整合、跨机器恢复及权限隔离的验收标准见 [评估报告](reviews/AUDIT001-CODEX.md#后续验收边界)。发布时按维护 README 核对目标提交的实际 CI，不沿用历史结果。

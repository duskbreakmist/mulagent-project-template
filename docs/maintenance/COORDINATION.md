# 母模板维护协调

- shared_integrator: agy-audit-20261220
- selection_source: 用户 2026-12-20 指令修复审查发现的 10 项问题
- state: active
- default_collaboration_mode: unset
- default_mode_source: unset（单次串行维护不构成全工程默认）
- backup_authorization: 无
- previous_integrator: codex-portable（TPL011-CODEX；此前协调文件停留在 codex-sidecar-20261021）
- last_handoff: 无
- updated: 2026-12-20

## 共享写入范围

当前维护范围见 [TPL014-EVOLVE](tasks/TPL014-EVOLVE.md)：实现系统环境（`config/environments/`）与跨工程领域手册（`config/playbooks/`）、单工程 `docs/lessons.md` 及母模板协议的四层分离，为 `mulagent_template` 增加只读 `digest`／`memory` 子命令并在看板新增「经验与反馈」标签页。本轮仅本地提交，不推送远端、不移动既有标签。前序十项审查修复、多语言规划、便携命令、进度字段、交付入口与旁路安装事实分别保留在 [TPL012-AGY](tasks/TPL012-AGY.md)、[TPL013-I18N](tasks/TPL013-I18N.md)、[TPL011-CODEX](tasks/TPL011-CODEX.md)、[TPL010-CODEX](tasks/TPL010-CODEX.md)、[TPL009-CODEX](tasks/TPL009-CODEX.md) 和 [SIDECAR001-CODEX](tasks/SIDECAR001-CODEX.md)。
同一共享文件由实际整合者串行写入，worker 只写已接受 scope。active 表示当前职责，不表示进程在线、后台监控或自动调度；文件本身不是锁，也不自动通知其他客户端。

## 维护与分发

母仓库用本文件承载真实协调状态；根 .agents/coordination.md 留作业务工程空种子。本文件不进入 manifest。业务工程仍使用自己的根协调记录。
职责变化或接班时记录真实用户指定／预授权、停写和接收事实，遵循[继任指南](../../.agents/guides/coordination.md)；单人普通任务无需重复更新本记录。

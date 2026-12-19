# 母模板维护记录

写入前先 git status 确认 HEAD 与共享文件未变；提交只 add 自己改动的文件，不用 git add .。职责见 [COORDINATION](COORDINATION.md)，旧摘要保留在 [12 月历史](history/CURRENT-2026-12.md)、[11 月历史](history/CURRENT-2026-11.md) 与 [10 月历史](history/CURRENT-2026-10.md)。

## 待办与规划

- [TPL013-I18N](tasks/TPL013-I18N.md)：多语言锚点兼容与安装期英文模板（`init --lang en`）两阶段方案规划（`todo` / `proposed`，待确认启动）。

## 审查十项问题修复与边界收敛（已完成）

2026-12-20 [TPL012-AGY](tasks/TPL012-AGY.md) / agy-audit-20261220。修复 `template_readme.md` 断表与字段计数，清理分发文档历史单轮语态及源工程／个人路径残留；将根 `docs/history` 与 `results` 中的维护产物归位至 `docs/maintenance/` 并扩展全运行目录空骨架防线；统一检查器与看板的任务解析、跨任务父链循环校验和 `.agents/progress.json` 保护；将已停止的 `BOOT002-ZCODE` 归为 `cancelled` 并刷新 `COORDINATION.md`。Windows／Python 3.13.8 通过 145 项全量回归与 35 项维护检查。旧摘要见 [12 月历史](history/CURRENT-2026-12.md)。

## 便携命令与看板组件（已完成）

2026-12-19 [TPL011-CODEX](tasks/TPL011-CODEX.md) / codex-portable。安装目录由用户选择，手动将 bin 加入 PATH。母仓库使用维护任务和单独的空种子校验，业务工程共享本机看板。Windows 回归 141 项及后续 12 项定向检查通过。[使用说明](../../components/dashboard/README.md)。发布复核已修正 Windows 默认日志编码下的看板复用测试，补充[新电脑命令指南](../optional/quickstart.md)。

## 任务进度字段（已完成）

2026-12-19 [TPL010-CODEX](tasks/TPL010-CODEX.md) / codex-progress。两种任务模板和检查器共用版本 1 进度约定，独立看板按叶任务汇总。Windows Python 3.13.8 首跑 132/134，修复后定向复跑 4 项通过，35 项分发检查通过。旧摘要见 [11 月历史](history/CURRENT-2026-11.md)。

## 后续验收

真实客户端额度与停写契约、worktree 并行整合、跨机器恢复及权限隔离的验收标准见 [评估报告](reviews/AUDIT001-CODEX.md#后续验收边界)。发布时按维护 README 核对目标提交的实际 CI，不沿用历史结果。

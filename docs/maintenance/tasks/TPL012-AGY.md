# TPL012-AGY 审查十项问题修复与边界收敛

- status: done
- progress_schema: 1
- module: 模板审计修复
- priority: P1
- summary: 十项文档、非模板残留与校验器对齐问题全部修复，Windows 145 项全量回归通过
- blocker: 无
- parent: 无
- assignment: accepted
- collaboration_mode: serial
- mode_source: 用户本轮明确指令「解决你发现的10错误吧」
- owner: agy-audit-20261220
- created: 2026-12-20
- updated: 2026-12-20
- base_commit: fae605c7585dc3434a8157a597fe1327ffc1bfc1
- version_tag: 无

## Objective

按 [母模板维护说明](../README.md) 与 [文档写作规范](../../../.agents/guides/documentation.md) 修复前序审查报告确认的 10 项问题，保持 35 项默认分发清单与四份根状态种子哈希不变：

1. 修复 [template_readme.md](../../../template_readme.md) 结构表空行断表，并补齐清单内缺失的导航行。
2. 修正 [template_readme.md](../../../template_readme.md) 中 `TEMPLATE-lite.md` 过时的“9 个字段”计数说明。
3. 对齐 [check_template.py](../../../tools/check_template.py) 与看板 [server.py](../../../components/dashboard/server.py) 的任务解析及 `parent` 跨任务循环／缺失父任务校验。
4. 将已永久停止的历史维护任务 `BOOT002-ZCODE` 状态归位为 `cancelled`（保留原整合记录），刷新过时的 [COORDINATION.md](../COORDINATION.md)，并在 `--maintenance` 校验中防止未登记的维护状态漂移。
5. 清理默认分发文件 [.agents/guides/tools.md](../../../.agents/guides/tools.md) 与 [docs/template-usage.md](../../../docs/template-usage.md) 中的“本轮……”单轮任务汇报语态。
6. 在保持 `AGENTS.md` 不超过 15 行约束的前提下，消除电报式省略造成的指代歧义。
7. 对齐 [records.md](../../../.agents/guides/records.md) 与 [看板说明](../../../components/dashboard/README.md) 关于 `.agents/progress.json` 的表述，并在管理器与检查器 `protected()` 中明确保护该工程运行文件。
8. 清理默认分发文件（`.gitattributes`、`tools.md`、`template_readme.md`、`.agents/feedback/README.md`）中的源工程特定痕迹（如 `*.moc3`、`WB` 自报点名）。
9. 将误入根业务骨架目录的母模板维护产物（`docs/history/CURRENT-2026-10.md`、`results/BOOT*`）归位至 `docs/maintenance/`，更新历史相对链接，并将 `--maintenance` 的空目录防线扩展至全部根运行目录（仅允许保留 `README.md` 和 `TEMPLATE*`）。
10. 清理公开可选文档 [docs/optional/agent-relay.md](../../optional/agent-relay.md) 中的本机硬编码绝对路径与个人账户具体余额数字。

验收方法：
- `python tools/check_template.py --root . --maintenance` 通过（`TEMPLATE_OK files=35`）。
- `python -m unittest discover -s tests -v` 全量回归通过（含新增跨任务父链循环／缺失父任务、`.agents/progress.json` 保护及根运行目录空骨架防线测试）。
- `mulagent_template status` 与 `mulagent_template doctor` 验证母模板维护无虚假阻塞。
- 扫描全部活跃 Markdown 的表格语法与本地标题锚点无断裂，`git diff --check` 无空白错误，显式暂存审查后本地提交。

## Scope

母模板仓库 `H:/Project/agent-project-template`（基线 `fae605c7585dc3434a8157a597fe1327ffc1bfc1`）：
- 分发文件：`AGENTS.md`、`template_readme.md`、`.gitattributes`、`.agents/guides/tools.md`、`.agents/guides/records.md`、`.agents/feedback/README.md`、`docs/template-usage.md`、`tools/check_template.py`、`tools/template_manager.py`。
- 维护与可选组件：`components/dashboard/server.py`、`components/dashboard/README.md`、`docs/optional/agent-relay.md`、`docs/maintenance/`（含 `COORDINATION.md`、`CURRENT.md`、`BOOT002-ZCODE.md`、归位的历史与 `results/` 引用更新）及 `tests/`。
- 不修改四份根状态种子（`agents_list.md`、`.agents/coordination.md`、`.agents/tasks/README.md`、`docs/CURRENT.md`），不改变 35 项默认分发清单，不推送远端。

## Completed

- 文档与语态修复：[template_readme.md](../../../template_readme.md)（修复第 88 行空行断表、补齐 4 项清单文件导航、修正 `TEMPLATE-lite.md` 15 个头部字段说明、去特定客户端自报点名）、[AGENTS.md](../../../AGENTS.md)（保持 15 行内消除省略歧义）、[.agents/guides/tools.md](../../../.agents/guides/tools.md) 与 [docs/template-usage.md](../../../docs/template-usage.md)（去除“本轮未发外部通知／本轮默认安装集”等单轮语态）、[.agents/feedback/README.md](../../../.agents/feedback/README.md)（示例 ID 通用化）、[.gitattributes](../../../.gitattributes)（移除 Live2D 专有 `*.moc3`）、[docs/optional/agent-relay.md](../../optional/agent-relay.md)（去除本机硬编码路径与个人账户额度数字）。
- `.agents/progress.json` 保护与口径统一：更新 [.agents/guides/records.md](../../../.agents/guides/records.md) 与 [components/dashboard/README.md](../../../components/dashboard/README.md)，并在 [template_manager.py](../../../tools/template_manager.py) 与 [check_template.py](../../../tools/check_template.py) 的 `protected()` 中将其纳入受保护工程运行记录。
- 根骨架维护产物归位与空目录防线：将原根 `docs/history/CURRENT-2026-10.md` 合并至 [维护历史](../history/CURRENT-2026-10.md) 并删除根副本；将原根 `results/BOOT001-CODEX`～`BOOT004-INTEGRATE` 迁入 `docs/maintenance/results/`，同步更新 [自举审计整合 RUN](../runs/2026-10-11-bootstrap-audit.md) 与 [BOOT001 汇总](../results/BOOT001-CODEX/run-001/comparison/review.md) 链接；扩展 `check_maintenance_seeds` 检查除 `scratch` 外的全部根运行目录仅保留 `README.md` 与 `TEMPLATE*.md`。
- 检查器、看板与维护状态对齐：在 [check_template.py](../../../tools/check_template.py) 与 [server.py](../../../components/dashboard/server.py) 中统一头部切分、`TEMPLATE*` 跳过规则、`parent` 规范化，新增跨任务 `parent` 循环、缺失父任务、子目录任务及未登记活跃维护任务的校验；将已永久停止的 [BOOT002-ZCODE.md](BOOT002-ZCODE.md) 状态归位为 `cancelled`，刷新 [COORDINATION.md](../COORDINATION.md)，并将 `TPL009-CODEX` 摘要归档至 [12 月历史](../history/CURRENT-2026-12.md)。
- 回归用例：更新 [test_distribution_paths.py](../../../tests/test_distribution_paths.py)、[test_progress.py](../../../tests/test_progress.py)、[test_project_template.py](../../../tests/test_project_template.py)。

## Verification

- 环境：Windows PowerShell、Python 3.13.8、Git 2.47.1.windows.2。
- `python tools/check_template.py --root . --maintenance`：`TEMPLATE_OK files=35`（在 `BOOT002-ZCODE` 归位前先实测触发 `活跃维护任务缺少入口` 拦截，归位后通过；四份根状态种子哈希与基准一致）。
- `python -m unittest discover -s tests -v`：145 项测试全部通过（689.380s，OK）。
- `python cli/mulagent_template.py status`：母模板维护下 `任务进度 1/1 (100%)`、`便携工具 1/1 (100%)`、`历史维护 27/27 (100%)`、`模板审计修复 1/1 (100%)`，无虚假阻塞或读取错误。
- 活跃 Markdown 全量扫描：95 份活跃 `.md` 文件无断表、无失效 `#标题锚点`，`AGENTS.md` 为 15 行；`BOOT004-INTEGRATE/received-files.json` 中 6 份外部接收文件迁移后字节 SHA-256 完全一致；`git diff --check` 通过。
- 未验证项：Linux／macOS、Python 3.9 本地解释器及远端 GitHub Actions（本轮未获推送授权，仅本地提交）。

## Remaining

无。

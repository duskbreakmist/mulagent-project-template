# TPL010-CODEX 统一任务进度字段
- status: done
- progress_schema: 1
- module: 任务进度
- priority: P1
- parent: 无
- blocker: 无
- summary: 已验证新装与升级，任务完成后看板按模块刷新
- owner: codex-progress
- assignment: accepted
- collaboration_mode: serial
- mode_source: 用户直接委托本实例整合
- created: 2026-12-19
- updated: 2026-12-19

## Objective
按母模板维护说明及两仓 README，让 Agent 在任务状态改变时更新统一字段。验证两种任务模板、旧任务、取消项、同名估算、临时安装和看板汇总，运行维护检查及回归。

## Scope
Windows 本地 H:/Project/agent-project-template（a9c840e，.agents/template_manifest.json）与 H:/Project/project-dashboard（960b6e6，server.py）。母模板仅修改分发内已有规则、任务模板、检查器及配套测试和维护文档。看板更新读取、显示和兼容测试。保留业务数据及四份空种子。

## Completed
[规范](../../../.agents/guides/records.md#任务进度)、[校验器](../../../tools/check_template.py)、[回归](../../../tests/test_progress.py)。看板保留独立 Git 生命周期。既有业务仓库未更新。

## Verification
Windows / Python 3.13.8。母模板运行 python tools/check_template.py --root . --maintenance（35 项）与 python -m unittest discover -s tests（首次 134 项中 132 项通过，入口行数和业务样例失败。合并入口行、补齐样例字段后，-k test_business_task_delivery -k test_entry_is_short -k ProgressTest 定向复跑 4 项通过，未再全量复跑）。看板 python -m unittest（6 项）、node --check web/app.js 和 Chrome 实页摘要通过。

复验时用 a9c840e 和当前版本按清单各建临时源提交，分别 init --no-git 新版及从旧版 update --no-commit。旧任务字节不变，7 个分发文件升级且无冲突。用两种模板各建一个同模块叶任务，状态为 done 和 blocked，登记活跃索引后检查通过。将后者改为 done 并清除阻塞，两个工程的 server.project 汇总均从 50% 到 100%。未测 Linux、Python 3.9、远端 CI 与跨客户端 Agent 执行率。

## Remaining
无。

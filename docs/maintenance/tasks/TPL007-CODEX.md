# TPL007-CODEX 任务约束继承与验收记录

- status: done
- assignment: accepted
- collaboration_mode: serial
- mode_source: 用户将本轮母模板改进交给当前会话
- owner: codex-template-20261121
- created: 2026-11-21
- updated: 2026-11-21
- base_commit: 14d33433c147cdd0ade4e0a66652ec18c8a23537
- version_tag: 无

## Objective

在现有 task 内记录适用约束、首写目标与可复核验收。通过合成任务验证接手入口、终止状态与标准索引／CURRENT 的一致性检查。

引用[母模板维护约定](../README.md)和[文档写作规范](../../../.agents/guides/documentation.md)。用户要求分发内容与维护记录均不带入真实业务工程信息。验收时对照分发清单、空种子检查和暂存差异。

## Scope

模板协议、任务与交接格式、操作说明、只读检查器、回归测试与维护记录。目标为本母模板 Git 工作树，初始 HEAD 见上。沿用既有分发清单与安装方式。

## Completed

- 两种 task 格式共用约束继承、首写核对和逐项验收流程，交接链接正式 task。
- 新标准任务索引只保留链接和标题。只读检查器兼容旧 status 列，并校验活跃覆盖、错列、重复及索引与 CURRENT 的数量上限。
- 已停止或被替代的任务可标记 `cancelled`，保留原因、既有产出及后继链接。
- 分发清单仍为 35 项。任务索引与 CURRENT 仅更新空种子说明和校验基准。测试使用合成任务与临时仓库。

## Verification

- Windows 上设置 `PYTHONUTF8=1`，用 Python 3.9.25 和 3.13.8 分别执行 `python -m unittest discover -s tests -v`，各 130 项通过。独立安装副本覆盖安装与更新、旧格式兼容、过期入口、完成窗口、业务状态保护和验收流程。
- 将合成工程克隆到另一个目录。两份工作树的 HEAD 与入口相同，按 Scope 比对 `git rev-parse --show-toplevel HEAD` 时仅目标目录匹配。核对后两份工作树均干净。
- Windows／Python 3.9.25 与 3.13.8 执行 `tools/check_template.py --root . --maintenance`，均返回 `TEMPLATE_OK files=35`，含四份空种子校验。
- 逐项审阅差异中的分发文件与维护记录，核对来源材料中的业务标识、路径、任务号、提交与测量数据未进入模板。根任务目录只有空索引与两份格式模板。

## Remaining

本轮未做跨客户端接手实测，也未运行 Ubuntu／远端 CI。自定义任务索引和 CURRENT 区段由各工程核对。

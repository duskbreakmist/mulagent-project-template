# TPL009-CODEX 明确需求文件和交付物入口

- status: done
- assignment: accepted
- collaboration_mode: serial
- mode_source: 用户要求当前会话修改母模板，延续同一会话的单人检查
- owner: codex-template-20261207
- created: 2026-12-07
- base_commit: e53c8ac177ad378ab16d30373740cff11499bf8b

## 范围与验收

按[母模板维护约定](../README.md)和[文档写作规范](../../../.agents/guides/documentation.md)，在业务 README 骨架、模板说明、任务模板和 Agent 入口加入需求投递、交付定位、新建目录和相对路径约定。旁路安装明确业务文件和协作证据的归属。范围限于母仓库的分发文件、相关回归和维护记录。

验收覆盖新装 README 的可见入口、已有业务 README 和文件的更新兼容性、旁路说明的一致性，以及分发检查和 Git 差异检查。输入与交付目录按需创建，已有工程的实际路径优先。

## 交付

- [模板的需求与交付规则](../../../template_readme.md#需求文件与交付物)规定默认目录、按需创建和相对路径。
- [Agent 工作入口](../../../AGENTS.md)和[精简任务模板](../../../.agents/tasks/TEMPLATE-lite.md)要求记录实际文件位置，并在完成回复给出交付链接。
- [安装器](../../../tools/template_manager.py)在新业务 README 顶部显示两个入口。[旁路说明](../../sidecar.md#文件与命令的归属)给出业务文件和验证证据的根目录。

## 验证

- Windows／Python 3.13.8 执行 `python -X utf8 tools/check_template.py --root . --maintenance`，得到 `TEMPLATE_OK files=35`。
- 在独立临时 Git 副本中，先用 `e53c8ac` 执行 `init --commit`，再提交带改动的 35 项分发快照并执行 `update`。更新提交带来新入口规则，同时保留业务 README、`ref/需求.md` 和 `release/交付.md` 的原始字节。用候选快照新装可在 README 顶部看见默认位置。两个工程均通过分发检查，且安装更新均未创建空目录。
- Windows／Python 3.13.8 执行 `python -X utf8 -m unittest discover -s tests -v`，132 项通过，含旁路安装对既有业务仓库的保护。首次运行遇到 Windows 沙箱临时目录权限错误，在允许访问独立测试临时目录后重跑通过。
- `git diff --check` 通过。本轮验证范围为 Windows 本地副本。Linux、Python 3.9 和远端 CI 未运行。

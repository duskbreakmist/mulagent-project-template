# TPL014-EVOLVE 四层经验分离、反馈聚合与轻量自进化实现

- status: done
- progress_schema: 1
- module: 经验与自进化
- priority: P1
- summary: 已实现系统环境／领域手册分离、跨工程反馈只读聚合 CLI 与看板视图，45 项定向回归与维护检查通过
- blocker: 无
- parent: 无
- assignment: accepted
- collaboration_mode: serial
- mode_source: 用户 2026-12-20 指令「请把你的方案记录并实现 同时是不是可以把一些系统环境等和工程经验分开」
- owner: agy-audit-20261220
- created: 2026-12-20
- updated: 2026-12-20
- base_commit: 86aaddc2892ac4310c85ca7ef5299c401298e7c1
- version_tag: 无

## Objective

按 [母模板维护说明](../README.md) 与 [文档写作规范](../../../.agents/guides/documentation.md)，记录并落地轻量高信噪比的「四层经验分离 ＋ 跨工程反馈聚合与半自动自进化」机制，保持 35 项默认业务分发清单与四份空状态种子不变：

1. **四层物理分离**：
   - **系统与环境档案（`config/environments/<slug>.md`）**：记录本机 OS／编码、工具链路径、SSH／WSL／开发板目标环境及连接核验命令（纯本地忽略，不含凭据，不混入技术经验）。
   - **跨工程技术领域手册（`config/playbooks/<slug>.md`）**：按技术栈维护可跨机器复用的踩坑活手册（仅记“失败→根因→已验证解法→证据”，不含单机私有路径）。
   - **单工程业务经验（业务仓库 `docs/lessons.md`）**：记录单个代码库特有的模块与资产踩坑，随业务 Git 版本化。
   - **通用协作协议（母模板 35 项 ＋ 检查器）**：跨领域协作摩擦经聚合审阅后提炼为维护 task，遵循“规则预算守恒”（优先工具化下沉，保持 `AGENTS.md <= 15 行`）。
2. **核心聚合与知识库模块**：
   - 在看板后端新增只读聚合能力：扫描 `config/projects.json` 已登记工程的 `.agents/feedback/`、任务中的 `Problems`／`blocker`／`模板备注` 及业务 `docs/lessons.md` 概览，同时读取本地 `config/environments/` 与 `config/playbooks/`。
   - 支持导出本地忽略的汇总报告 `config/feedback-digest.md`，对业务工程完全只读。
3. **便携 CLI 与看板集成**：
   - `mulagent_template digest [--no-write]`：生成或预览跨工程反馈与阻塞摘要报告。
   - `mulagent_template memory list|init|search`：按 `env`（系统环境）与 `playbook`（领域手册）分类列出、从模板创建、跨层检索（含业务 `docs/lessons.md` 与 `.agents/feedback/`）。
   - `Project Dashboard` 新增「经验与反馈」标签页，分栏展示跨工程反馈／问题线索、系统环境档案、领域技术手册与各工程 `docs/lessons.md`，支持顶部搜索联动。
4. **示例模板与完整方案文档**：
   - 提供受跟踪的 `config/environment.example.md` 与 `config/playbook.example.md`（更新 `config/.gitignore` 白名单），确保运行时实例文件仍被忽略、不影响 `self-update`。
   - 编写 [docs/optional/evolution.md](../../optional/evolution.md)，并在 `README.md`、`components/dashboard/README.md`、`.agents/guides/records.md` 补充衔接说明。

验收方法：
- 新增单元测试覆盖 `env` / `playbook` 初始化与分类隔离、跨工程 `.agents/feedback/` 与任务 `Problems`／`模板备注` 只读提取、`digest` 生成、`memory search` 跨层搜索、看板 API 输出及前端 JS 语法检查。
- `python tools/check_template.py --root . --maintenance`（`TEMPLATE_OK files=35`）、相关及全量测试、`mulagent_template` 实机子命令核验、`git diff --cached --check` 通过并本地提交。

## Scope

母模板仓库 `H:/Project/agent-project-template`（基线 `86aaddc2892ac4310c85ca7ef5299c401298e7c1`）：
- `components/dashboard/server.py`、`components/dashboard/web/index.html`、`components/dashboard/web/app.js`、`components/dashboard/README.md`
- `cli/mulagent_template.py`
- `config/.gitignore`、`config/environment.example.md`、`config/playbook.example.md`
- `docs/optional/evolution.md`、`README.md`、`.agents/guides/records.md`
- `tests/test_dashboard.py`、`tests/test_portable.py`
- `docs/maintenance/CURRENT.md`、`docs/maintenance/COORDINATION.md`、`docs/maintenance/tasks/TPL014-EVOLVE.md`

## Completed

- 分层聚合与检索模块：[components/dashboard/memory.py](../../../components/dashboard/memory.py)，支持 `config/environments/*.md`（系统环境）与 `config/playbooks/*.md`（领域手册）隔离初始化、列表与搜索，支持跨已登记工程只读扫描 `.agents/feedback/`、任务 `Problems`／`模板备注`、单工程 `docs/lessons.md` 并生成本地忽略的 `config/feedback-digest.md`（自动过滤模板默认占位文本）。
- 便携命令与看板集成：[cli/mulagent_template.py](../../../cli/mulagent_template.py) 新增 `digest [--no-write] [--include-maintenance]` 与 `memory list|init|search`；[components/dashboard/server.py](../../../components/dashboard/server.py)、[index.html](../../../components/dashboard/web/index.html) 与 [app.js](../../../components/dashboard/web/app.js) 新增「经验与反馈」只读标签页及搜索联动。
- 示例模板与忽略边界：[config/.gitignore](../../../config/.gitignore)、[config/environment.example.md](../../../config/environment.example.md)、[config/playbook.example.md](../../../config/playbook.example.md)（运行时本地实例文件继续被 Git 忽略，不影响 `self-update`）。
- 方案与文档记录：[docs/optional/evolution.md](../../optional/evolution.md)、[README.md](../../../README.md)、[components/dashboard/README.md](../../../components/dashboard/README.md)、[.agents/guides/records.md](../../../.agents/guides/records.md)。
- 单元测试：[tests/test_dashboard.py](../../../tests/test_dashboard.py)（`test_four_layer_memory_and_digest`）与 [tests/test_portable.py](../../../tests/test_portable.py)（便携生命周期覆盖 `memory init/list/search` 与 `digest`）。

## Verification

- 环境：Windows PowerShell、Python 3.13.8、Node.js（JS 语法校验）、Git 2.47.1.windows.2。
- `python tools/check_template.py --root . --maintenance`：`TEMPLATE_OK files=35`（4 份根状态种子与全运行目录空骨架通过）。
- 定向回归 `python -m unittest tests/test_dashboard.py tests/test_portable.py tests/test_distribution_paths.py tests/test_progress.py tests/test_project_template.py -v`：45 项全部通过（本次未修改 `template_manager.py` 安装／合并代码，前轮 `2aa2359` 已通过 145 项全量回归）。
- `node --check components/dashboard/web/app.js`：语法校验通过。
- CLI 实测：`python cli/mulagent_template.py memory list`、`python cli/mulagent_template.py digest --no-write`、`python cli/mulagent_template.py status` 输出正确，工作区无私有配置泄漏。
- 活跃 Markdown 全量链接、标题锚点与表格语法扫描通过；`git diff --cached --check` 无空白错误。
- 未验证项：浏览器页面人工点击视觉排版、Linux／macOS、Python 3.9 本地运行及远端 CI（本轮仅本地提交）。

## Remaining

无。

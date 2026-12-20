# 便携命令与项目看板

[安装与手动配置 PATH](../../README.md) 后，在任意工程根目录使用 `mulagent_template`。Windows 可直接用安装目录下的 [bin/mulagent_template.cmd](../../bin/mulagent_template.cmd)，Linux/macOS 使用 [bin/mulagent_template](../../bin/mulagent_template)。只需 Python 3.9+、Git 和浏览器。无数据库，无常驻服务安装。

## 常用操作

| 命令 | 行为 |
| --- | --- |
| `mulagent_template version` | 打印路径和当前工具提交 |
| `mulagent_template doctor` | 检查 Python、Git、母模板和登记错误 |
| `mulagent_template init --name "演示"` | 在空目录创建独立 Git 基线、检查并登记。省略名称则用目录名，--no-register 跳过登记 |
| `mulagent_template init --root H:\Work\协作 --sidecar H:\Work\业务` | 建立独立协作目录并登记它，已有业务仓库须有提交。详见[旁路说明](../../docs/sidecar.md) |
| `mulagent_template register --root H:\Work\已有项目` | 登记包含 .agents 的目录，已登记时保留原估算 |
| `mulagent_template unregister --yes` | 移除当前登记和个人估算，保留工程文件。内置母仓库保留 |
| `mulagent_template list` | 列出登记路径及读取异常 |
| `mulagent_template status` | 在终端查看当前工程模块统计，未登记的项目也可以查看 |
| `mulagent_template dashboard` | 前台启动并打开浏览器，Ctrl+C 停止。--no-open 不打开浏览器，--port 可指定端口 |
| `mulagent_template digest` | 只读扫描已登记工程的反馈、任务 Problems／模板备注与分层档案，生成 `config/feedback-digest.md`（`--no-write` 仅预览） |
| `mulagent_template memory list` | 列出本机系统环境档案（`config/environments/`）与跨工程领域手册（`config/playbooks/`），支持 `--kind env\|playbook` |
| `mulagent_template memory init env\|playbook <名称>` | 按示例模板初始化本机系统环境档案或技术领域活手册，可加 `--title` |
| `mulagent_template memory search "<关键词>"` | 跨本机环境档案、领域手册、已登记工程 `docs/lessons.md` 与 `.agents/feedback/` 检索 |
| `mulagent_template check` | 一次报告当前工程可独立检查的问题，母仓库自动启用维护模式 |
| `mulagent_template check --all` | 依次检查已登记工程。加 `--root H:\Project` 时改为在指定目录递归查找模板安装 |
| `mulagent_template repair --preview` | 只读展示可修复差异和仍需人工核对的问题。省略 --preview 也是预览 |
| `mulagent_template repair --apply` | 在一个业务工程备份原文、应用可确定的修复并复检，不暂存或提交 |
| `mulagent_template update --check` | 预览业务更新，去掉 --check 后按模板管理器规则自动提交并检查 |
| `mulagent_template self-update` | 从任意目录对安装仓库执行 git pull --ff-only origin main 并校验，要求 main 且工作区干净。更新服务代码后重启看板 |

工程命令默认以当前目录为根，可用 --root 指定。init 和 update 支持 --source 和 --ref，来源与引用会保存在业务基线中。首次默认跟随 GitHub main。本地 Git 源只读取提交，移动源目录后按[更新说明](../../docs/template-usage.md)切换来源。已有业务资料的旧目录先评估 adopt，勿执行 init。仅使用可信来源。需要处理冲突、绑定或恢复时仍可使用工程自带的管理脚本。

## 集中检查与修复

```powershell
mulagent_template check --all --root H:\Project
mulagent_template repair --root H:\Project\Example --preview
mulagent_template repair --root H:\Project\Example --apply
git -C H:\Project\Example diff
```

只读检查按文件、链接、任务和索引行继续收集错误，结果去重。清单不可读或格式不支持时，依赖它的检查无法运行，先恢复清单。只读目录扫描以 `.agents/template-state.json` 为安装标志，跳过链接目录、工作树缓存与常见依赖目录。仅登记模式会列出并跳过没有安装标志的看板项目。扫描异常和检查失败均返回非零退出码。

修复工具在安装目录中运行，使用工具自带的检查器。只对第二版业务模板的 `.agents/tasks/README.md` 和 `docs/CURRENT.md` 生成候选，按以下原则处理。

- 对普通行内链接，只调整向上层数，要求工程内恰有一个同路径尾部的文件。围栏示例和行内代码保持原样。
- 标准任务表以任务头的状态为准，重排同构表的行，纠正旧版状态列，保留占位行中的说明文字。两列表可补入标题明确的活跃任务。最近完成保留 10 条，溢出行移到同文件历史索引。
- CURRENT 中结构明确的任务列表或三级标题摘要按状态归类，最近完成保留 3 条，其他摘要整段保留在同文件历史区。复杂混排、父任务推断、跨仓依赖、模板种子及业务正文由人工确认。

预览不创建文件。应用时重新计算方案，以模板更新锁串行写入，原文备份在打印出的 `.agents/template-updates/repair-*/` 下。写入失败时尝试还原已写且未被他人变更的文件。需要手动恢复时先比较差异，再从备份取回相应内容。检查仍有人工项时命令返回非零，即使部分安全修复已写入。批量检查不会触发修复。

## 数据与自维护

- 安装位置跟随启动器。项目数据保留在各自工程，业务工程读取 .agents/tasks，母仓库读取 docs/maintenance/tasks。每 3 秒刷新，搜索、任务树、任务看板、负责人和最近更新共用任务头。维护规则见[维护说明](../../docs/maintenance/README.md)。
- [进度字段](../../.agents/guides/records.md#任务进度)驱动统计。仅统计未取消的叶任务，done 算完成。自动统计显示同模块最新日期的叶任务摘要，同一天按 ID 排序取最后一项。历史任务缺少模块时归入历史维护或未分类。
- 默认目录列表见 [projects.example.json](../../config/projects.example.json)，相对路径以安装根为准。首次写入产生 config/projects.json，保存登记与个人估算；`config/environments/`、`config/playbooks/` 与 `config/feedback-digest.md` 分别保存本机系统环境档案、跨工程技术领域手册与反馈聚合报告，Git 均忽略这些个人文件（仅保留 `.example` 示例模板），不影响 `self-update`。看板「经验与反馈」标签页只读展示四层档案与跨工程反馈线索，详细流程见[四层经验分离与轻量自进化](../../docs/optional/evolution.md)。工具下载的工作副本放入 config/cache，结束后清理。Python、浏览器和 Git 自身缓存由各自环境决定。
- 日常自动统计无需额外配置文件。本地估算可在网页编辑；若工程需随仓库共享只读估算，可按需放置 `.agents/progress.json`（母模板用 `docs/maintenance/progress.json`），例如 `{"modules":[{"name":"导出","progress":40,"summary":"验收中","tasks":["TASK-001"]}]}`。工程估算优先于本地估算且受模板更新保护，实际叶任务计数始终独立。看板不会代替 Agent 修改源任务。
- 迁移旧独立版时，停止旧服务，备份两份登记表，将旧 projects 数组中的项目合并到 config/projects.json。将旧相对路径按旧服务目录解析为绝对路径，保留新配置中指向当前安装的点号条目。备份后再卸载或移动安装目录，业务路径改变时重新登记。
- 仅监听本机 127.0.0.1，默认端口 8765。重复调用复用本安装的服务。仅用于可信本机环境，同机其他进程可能访问项目资料。写入冲突时重新载入，确认没有写入进程后才处理异常残留的 config/projects.tmp。

## 回归

在母仓库执行 `python -m unittest discover -s tests -p test_portable.py -v` 和 `python -m unittest discover -s tests -p test_dashboard.py -v`，再按维护说明执行全量检查。

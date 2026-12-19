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
| `mulagent_template check` | 检查当前模板，母仓库自动启用维护模式 |
| `mulagent_template update --check` | 预览业务更新，去掉 --check 后按模板管理器规则自动提交并检查 |
| `mulagent_template self-update` | 从任意目录对安装仓库执行 git pull --ff-only origin main 并校验，要求 main 且工作区干净。更新服务代码后重启看板 |

工程命令默认以当前目录为根，可用 --root 指定。init 和 update 支持 --source 和 --ref，来源与引用会保存在业务基线中。首次默认跟随 GitHub main。本地 Git 源只读取提交，移动源目录后按[更新说明](../../docs/template-usage.md)切换来源。已有业务资料的旧目录先评估 adopt，勿执行 init。仅使用可信来源。需要处理冲突、绑定或恢复时仍可使用工程自带的管理脚本。

## 数据与自维护

- 安装位置跟随启动器。项目数据保留在各自工程，业务工程读取 .agents/tasks，母仓库读取 docs/maintenance/tasks。每 3 秒刷新，搜索、任务树、任务看板、负责人和最近更新共用任务头。维护规则见[维护说明](../../docs/maintenance/README.md)。
- [进度字段](../../.agents/guides/records.md#任务进度)驱动统计。仅统计未取消的叶任务，done 算完成。自动统计显示同模块最新日期的叶任务摘要，同一天按 ID 排序取最后一项。历史任务缺少模块时归入历史维护或未分类。
- 默认目录列表见 [projects.example.json](../../config/projects.example.json)，相对路径以安装根为准。首次写入产生 config/projects.json，保存登记与个人估算；`config/environments/`、`config/playbooks/` 与 `config/feedback-digest.md` 分别保存本机系统环境档案、跨工程技术领域手册与反馈聚合报告，Git 均忽略这些个人文件（仅保留 `.example` 示例模板），不影响 `self-update`。看板「经验与反馈」标签页只读展示四层档案与跨工程反馈线索，详细流程见[四层经验分离与轻量自进化](../../docs/optional/evolution.md)。工具下载的工作副本放入 config/cache，结束后清理。Python、浏览器和 Git 自身缓存由各自环境决定。
- 日常自动统计无需额外配置文件。本地估算可在网页编辑；若工程需随仓库共享只读估算，可按需放置 `.agents/progress.json`（母模板用 `docs/maintenance/progress.json`），例如 `{"modules":[{"name":"导出","progress":40,"summary":"验收中","tasks":["TASK-001"]}]}`。工程估算优先于本地估算且受模板更新保护，实际叶任务计数始终独立。看板不会代替 Agent 修改源任务。
- 迁移旧独立版时，停止旧服务，备份两份登记表，将旧 projects 数组中的项目合并到 config/projects.json。将旧相对路径按旧服务目录解析为绝对路径，保留新配置中指向当前安装的点号条目。备份后再卸载或移动安装目录，业务路径改变时重新登记。
- 仅监听本机 127.0.0.1，默认端口 8765。重复调用复用本安装的服务。仅用于可信本机环境，同机其他进程可能访问项目资料。写入冲突时重新载入，确认没有写入进程后才处理异常残留的 config/projects.tmp。

## 回归

在母仓库执行 `python -m unittest discover -s tests -p test_portable.py -v` 和 `python -m unittest discover -s tests -p test_dashboard.py -v`，再按维护说明执行全量检查。

# 多 Agent 工程协作模板

为单人开发、跨工具接力、worktree 分工和独立对照提供仓库规则：短 AGENTS 入口、按需指南、任务与交接记录，以及保护业务定制的安装更新工具。

[任务进度字段](.agents/guides/records.md#任务进度)由两种任务模板共用。[Project Dashboard](components/dashboard/README.md) 随工具仓库提供，从任务头汇总进度，业务工程保留轻量分发。

业务工程拥有独立 Git 历史。AI 按实际需求与实现维护业务 README 的项目概述、功能和运行方式；模板使用说明保存在 `template_readme.md`。

新工程的业务 README 会提示把需求附件放在 `inputs/`，到 `deliverables/` 取正式交付。已有工程沿用自己的目录，在业务 README 中标明实际入口。[需求文件与交付物](template_readme.md#需求文件与交付物)

维护本仓库时，也可以把需求材料放在 `inputs/<任务名>/`。模板规则和程序通过 Git 提交交付，有独立交付文件时使用 `deliverables/<任务编号>/`。从[母模板维护记录](docs/maintenance/CURRENT.md)可找到每项任务及其验证结果。

## 推荐用法 · 安装一次，多个工程共用

首次使用可按[新电脑安装与日常命令](docs/optional/quickstart.md)逐步操作。

准备 Git、Python 3.9+ 和自己的 Git 提交身份。自行选择工具仓库位置。Windows 需要能执行 python，Linux 和 macOS 使用 python3。已有包含 bin 的母仓库可直接使用，跳过克隆。

```powershell
git clone --branch main https://github.com/duskbreakmist/mulagent-project-template.git "H:\Tools\mulagent_template"
```

自行将实际目录下的 **bin** 加入用户 PATH，重开终端。也可只为本次 PowerShell 会话设置环境变量。

```powershell
$env:Path = "H:\Tools\mulagent_template\bin;$env:Path"
mulagent_template version
mulagent_template doctor
```

不配置 PATH 时，可直接执行 `& "H:\Tools\mulagent_template\bin\mulagent_template.cmd" doctor`。Linux/macOS 可执行 `export PATH="$HOME/tools/mulagent_template/bin:$PATH"`，按实际位置调整。启动器不写入系统 PATH、注册表或用户配置目录。

在工具仓库外的**空业务目录**执行以下命令。init 默认从 GitHub main 读取模板，自动创建初始提交、检查并登记。需要离线安装时指定已提交的本地源，例如 `mulagent_template init --source "H:\Tools\mulagent_template" --ref main`，后续更新沿用该路径。

```powershell
mulagent_template init
mulagent_template dashboard
```

可用 `mulagent_template check --all` 汇总已登记工程的问题。在单个工程执行 `mulagent_template repair --preview` 审阅差异，确认后用 `mulagent_template repair --apply` 备份、应用并复检。详见[集中检查与修复](components/dashboard/README.md#集中检查与修复)。

已有模板工程运行 `mulagent_template register`。业务模板更新用 `mulagent_template update`，工具仓库升级用 `mulagent_template self-update`。本机系统环境档案与跨工程技术领域手册可用 `mulagent_template memory` 分层维护，跨工程协议反馈可用 `mulagent_template digest` 只读聚合供母模板迭代。母仓库本身默认列入看板，直接执行 `mulagent_template check` 会检查维护记录和空种子。详见[命令和配置](components/dashboard/README.md)与[四层经验分离与轻量自进化](docs/optional/evolution.md)。

## 兼容用法 · 直接调用管理脚本

需要 Python 3.9+、Git 和自己的真实 Git 提交身份；若系统使用 `python3`，替换下面的 `python`。在**新的空业务工程目录**执行，工具仓库放在同级目录：

```powershell
git clone --branch main https://github.com/duskbreakmist/mulagent-project-template.git ../agent-template-tools
python ../agent-template-tools/tools/template_manager.py init --root . --ref main --commit
python tools/check_template.py --root .
```

`--ref main` 表示跟随来源仓库的 main 分支，每次更新取得该分支的新提交，可能包含尚未发布为标签的改动。init 创建独立业务 Git 基线，并生成供 AI 维护的业务 README。

同级工具目录已存在时，先确认工具仓库位于 main 分支并执行 `git -C ../agent-template-tools pull --ff-only`，再从 init 命令继续。已有业务文件时使用[旧工程接入流程](docs/template-usage.md#4-已经复制旧模板或用-github-模板按钮创建的工程)。

## 日常更新业务工程

先保存现有业务改动，确认工作区与暂存区干净，再在业务工程根目录执行：

```powershell
python tools/template_manager.py update --check
python tools/template_manager.py update
python tools/check_template.py --root .
```

当前 main 版本的 `update` 默认自动提交本次变更的模板文件与 `.agents/template-state.json`。无更新时不创建空提交；冲突时保留报告，停止应用。更新后审阅提交并运行业务工程自己的测试。

需要先审阅再提交时，使用 `python tools/template_manager.py update --no-commit`。AI 读取规则后，也可在聊天中输入 `update` 请求执行更新。工具不自动推送；业务 README、实际登记、任务与进度由业务工程保留。

## 版本选择与切换

| 选择 | 参数 | 后续不带参数的 update |
| --- | --- | --- |
| 非固定版本 | `--ref main` | 跟随来源仓库的 main 新提交 |
| 固定发布版本 | `--ref v0.2.0` | 继续使用该标签 |

**从固定版本切换为非固定版本**，在业务工程根目录执行：

```powershell
python tools/template_manager.py update --ref main --check
python tools/template_manager.py update --ref main
```

成功应用后保存 main 引用，以后直接运行 `update` 即可。省略 `--ref` 会沿用已保存的引用，不能让原本固定的标签自动变成 main。

旧工程内的工具不支持 `--ref` 或自动提交时，先取得最新 main 工具，再使用同级工具升级：

```powershell
python ../agent-template-tools/tools/template_manager.py update --root . --ref main --check
python ../agent-template-tools/tools/template_manager.py update --root . --ref main
```

需要固定版本时，在另一个空业务工程目录使用已获取的工具：

```powershell
python ../agent-template-tools/tools/template_manager.py init --root . --ref v0.2.0 --commit
```

固定版本内的工具行为以对应版本为准。来源切换、离线安装、冲突处理和手动提交见[完整安装与更新说明](docs/template-usage.md)。

## 可选旁路安装

已有 Git 业务工程可选[旁路安装](docs/sidecar.md)，默认安装方式不变。新 Agent 打开独立协作文件夹，首次显示该目录性质及指向的业务路径；协作记录与业务代码分别提交：

```powershell
python agent-template-tools/tools/template_manager.py init --mode sidecar --root my-app-collab --project-root my-app --ref main --commit
python my-app-collab/tools/template_manager.py entry --root my-app-collab
```

以上命令在两个目录的父目录执行；业务仓库须已有提交，协作目录须为空。绑定恢复、双目录权限与首次提示边界见旁路说明。

## 可选协作工作台

在业务工程根目录运行同级工具中的工作台：

```powershell
python ../agent-template-tools/tools/agent_workbench.py --root . serve
```

打开终端打印的完整本地 URL，登记实例并创建／认领任务。工作台提供进度、消息、检查点和人工接手；服务需要保持运行，各客户端的启动与额度检测仍需显式适配。详见[工作台用法与接入提示词](docs/optional/agent-workbench.md)。

## 文档与目录

| 入口 | 内容 |
| --- | --- |
| [AGENTS.md](AGENTS.md) | AI 工作入口与必需规则 |
| [template_readme.md](template_readme.md) | 模板使用须知、工程约定与协作原理 |
| [docs/template-usage.md](docs/template-usage.md) | 安装、旧工程接入、版本切换与冲突恢复 |
| [.agents/](.agents/PROTOCOL.md) | 核心协议、按需指南和任务／交接格式 |
| [.agents/template_manifest.json](.agents/template_manifest.json) | 默认分发清单；仅包含通用骨架 |
| [docs/maintenance/](docs/maintenance/README.md) | 母模板开发、测试与维护记录 |

默认分发 35 项，init 另生成业务 README。母仓库介绍、测试、CI、维护历史和可选工作台不由安装器复制到业务工程。`TEMPLATE_OK` 表示模板检查通过，业务功能仍需自身构建与测试验收。

## 母模板维护与许可

更新母模板工具仓库时，在该仓库的 main 分支执行 `git pull --ff-only`；更新业务工程使用前面的 `template_manager.py update`。源码与测试位于 `tools/`、`tests/`，维护流程见[维护入口](docs/maintenance/README.md)，文档按[写作规范](.agents/guides/documentation.md)维护。

模板采用 [Apache-2.0](.agents/licenses/Apache-2.0.txt)，范围见[许可说明](.agents/licenses/README.md)。许可文件安装到 `.agents/licenses/`，保留业务工程自己的根 LICENSE。

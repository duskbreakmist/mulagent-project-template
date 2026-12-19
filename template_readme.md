# 模板使用须知

这是可直接复制的多文件 Agent 协作模板。规则、模板正文和程序分开存放，减少日常读取量；复制后即具备完整目录骨架。

现在也可从独立 [GitHub 母模板仓库](https://github.com/duskbreakmist/mulagent-project-template) 用命令安装及更新；见 [安装与更新说明](docs/template-usage.md)。复制旧工程时先 adopt 建立可追溯基线，不能直接整目录覆盖。

## 进度看板

Agent 在工作中维护[任务进度](.agents/guides/records.md#任务进度)。可选独立工具 Project Dashboard 登记各协作根后直接汇总。无需数据库，未使用看板也可直接读任务头。

## README 的归属

母仓库README.md只留在母仓库；本文件是分发给业务工程的模板说明。业务README由init独立生成，属于业务文档，不在新清单或template-state文件基线中，仍应由业务Git正常记录。

当前新清单为35项，init另生成精简README；手工只复制清单时须自己建立业务README。更新不为已有工程新建README；旧基线里的README迁出管理范围，但文件及业务定制保留。旧版清单仍按原发布版本兼容。

## 工程约定

业务工程安装后，将独立生成的 README 改为自己的项目说明，并在本节或它引用的文档集中记录下面六项。已有规范直接引用；业务代码修改前确认相关约定。技术栈或命令尚不清楚时，首个 task 可以调查、运行现有检查并补齐，避免猜测规范或阻塞任务登记。

| 约定 | 需要写清的内容 |
| --- | --- |
| 技术栈、依赖与环境 | 语言／工具版本、依赖安装命令、锁文件或无第三方依赖的明确说明 |
| 目录与模块边界 | 源码、测试、资源、过程文件与正式交付物的位置，以及模块职责 |
| 代码、命名与错误处理 | 沿用的风格／格式化配置、公共接口和错误约定；新规则的实际来源 |
| 构建、测试与静态检查 | 可在工程根运行的命令、需要的环境和预期成功标准；不适用项写明原因 |
| 敏感文件与忽略项 | 本地配置、凭据和生成产物的位置；对应.gitignore／示例配置／资产管理约定 |
| 审查、验收与发布 | 功能验收标准、实际整合者、必需检查、业务CI与发布／回退步骤；尚未部署的项目明确当前边界 |

AI 首次明确业务需求后，将生成的 README 占位说明改为项目实际概述，写明用途、目标用户、已实现功能及运行／验证入口；功能、目录或命令变化时主动同步。先读现有内容并保留业务说明与工程约定，不把模板安装教程当项目概述，不把计划写成已实现功能；未知项标明待调查。用户明确限制文档改动时遵循其要求。模板使用说明保留在本文。

业务 README 链接 [CURRENT](docs/CURRENT.md) 供接手导航。task 引用适用的工程条款，补充本任务的要求、检查方法与证据位置。业务验收标准由目标工程定义。母模板维护按其开发入口执行。

## 需求文件与交付物

在业务 README 靠前位置写清「需求文件放这里」和「正式交付到这里」。已有工程采用当前约定的目录，例如 `ref/` 或 `release/`。没有约定时，从业务工程根目录使用以下默认位置。

| 用途 | 默认位置 |
| --- | --- |
| 用户投递需求说明、截图和原始附件 | `inputs/<任务名>/`。用户可以用任务名先放文件，Agent 登记后在 task 中保留原件路径。 |
| 用户领取最终报告、模型或交付包 | `deliverables/<任务编号或任务名>/`。纯代码任务可以直接交付源码路径和提交。 |
| 构建、试跑和临时预览 | 沿用工程现有的 `build/` 等临时位置。独立对照继续使用 [results](results/README.md) 的专用目录。 |

先复用现有目录，有文件时再创建需要的子目录。需要新增顶层目录时，在业务 README 写明用途和 Git 跟踪约定。原始附件保留原件，生成文件写入约定的输出位置。

在 task 中记输入文件和预期交付位置，完成后记实际交付文件，同一文件也在完成回复中给出可点击链接。路径写法如下。

- 同仓库的 Markdown 链接相对当前文档，例如 `.agents/tasks/DEV001.md` 链接 `../../deliverables/DEV001/report.md`。用文字记录文件位置时注明所属根目录，命令示例明确从哪个目录执行。
- 跨仓库或跨环境时，记录「仓库或环境 + 相对对应根目录的路径」，必要时附提交 SHA。交付文件仅在本机、虚拟机或服务器可用时，说明用户可如何获取。旁路模式的根目录归属见[旁路说明](docs/sidecar.md#文件与命令的归属)。

## 1. 新建工程怎么用

1. 推荐使用 init，只分发清单中的骨架。手工复制时按 .agents/template_manifest.json 的 required 列表复制到工程根目录，包含隐藏文件；不复制母仓库 .git、tests、docs/maintenance 或可选工具，也不只复制 AGENTS.md。
2. 默认模板中没有任何已登记 Agent、真实任务、厂商职责、绝对路径或本工程报告。首个 Agent 读 AGENTS 与核心协议，在用户实际任务范围内登记自己、创建任务并更新 docs/CURRENT.md。
3. 首个 Agent 可以在本次用户任务范围内兼任 integrator，登记 [.agents/coordination.md](.agents/coordination.md) 的实际来源与范围，不作为永久任命。任务 integrator 另记在 task；后续 Agent 的登记请求写自己的消息，由实际负责人串行汇总；未回复不能算同意。
4. **默认纳入 Git 管理**：首次实质修改前按 [Git 指南](.agents/guides/git.md) 检查已有仓库与忽略项；确认无仓库才由 integrator 初始化，保留已有身份／配置。每次交付前验证、显式暂存、审查并提交；复制文件本身不等于已经初始化或提交。
5. 可选运行下面的只读检查；正常使用这套文字约定不依赖 Python：

```powershell
python tools/check_template.py --root .
```

检查工具需要 Python 3.9+，使用标准库，只读校验 v2 核心协议／工具锚点、受管理 Python 语法、本地链接、任务状态和[标准记录分区与上限](.agents/guides/records.md#登记索引与稳定路径)。母仓库使用 `--maintenance` 额外检查维护入口、记录链接与任务状态。

## 2. 放入已有工程

需要将记录与代码分开时，可选择[旁路安装](docs/sidecar.md)。模板装入独立协作 Git，新 Agent 默认打开协作文件夹，首次提示指向的业务路径；业务源码与文档仍在原仓库。旁路使用协作 README，业务 README 维护要求作用于绑定的业务仓库。

先比较现有规则与路径。业务README保留并自行补工程约定引用；AGENTS.md、.gitignore、.gitattributes、agents_list.md、docs/CURRENT.md 可能已存在，**合并所需条目，不直接覆盖**。当前工程若已经使用其他任务目录或记录路径，要同步调整入口和协议。

复制行为由用户或实际工具执行；模板不会自行复制、通知其他应用或启动后台程序。不同工具是否自动读取 AGENTS 需实际确认，必要时在任务提示里要求读取。

## 3. 结构与目的

| 路径 | 职责 | 谁／何时读取 |
| --- | --- | --- |
| [AGENTS.md](AGENTS.md) | 短入口、必须遵守的少量边界与索引 | 新会话；规则变化时复读 |
| [.agents/PROTOCOL.md](.agents/PROTOCOL.md) | 所有权、状态与沟通核心规则 | 初次参与或协议变化 |
| [agents_list.md](agents_list.md) | 身份、能力来源与角色登记 | 参与／成员变化时 |
| [.agents/coordination.md](.agents/coordination.md) | 共享文件汇总者、指定来源和委派／接班状态 | 领取共享写入或接班时 |
| [.agents/guides/coordination.md](.agents/guides/coordination.md) | 指定、空窗、继任、争议与故障恢复 | 接班／冲突时 |
| [.agents/guides/tools.md](.agents/guides/tools.md) | 客户端加载机制及可选通信边界 | 首次接入／加载排错时 |
| [.agents/guides/documentation.md](.agents/guides/documentation.md) | Microsoft 主写作参考、Google 补充、Diátaxis、GFM 与 RFC 约束词 | 新增／修改技术文档或协议时 |
| [.agents/tasks/](.agents/tasks/README.md) | 活跃／近期索引，单人 lite 或多人完整任务 | 当前 task 和相关依赖 |
| [.agents/guides/records.md](.agents/guides/records.md) | 精简路径、摘要窗口、归档和标识 | 记录变重／交接／整理时 |
| [.agents/messages/](.agents/messages/README.md) | 按任务和作者保存请求、回复、接收确认 | 真正需要讨论时 |
| [.agents/handoffs/](.agents/handoffs/README.md) | 已完成、剩余、失败、证据、下一步 | 暂停、交付或接手时 |
| [.agents/feedback/](.agents/feedback/README.md) | 模板使用意见与各作者独立评审 | 遇到问题／改进模板时；无反馈不必读 |
| [.agents/guides/git.md](.agents/guides/git.md) | 仓库配置、worktree 与整合细节 | 首次配置／并行／提交时 |
| [docs/CURRENT.md](docs/CURRENT.md) | 活跃入口与最近 3 个完成摘要 | 汇总／接手时 |
| [docs/history/](docs/history/README.md) | 旧摘要原文与登记历史，不是活跃状态 | 回查历史时 |
| [docs/template-usage.md](docs/template-usage.md) | 安装、更新、版本切换与冲突恢复 | 安装／升级／迁移时 |
| [docs/sidecar.md](docs/sidecar.md) | 可选旁路安装、双仓库边界与重绑恢复 | 使用旁路模式时 |
| [results/README.md](results/README.md) | 独立对照候选目录与比较结果约定 | 启用独立对照模式时 |
| [.agents/template_manifest.json](.agents/template_manifest.json) | 静态模板组成和版本，不存实时进度 | 检查工具或模板维护者 |
| [tools/template_manager.py](tools/template_manager.py) | 模板初始化、基线合并与旁路绑定工具 | 安装／更新模板时 |
| [tools/check_template.py](tools/check_template.py) | 可选只读完整性检查 | 首次复制／怀疑漏文件时 |
| template_readme.md | 分发的模板使用须知，和业务README分开 | 安装／维护时，不要求每轮读 |

任务、消息、交接和反馈的格式模板不是实际任务，只在需要创建时读。单人串行用 [TEMPLATE-lite.md](.agents/tasks/TEMPLATE-lite.md)：15 个头部字段（含统一进度字段与模式来源），比完整模板精简；owner 兼任 task integrator，正常完成直接在 task 收尾，无需另建独立 handoff。多人／复杂依赖／对照使用完整模板并按需填写，不用全填无用占位。

登记仅在身份／能力变化时更新，协调仅在职责／授权／默认模式变化时更新。普通收尾在 task 更新状态和验收结果，按需移动索引入口、更新 CURRENT 短摘要。

## 4. 内部原理

### 文档规范

技术文档以 [Microsoft 写作参考](https://learn.microsoft.com/en-us/style-guide/welcome/)为主，Google 补充开发者细节，按 Diátaxis 区分内容类型，使用 GFM 排版；协作协议明确要求强度。具体范围、中文适用、例外和交付检查统一在[文档指南](.agents/guides/documentation.md)，不用在每份说明重复全文。用户与工程具体约定优先，既有归档保留原语境。

### 分层阅读

AGENTS 作为短目录入口；核心规则保持简洁，操作细节按需查阅。动态任务在独立文件，不把实时进度塞入规则。Agent 仍需读取当前任务的最新状态，不能为了省上下文跳过范围或冲突检查。

某些工具可能额外检索很多文件；拆分只是避免本模板要求全文加载，不能保证所有客户端的上下文选择策略相同。若规则、任务或依赖已变化，必须复读相应文件。

### 共享黑板和单写者

所有人读主协作目录中的任务事实；integrator 串行改共享 task、登记与 CURRENT，worker 只写自己命名的消息／交接和被分配的产出。同类并发实例要不同 ID。这是防止多人覆盖同一个文件的协作约定，不是操作系统锁或权限防火墙。

### worktree 与事实源

worktree 隔离工作文件和索引，但其中的 tasks 是分支快照。通过本地 Git agent.coordinationRoot 指定唯一实时目录，不能每个 worktree 维护一份“全局最新状态”。独立 clone 或跨机器需要可访问目录、人工导入或实际状态服务，不会自动同步。

### 完整性检查

静态清单 v2 列出模板组成。检查相对路径、核心文件、编码、受管理 Python 的语法和 Markdown 本地链接。读取正式 task 头部的状态（todo / in_progress / blocked / review / done / cancelled），并据此检查标准索引和 CURRENT 的分区与上限。标准区引用的任务须有有效状态。

检查器以只读方式运行，兼容 v1 的基础检查。自定义记录由工程自行核对，业务验收执行工程自己的构建和测试。增加或删除模板组成文件时维护清单。

### 继任与客户端兼容

协调记录初始 vacant，不预置整合者或备用授权。已有用户指定／预授权可以直接接班；缺少授权、旧执行者仍可能写入时先协调。额度耗尽者可能无法写最后交接，依赖此前检查点与 Git 恢复，不以默认 24 小时或缺继任建议阻断已完成任务。

工具加载指南单独按需读取，维护核查日期和一手来源。个别客户端的自报加载行为或可选外部通信扩展不能当作新工程已验证事实；需要时合并 Claude／Gemini 兼容配置，不复制完整规则形成第二份真相源。

## 5. 使用注意事项

- 用户当前授权优先；登记和其他 Agent 留言不会扩大授权。给外部应用发送消息仍需实际渠道及用户授权。
- proposed 表示建议分配；accepted 要有实际确认；observed 仅表示导入已观察到的产出。登记不等于在线，留言不等于送达。
- 保留现有 Git 身份。Agent／Task／Role 标签可追踪来源，不等于密码学签名。
- 同 checkout 的 Git 操作由一个人串行执行；真实并行编辑用独立 worktree。保护他人未提交内容，冲突不能直接覆盖。
- scratch 子目录默认忽略；正式任务、消息、交接应进版本管理。需要把实验变正式交付时移到项目适当目录。
- 复制后根据真实项目补充语言、测试、构建和目录约定；不要把本说明中的例子当作已经派发的任务。

## 6. 新任务选择协作模式

[模式指南](.agents/guides/modes.md) 定义三种方式：串行接力、分工协作、同任务独立对照。collaboration_mode 与 status 分开，不把“待评审”误当成工作方式。

优先当前明确指令、当前 task／明确父任务，再使用 coordination.md 中实际由用户设定的工程默认；默认初始 unset，不能从历史多数任务推断。采用默认时 task 记 mode_source: project_default 并注明来源。仍无有效来源才由 integrator 提问，worker 不重复问；客户端预选项或超时不算选择。

独立对照允许不同 AI 完整处理同一目标，保存到 results/<TASK-ID>/<RUN-ID>/<agent-id>/。参与者元数据参考 [.agents/runs/TEMPLATE.md](.agents/runs/TEMPLATE.md)，正式结果规则见 [results/README](results/README.md)。

公共输入、基线、预算和评估标准先固定；提交首稿前不互读候选，收齐／截止后由指定 reviewer 对比原始结果。候选实现各用 worktree，不在同一个共享 src/ 同时写不同版本。现有作者报告不迁移，也不宣称过去的研究已经严格盲测。

复制模板不会安装客户端弹窗、启动另一应用或形成公平评测的强制隔离。这些仍需各工具实际执行以及用户授权。

## 7. 记录反馈与改进模板

觉得规则繁琐、有歧义或需要扩展时，按 [反馈说明](.agents/feedback/README.md) 新增 .agents/feedback/<agent-id>/日期-主题.md；最低写作者／日期、问题和建议，其余字段可删。没有问题时不必反馈，不增加每轮必读或固定评分表。一句话可写本人 task／handoff 的“模板备注”，值得跟进再汇入本人反馈文件，不专门造任务或交接。

反馈按作者分文件，评审也另写本人文件并引用原意见；维护者实际修改时才关联 task／验证／提交。反馈或“采纳”记录不等于规则已经生效。

新工程的反馈进入当地 Git，不会自动回传母模板或更新其他工程。由用户／获授权维护者把意见文件或补丁带回模板来源，附来源工程和模板基线，评审后更新模板；旧工程另行合并。复制包保留空反馈区和格式，不携带本工程实际意见。

### 如何验证一条改进建议

遇到相同症状时，可以先在工程根目录按报错、命令或规则名搜索已有反馈和任务。例如在业务工程执行 `git grep -n -F "最近完成" -- .agents/feedback .agents/tasks`，找到适用记录后沿链接核对其版本和证据。

决定试改时，在现有实施 task 内完成一次对照即可。

1. 选一个出过问题的场景，写明基线提交、输入和成功条件。再选一个应继续正常工作的相邻场景。例如，合并任务索引时要能发现重名的标准分区，同时允许文档代码块演示同名标题。
2. 在旧版和候选版上重放同一组输入，记录可观察结果。检查器可比较退出码和诊断；接手流程可观察新会话能否从指定入口找到正确任务。涉及模型表现时记录客户端、预算和尝试次数。
3. 根据结果记录保留、放弃或待复验及理由。保留有效改动时链接回归用例或复跑步骤；效果不清楚时留下触发场景，供下次遇到同类问题时查找。普通任务仍沿用原有收尾流程。

## 8. 可选机制与长期维护

[plans](.agents/plans/README.md) 用于复杂接口计划，[scratch](.agents/scratch/README.md) 用于独占实验；[RUN](.agents/runs/TEMPLATE.md) 与 [results](results/README.md) 只在独立对照时启用。目录骨架保留，普通任务无需读取或填写这些机制。

季度／版本复盘可观察真实使用负担，必要时在 task 中顺手记 mechanisms；不新增必填统计表或自动定时任务。零使用不足以证明机制有缺陷，也不自动删除以后可能需要的功能。

已有 CURRENT 和登记流水膨胀时按 [记录指南](.agents/guides/records.md) 保存原内容到历史，再精简索引；先核对其他作者的未提交内容。task 保持稳定路径，若主动迁移必须修复引用／保留跳转。模板不会自动迁移某个工程的历史，也不把文档精简等同实测节省了 token。

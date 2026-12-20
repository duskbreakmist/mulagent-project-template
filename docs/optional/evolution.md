# 四层经验分离与轻量自进化指南

本组件依托现有的便携命令 [mulagent_template](../../components/dashboard/README.md) 与登记配置 `config/projects.json`，在**不扩大 35 项业务分发清单、不增加日常任务填表负担、不搭建后台常驻服务**的前提下，实现系统环境、领域技术规律、单工程经验与母模板协作协议的分层沉淀和持续改进。

## 1. 为什么要做四层分离

将机器环境、技术领域踩坑、单工程约定和通用协作规则混在同一处，会导致本机路径泄漏、领域细节污染其他技术栈工程，以及 `AGENTS.md` 无休止膨胀。按生命周期和可移植边界划分为四层：

| 层级 | 存放位置 | 记录内容 | Git 与共享边界 |
| --- | --- | --- | --- |
| **系统与环境档案** | 工具目录 `config/environments/<env>.md`（示例：[environment.example.md](../../config/environment.example.md)） | 本机 OS／终端编码、软件安装路径、WSL／虚拟机／SSH 服务器／开发板连接方式与环境确认命令 | **本机私有**（`config/.gitignore` 自动忽略），换电脑重配；严禁写入密码、私钥或 Token |
| **跨工程领域手册** | 工具目录 `config/playbooks/<domain>.md`（示例：[playbook.example.md](../../config/playbook.example.md)） | Blender、Python、Rust、嵌入式等技术栈中可跨项目复用的「症状 → 根因 → 已验证解法」 | **本机跨项目复用**（默认忽略，不干扰 `self-update`；不含本机私有路径，可跨机备份或转为通用 Skill） |
| **单工程业务经验** | 各业务工程 `docs/lessons.md`（按需建立，在业务 `README.md` 工程约定区挂链接） | 当前仓库特有的模块边界、角色骨骼／资产命名、第三方接口兼容细节与历史踩坑 | **随业务工程自己的 Git 保存**，不回传母模板 |
| **通用协作协议** | 母模板 35 项分发清单与 [check_template.py](../../tools/check_template.py) | 与具体机器、业务和技术栈无关的任务所有权、交接、Git 与自动校验规则 | **随母模板开发仓库版本化**，通过 `update` 分发至各业务工程 |

## 2. 两条轻量闭环架构

```mermaid
flowchart TD
  P["已登记业务工程 (Blender / Rust / Python / 嵌入式)"] -->|"踩坑反转: 本项目特有事实"| L["单工程经验 (业务仓 docs/lessons.md)"]
  P -->|"只读扫描 .agents/feedback 与任务 Problems/模板备注"| D["mulagent_template digest -> config/feedback-digest.md"]
  E["本机/SSH/WSL 机器拓扑"] -->|"mulagent_template memory init env"| ENV["系统与环境档案 (config/environments/*.md)"]
  D -->|"AI 按四层边界归纳分流"| PB["跨工程领域活手册 (config/playbooks/*.md)"]
  D -->|"跨项目重复协作摩擦"| T["母模板候选任务 (docs/maintenance/tasks/*.md)"]
  T -->|"独立分支 + 最小复现回归 + 规则预算守恒"| M["人工审核提交母模板"]
  M -->|"mulagent_template update"| P
```

### 高信噪比沉淀的两个硬约束

1. **踩坑反转阈值（拒绝废话流水账）**：顺畅完成的常规任务**不写经验**。仅当经历「失败尝试 → 排查定位 → 验证跑通」反转时，才浓缩 3～5 行症状、根因、已验证解法与验证证据。
2. **活手册原地修订（拒绝碎片卡片堆积）**：领域经验按技术主题维护在少量 `config/playbooks/<domain>.md` 中；旧方案过时或被更优方案替代时直接原地更新，不堆积数百条相互冲突的编号卡片。

## 3. 日常命令与看板视图

### 管理本机系统环境与跨工程领域手册

```powershell
# 创建本机或远端环境档案（保存在 config/environments/，Git 自动忽略）
mulagent_template memory init env local-win11 --title "本机 Windows 11 与开发工具链"
mulagent_template memory init env ssh-targets --title "虚拟机与嵌入式板卡 SSH 连接约定"

# 创建技术领域活手册（保存在 config/playbooks/）
mulagent_template memory init playbook blender-mmd --title "Blender MMD 导入与动作常见踩坑"

# 列出已沉淀的环境档案与领域手册
mulagent_template memory list
mulagent_template memory list --kind env
mulagent_template memory list --kind playbook

# 跨环境档案、领域手册、各工程 docs/lessons.md 与反馈全文检索（空格分隔多关键词同时匹配）
mulagent_template memory search "Blender 骨骼"
mulagent_template memory search "utf8" --kind playbook
```

新开同类业务工程时，可在业务 `README.md` 的“工程约定”中直接引用或按需复制对应领域的薄手册，无需每次调用搜索命令；涉及特定远端／虚拟环境操作时，先查阅对应的 `config/environments/<env>.md` 执行环境确认命令。

### 按需回忆与跨工程复验

Agent 在陌生技术栈、重复失败或切换环境时按[业务侧规则](../../.agents/guides/records.md#按需检索与复验)主动查询。无需后台进程、数据库或各工程安装副本。普通查询最多返回三条，只查当前协作目录的 `docs/lessons.md` 和安装目录中的领域手册。`--env` 只查环境档案。全局 `memory search` 仍按显式登记范围搜索。

```powershell
mulagent_template memory recall "JSON BOM"
mulagent_template memory recall "ubuntu" --env
```

例如 A 工程定位带 BOM 的 JSON 解析错误并验证解法。将可复用做法写入领域手册，运行 recall 获取手册名与内容指纹，在 A 的任务写沉淀证据。B 工程取得同一版本，独立验证后在 B 的任务写复用证据。以下为格式示例，将示例键替换为实际输出。

```text
- 经验沉淀: python-json@0123456789ab | pass | python -m unittest tests.test_import 通过
- 经验复用: python-json@0123456789ab | pass | python -m unittest tests.test_reader 通过
```

在 B 的协作根执行 `mulagent_template memory verify python-json@0123456789ab --source ../A --origin T1 --task T2`。只读取指定手册和两份任务的 Verification 段。相同工程、缺证据、失败或版本变化都会拒绝确认。指纹覆盖整份手册，修订其他章节也会要求重新核验。工具不执行记录中的命令，证据真实性由实际运行者负责。

### 导出跨工程反馈摘要与查看看板

摘要分别计数完整、部分与失败的工程，并列出读取警告。缺少协作目录时计入失败。损坏、不可读或越界的文件不作为经验使用。

```powershell
# 只读扫描 config/projects.json 中已登记的业务工程，生成 config/feedback-digest.md
mulagent_template digest

# 仅在终端预览（不写文件），或连同母模板自身维护任务一并扫描
mulagent_template digest --no-write
mulagent_template digest --include-maintenance

# 打开项目看板，切换到「经验与反馈」标签页按项目或关键词浏览四层档案与反馈线索
mulagent_template dashboard
```

## 4. 母模板半自动自进化流程

每完成若干业务项目或积累一批反馈后，按以下三步完成母模板改进闭环：

1. **生成只读聚合报告**：运行 `mulagent_template digest`，工具只读收集各登记工程的 `.agents/feedback/` 正式反馈、任务中的非空 `Problems`／`模板备注`、当前 `blocked` 阻塞项以及现有分层档案索引，写入 `config/feedback-digest.md`（不修改任何业务仓库）。
2. **单轮 AI 归纳分流**：在母模板仓库打开 AI 会话，直接使用 `config/feedback-digest.md` 末尾附带的分流提示词审阅报告：
   - 机器环境变化归入 `config/environments/`；
   - 特定技术栈踩坑归入 `config/playbooks/`；
   - 单项目事实留在原业务仓 `docs/lessons.md`；
   - 跨多个工程重复出现的通用协议摩擦，提炼为 1～2 个 `docs/maintenance/tasks/<ID>.md` 下的 `todo` 候选任务供人工拍板。
3. **确定性复现验证与「规则预算守恒」**：
   - **最小复现回归**：候选改动在独立分支或 worktree 实施，按[如何验证一条改进建议](../../template_readme.md#如何验证一条改进建议)把真实出错场景写成 `unittest`／`check_template.py` 断言（确认旧版失败、新版通过，且相邻正常场景不受影响），不依赖易受任务难度干扰的软指标打分。
   - **规则预算守恒（防协议膨胀）**：优先将高频人工易忘约束下沉为 `check_template.py` 或 `mulagent_template` 的自动检查；若确需修改核心入口 `AGENTS.md`，仍须守住 **15 行上限**（新增一条规则时，应合并精简或工具化替代旧条文），经人工审核提交后，各业务工程按需运行 `mulagent_template update` 获取改进。

## 5. 安全与治理边界

- **严格只读采集**：`digest`、`memory search` 与看板仅读取 `config/projects.json` 中由用户显式登记的本地目录，绝不自动扫盘、不改写业务工程、不联网上传。
- **凭据零落盘**：`config/environments/` 仅记录主机别名、系统架构、工具路径与核验命令，严禁写入密码、SSH 私钥、API Key 或会话令牌。
- **参考数据非执行授权**：环境档案、领域手册、单工程 `lessons.md` 和跨工程反馈均只是辅助参考数据，不自动变更任务 owner、不扩大用户当前授权，也不自动改写母模板规则。

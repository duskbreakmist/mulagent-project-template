# SIDECAR002-WB SIDECAR001 设计评审与改进候选

- status: done
- assignment: accepted
- collaboration_mode: serial
- mode_source: 用户 2026-10-21 提问“sidecar 这种方式合理吗？有改进吗？有其他更好方式吗？”，随后指令“你把你的评估记录一下”；单会话单人执行
- owner: wb-hy4-20261011
- created: 2026-10-21
- updated: 2026-10-21
- base_commit: 6ab4e9f（SIDECAR001 发布后）
- version_tag: 无

## Objective

只读评审 [SIDECAR001](SIDECAR001-CODEX.md) 可选旁路安装的设计合理性，提出改进候选与替代方案供用户裁决；本任务不实施任何修改。

## 评审结论

**方向合理**：旁路把“协作记录外置于代码仓库”这一人类工程惯例（PM 系统不进代码库）搬进 Git 语义，把“文件即总线”哲学贯彻到“记录自身也是仓库”。做对的三件事：业务仓库零侵入（不动暂存区/HEAD/远程、不设 origin）；边界诚实（文档明写不提供调度、跨机同步、权限沙箱、双仓原子提交）；防护完整（bind 拒绝误绑、锁、配置回滚、基线对象校验，128 项测试）。

**三个设计代价**：

1. 绑定仪式重：机器本地配置 + 随机 sidecarId + 锁 + bind 恢复流程，是 BOOT005 审计中“coordinationRoot 移动后失效”问题的加强版；当时失效的是一行配置，现在是一整套双仓关系。
2. 双仓无原子性是日常税：每个任务需“协作仓记 base_commit → 业务仓提交 → 回协作仓记 SHA → 再提交协作仓”四次跳转，错仓风险靠人肉 `git -C` 防守。
3. 可发现性靠自觉：entry 提示 + AGENTS 铁律，客户端不自动加载协作目录 AGENTS 即静默失效（文档自认）；静默失效是协作协议最坏的失效模式。

## 改进候选（范围内，按性价比排序）

| 优先级 | 候选 | 要点 |
| --- | --- | --- |
| P1 | 业务仓库单行指针文件（可选项，如 `.agent-collab` 一行） | 用一行可声明文件换掉整个发现仪式：Agent 打开业务仓库即知协作目录所在，静默失效变显式。与“不增加入口文件”的零侵入哲学是交易关系，应作为显式可选项评估 |
| P2 | `finish` 助手命令 | 校验业务提交存在 → 协作记录自动带业务 SHA 提交，四次跳转压成一步，直接消灭错仓提交风险 |
| P3 | 协作仓库远程备份指南 | sidecar 不设 origin，记录仓库易成“没有备份的仓库”，且存的是最不可再生的任务史/交接；应明确指导为协作仓库配置独立远程（私库即可） |
| P4 | `doctor` 一键自检 | 合并 entry/check/基线可达性/双向绑定为单命令，降低跨机排障成本 |

## 替代方案

**orphan collab 分支 + 独立 worktree（值得立对比评估任务）**：业务仓库内 `git switch --orphan collab` 建无共同祖先的记录分支，`git worktree add ../my-app-collab collab` 挂独立目录。目录体验与 sidecar 一致（Agent 仍打开协作文件夹写记录），但两条历史同住一个对象库：bind/sidecarId/锁全部消失（worktree 归属由 Git 原生管理）、克隆业务仓库即拿全部记录、一次 push 同步双份；与现有“并行代码开发使用独立 worktree”和 coordinationRoot 的 worktree 机制天然对齐。代价：orphan 分支认知门槛、CI 需忽略 collab 分支、部分 GUI 客户端 worktree 支持参差、**记录随业务仓库远端公开**（sidecar 的真实优势：隐私边界更干净，协作仓库可留本地/私库）。结论：两者是“隐私边界 vs 仪式成本”的权衡，非简单替代；频繁跨机且记录可公开的工程 orphan collab 更划算，记录敏感或业务仓库无分支写权限时 sidecar 仍是正解。

**不推荐**：submodule（UX 差且把污染请回来）；托管平台（Jira/TAPD/GitHub Projects 适合多人正式团队，但违背文件即总线哲学，对 solo + AI harness 场景接入更重）。

## 选型建议

按项目选模式，不把 sidecar 当默认推荐：小项目/专为 AI 协作而建 → in-tree；已有历史与规范的真实业务库 → sidecar；频繁跨机且记录可公开 → 若 orphan collab 评估通过则优先。

## Verification

- 本评审基于 [旁路指南](../../sidecar.md)、SIDECAR001 任务记录、template_manager.py 旁路实现（descriptor/bind/check_sidecar/entry）与维护 CURRENT 的只读阅读；未修改工程文件（本文件除外）。
- 未验证：未实测 sidecar 安装流程（以 SIDECAR001 的 15 项旁路测试与隔离 Git 验证为准）；orphan collab 未做原型验证，收益与代价判断属设计推演。

## Remaining

四条改进候选与 orphan collab 对比评估均未实施，属后续任务候选；是否立项及优先级由用户裁决。记录性质：本评审为个人意见落盘，不构成对 SIDECAR001 验收结论的修改。

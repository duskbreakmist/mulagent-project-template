# 母模板维护记录

写入前先 git status 确认 HEAD 与共享文件未变；提交只 add 自己改动的文件，不用 git add .。职责见 [COORDINATION](COORDINATION.md)，旧摘要保留在 [维护历史](history/CURRENT-2026-10.md)。

## SIDECAR001 设计评审（已完成）

2026-10-21 [SIDECAR002-WB](tasks/SIDECAR002-WB.md) / wb-hy4-20261011：只读评审旁路安装设计。方向合理（零侵入、边界诚实、防护完整），三个代价：绑定仪式重（BOOT005“移动后失效”的加强版）、双仓四次跳转日常税、可发现性靠 entry+AGENTS 自觉存在静默失效面。
四条改进候选（单行指针文件、finish 助手、协作仓远程备份指南、doctor 自检）与替代方案 orphan collab 分支+worktree（消灭 bind 但记录随业务远端公开）均未实施，立任务与否由用户裁决。UPDATE001 旧摘要归入维护历史。

## 可选旁路安装（已完成）

2026-10-21 [SIDECAR001-CODEX](tasks/SIDECAR001-CODEX.md) / codex-sidecar-20261021：新增显式sidecar安装、entry首次提示与bind恢复；新Agent打开协作目录，显示指向的业务路径。双仓库边界、配置回滚与检查接入，默认安装不变；清单35项，根种子不变。
Windows／Python 3.13.8完整128项通过（506.774秒，含旁路15项），维护与diff检查通过。用户追加授权后d364245已推main，GitHub API核对分支SHA一致；[对应CI](https://github.com/duskbreakmist/mulagent-project-template/actions/runs/39617107436)已触发，核验时queued，未记为通过。Linux／3.9、跨机跨盘和真实客户端首次加载仍未完成本轮验收；原生弹窗未接入；AUDIT001摘要移入维护历史。

## README非固定版本说明与精简（已完成）

2026-10-18 [DOC006-CODEX](tasks/DOC006-CODEX.md) / codex-audit-20261013：README从203行精简至93行，推荐命令显式跟随main，区分日常更新、固定标签与切回main；提供旧工具升级和可选工作台入口，用导航表代替完整文件树。默认34项与状态种子不变。
维护检查、变更文档链接、CLI参数核对与diff检查通过；纯文档未重复运行功能套件，未执行真实业务安装／更新示例。DOC005旧摘要保留到维护历史。

## 后续验收

真实客户端额度与停写契约、worktree 并行整合、跨机器恢复及权限隔离的验收标准见 [评估报告](reviews/AUDIT001-CODEX.md#后续验收边界)。发布时按维护 README 核对目标提交的实际 CI，不沿用历史结果。

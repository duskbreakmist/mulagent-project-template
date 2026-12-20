# Agent 工作入口

- 默认使用中文。修改业务代码前先读业务 README.md 的工程约定或所引规范（模板须知不代替业务规范），缺项先调查补齐，并按[README约定](template_readme.md#工程约定)维护项目概述。文档遵循[写作规范](.agents/guides/documentation.md)；改动前先读实现，在关键设计与边界写简洁中文注释，完成后运行检查并如实记录未验证项。
- 用户当前授权优先；保留已有产出，不记录内部思考链。
- 新会话先读 [.agents/PROTOCOL.md](.agents/PROTOCOL.md)；若有 `.agents/sidecar.json`，先在协作目录运行 `python tools/template_manager.py entry --root .`，首次回复必须提示“当前是协作文件夹”及协作／业务实际路径；失败时显示原因并停止业务写入，恢复见 [旁路说明](docs/sidecar.md)。同一会话规则未变时不必反复全文读取。
- 确认主协作目录。明确维护母模板，或 origin 指向 duskbreakmist/mulagent-project-template 时，先读 docs/maintenance/README.md 与 docs/maintenance/CURRENT.md，实际维护任务写 docs/maintenance/tasks/；其他工程读取主目录的 [登记表](agents_list.md) 与 [.agents/tasks](.agents/tasks/README.md)。
- 模式按当前指令、明确父任务或已授权工程默认确定；仍未定才由 integrator 询问，已有来源不重复问，细节见 [模式指南](.agents/guides/modes.md)。
- 独立对照时各写 results/<TASK-ID>/<RUN-ID>/<agent-id>/，首稿提交前不读其他候选；任务状态与协作模式分开。
- 实现前在 task 记录适用约束和验收办法，接手从该 task 恢复；跨仓库或跨环境首次写入前核对目标，见[记录指南](.agents/guides/records.md#任务约束与交付对象)。只修改已确认 scope；[共享整合者](.agents/coordination.md) 串行汇总，worker 写自己的消息／交接。
- 涉及文件输入或交付时，使用业务 README 的入口，缺项按[目录与路径规则](template_readme.md#需求文件与交付物)补齐。task 记录输入和预期交付位置。收尾在 task 和回复中链接实际交付文件；仅在其他环境可用时写明位置与获取方式。
- 默认纳入 Git 管理：核对已有仓库与忽略项，无仓库由 integrator 初始化。并行开发用独立 worktree，共享 checkout 的 Git 操作串行。交付前验证、显式暂存、审查并提交，见 [Git 指南](.agents/guides/git.md)。
- owner 按[进度字段](.agents/guides/records.md#任务进度)建任务，在开工、里程碑、阻塞／解除、送审与验收时立即更新任务头。单人串行正常完成时直接在精简 task 收尾（免建独立交接），同步任务索引与 [CURRENT](docs/CURRENT.md) 短摘要；中断有剩余或跨实例移交时才写交接。登记表不记任务流水，归档细则见[记录指南](.agents/guides/records.md)。
- 初遇技术栈、切换环境或同类失败重现时，主动[检索经验](.agents/guides/records.md#按需检索与复验)，在目标工程复验。模板改进建议可写 [本人反馈](.agents/feedback/README.md)；无问题不必写，反馈不自动改规则。
- 首次配置／维护看 [模板使用须知](template_readme.md)；业务工程用户输入 `update` 或要求更新模板时按[更新说明](docs/template-usage.md#2-日常更新业务工程)运行 `python tools/template_manager.py update` 并自动提交，报告结果并重读已变化的规则；普通任务不要求读全部模板。
- 母模板维护时，根协调／登记／任务索引／CURRENT 保持空白；实际协调读 docs/maintenance/COORDINATION.md，身份、scope、进度记 docs/maintenance/tasks/ 与 CURRENT.md，按 docs/maintenance/README.md 验证。业务工程按正常协议管理自身状态。

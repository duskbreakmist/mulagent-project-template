# <TASK-ID> <标题>

- status: todo
- progress_schema: 1
- module: <模块名>
- priority: P2
- summary: <当前进展或下一步>
- blocker: 无
- assignment: proposed
- collaboration_mode: unset
- mode_source: unset
- mode_question_status: not_asked
- participants: 待实际确认
- run_id: 无
- output_root: 按模式与任务确定
- owner: <agent-id>
- integrator: <agent-id>
- integrator_source: 本次用户任务授权／明确指定／既有预授权（填写实际来源）
- integrator_state: active / handoff_pending / vacant
- integrator_handoff: 无
- reviewers: 待确定
- parent: 无
- dependencies: 无
- created: YYYY-MM-DD
- updated: YYYY-MM-DD
- base_commit: 待记录
- version_tag: 无
- alias: 无（有临时提议编号时填写）

## Objective

目标与完成判据。
实现前引用本任务适用的工程条款，补充任务特有要求、检查方法和预期证据位置。用户修改约束时先更新此处，再继续受影响的工作。接手时从本 task 恢复。

## Mode Decision

记录用户模式选择或继承依据；尚未选择则先询问。独立对照写固定输入、基线、比较标准、参与者及各自可写范围，首稿提交前不披露其他候选内容。

## Scope

可写文件／目录、共享文件责任与工作树。
跨仓库、跨环境或有相近候选时，记录目标环境、业务工作树根、基线与辨识入口，首次写入前核对。旁路模式同时注明协作根，base_commit 记录业务基线，Completed 记录业务交付 SHA，两个仓库分别审查提交。

## Deliverables

有文件输入或交付时，按[需求文件与交付物](../../template_readme.md#需求文件与交付物)填写适用项。

- 输入文件用链接指向需求说明或原始附件。
- 预期交付位置填写文件路径或交付目录。

## Completed

实际完成内容与证据。列出实际交付文件的链接。文件仅在其他环境可用时，写明环境、路径和获取方式。纯代码任务记录源码位置和提交。

## Remaining

下一步及未验证项。已停止或被替代时设为 cancelled，记录原因并链接已有后继。

## Problems

依赖、冲突、失败尝试；无则写无。

## Verification

按验收条件逐项记录实际命令、输入、版本、结果、证据链接与未验证项。影响结论的报告保存在接手者可访问的位置。

## Handoff

消息／交接路径或尚未创建。

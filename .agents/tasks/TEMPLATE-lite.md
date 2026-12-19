# <TASK-ID> <标题>

- status: todo
- progress_schema: 1
- module: <模块名>
- priority: P2
- summary: <当前进展或下一步>
- blocker: 无
- parent: 无
- assignment: proposed
- collaboration_mode: serial
- mode_source: 填写真实的用户指令／父任务／已授权工程默认来源
- owner: <agent-id>
- created: YYYY-MM-DD
- updated: YYYY-MM-DD
- base_commit: 待记录
- version_tag: 无

## Objective

具体目标与验收。单人串行时 owner 兼任任务 integrator。
实现前引用本任务适用的工程条款，补充任务特有要求、检查方法和预期证据位置。用户修改约束时先更新此处，再继续受影响的工作。接手时从本 task 恢复。

有文件输入或交付时，按[需求文件与交付物](../../template_readme.md#需求文件与交付物)填写适用项。

- 输入文件用链接指向需求说明或原始附件。
- 预期交付位置填写文件路径或交付目录。

## Scope

明确可写文件／目录。跨仓库、跨环境或有相近候选时，记录目标环境、业务工作树根、基线与辨识入口，首次写入前核对。
旁路模式同时注明协作根。base_commit 记录业务基线，Completed 记录业务交付 SHA，两个仓库分别审查提交。

## Completed

列出实际交付文件的链接。文件仅在其他环境可用时，写明环境、路径和获取方式。纯代码任务记录源码位置和提交。

## Verification

按验收条件逐项记录实际命令、输入、版本、结果、证据链接与未验证项。影响结论的报告保存在接手者可访问的位置。

## Remaining

剩余工作／阻塞，无则写无。已停止或被替代时设为 cancelled，记录原因并链接已有后继。有中断或移交时链接实际交接；模板备注／mechanisms 按需写。

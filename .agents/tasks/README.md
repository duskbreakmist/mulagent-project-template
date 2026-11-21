# 共享任务板

一个正式任务一个 <TASK-ID>.md。单人串行用 [TEMPLATE-lite.md](TEMPLATE-lite.md)，多人／依赖较复杂／独立对照用 [TEMPLATE.md](TEMPLATE.md)，字段只在需要时补充。task 是状态事实源，索引不复述正文。

## 活跃任务

| ID／文件 | 标题 |
| --- | --- |

初始无任务。integrator 将 todo / in_progress / blocked / review 的任务链接放入表格第一列。新会话只读索引和相关 task，不遍历全目录。

## 最近完成

| ID／文件 | 标题 |
| --- | --- |

只留最近 10 项 done。任务正文保留原路径，历史通过任务文件与 Git 查询。cancelled 任务在正文记原因并链接已有后继，从索引和 CURRENT 的活跃入口移除。

## 创建与收尾

未实际接受的分配保持 assignment: proposed。正常单人在 task 更新状态，按需移动索引入口并更新 CURRENT 短摘要。中断有剩余／移交时才写交接。

version_tag 仅记录实际标签，无标签填“无”；本字段不要求每任务打标签。模式读取明确用户／父任务／已授权工程默认，仍 unset 才提问，见 [模式指南](../guides/modes.md)。

临时提议编号、生命周期和特殊归档见 [记录指南](../guides/records.md)。README、TEMPLATE 与 TEMPLATE-lite 不是实际任务。

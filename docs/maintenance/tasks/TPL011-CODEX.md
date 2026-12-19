# TPL011-CODEX 便携命令与看板组件

- progress_schema: 1
- status: done
- assignment: accepted
- module: 便携工具
- priority: P1
- summary: 已验证公开安装和 CP1252 兼容性，补充新电脑命令指南
- blocker: 无
- owner: codex-portable
- parent: 无
- collaboration_mode: serial
- mode_source: 用户委托本实例实现
- created: 2026-12-19
- updated: 2026-12-19
- base_commit: 7660147c849cbc5239ba166d3e5a15660bc5798a
- version_tag: 无

## Objective

按[维护约定](../README.md)实现 mulagent_template 命令、用户自选目录、手动 PATH、业务初始化和登记、母模板自维护与看板。检查 35 项分发边界、空种子、临时工程、旧配置兼容、单元测试及 Git 差异。

## Scope

Windows H:/Project/agent-project-template，以 .agents/template_manifest.json 确认。只读引入 H:/Project/project-dashboard 的 server.py、web 与测试（2ba7aac），个人配置仅用于本机迁移。原仓和业务数据保留。交付入口 bin/、cli/、components/dashboard/、README.md。

## Completed

[命令实现](../../../cli/mulagent_template.py)、[Windows 入口](../../../bin/mulagent_template.cmd)、[Unix 入口](../../../bin/mulagent_template)、[看板](../../../components/dashboard/README.md)、[安装说明](../../../README.md)。保留根分发种子及 35 项清单。个人登记从旧版复制至本地忽略配置，原始配置未写入仓库。

## Verification

- Windows、Python 3.13.8、Git 2.47.1。在 7660147 上的本次改动执行 python -m unittest discover -s tests -v，141 项通过。最终追加便携与端口复用测试后，使用 -k test_portable -k test_dashboard -k test_distribution_paths 定向复跑 12 项通过，未重新跑全部 144 项。见[便携测试](../../../tests/test_portable.py)和[看板测试](../../../tests/test_dashboard.py)。
- 在 H 盘隔离 Git 源和中文空格目录测试安装与登记。首次受父仓库嵌套保护拦截，使用仅在测试子进程生效的 Git 发现边界隔离后通过。新工程没有 bin、cli、components、config 和维护目录。临时 Git 克隆运行 self-update 能快进、保留登记、拒绝未提交工作区。
- bin/mulagent_template.cmd doctor 与 check 通过。用本机 Chrome 检查 30 份维护任务、11 个旧估算与新增业务任务。Windows 端口重复绑定经独占监听修正，重复启动返回现有 URL。Unix 脚本已用 sh -n 检查语法。
- 未实测 Linux、macOS、Python 3.9 和远端 CI。本轮仅本地提交。未修改永久 PATH，旧版服务已由母仓库组件接替。

## 发布复核

按用户指令发布 7b30522，核对 push 工作流。范围为看板端口复用测试和首次使用说明。用 PYTHONIOENCODING=cp1252 复现并验证，保留对复用地址的断言，按最终提交核对四项 CI。

[首次使用说明](../../optional/quickstart.md)已加入 README。Windows 从 GitHub 重新克隆 7b30522，验证 version、doctor、init、check、status、list、register、update --check、update、self-update，业务目录与安装目录均保持干净。首轮[远端检查](https://github.com/duskbreakmist/mulagent-project-template/actions/runs/50501383054)暴露 CP1252 无法输出中文。复现后改为在内存中断言复用地址，PYTHONIOENCODING=cp1252 下运行 python -m unittest discover -s tests -p test_dashboard.py，7 项通过。最终远端结果以本修复提交对应的 push 工作流为准。

## Remaining

无。

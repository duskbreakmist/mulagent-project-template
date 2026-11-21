# TPL008-CODEX 用真实回归验证模板改进

- status: done
- assignment: accepted
- collaboration_mode: serial
- mode_source: 用户要求当前实例独立评价并改进母模板
- owner: codex-eval-20261121
- base_commit: 77fb11f54d5947b7df2d55343f0a49d93f8b351f

## 范围与验收

按[维护约定](../README.md)和[文档规范](../../../.agents/guides/documentation.md)，在现有模板使用说明中补充可选的反馈复验步骤。以标准任务索引与 CURRENT 出现重名分区为例，固定输入检验基线，再验证修改后的检查器能诊断歧义。自定义标题和代码块中的示例继续可用。验收含分发副本测试、维护检查与完整 unittest。

## 对照依据

我的判断是，长任务接力是这套模板最合适的场景。接手者可以从 CURRENT 找到正式任务，再查对应提交与验收证据。对于一次性小改动，同一人仍要协调 task、索引与 CURRENT 三处记录；是否值得这项开销，取决于后来是否真的有人需要恢复现场。

Reflexion 将一次尝试的反馈保存为文字供后续尝试使用。本工程已有持久反馈，值得借用的是遇到同类任务时按场景取回经验。[论文](https://arxiv.org/abs/2303.11366)

autoresearch 在固定输入、评估方法和训练预算下比较候选并记录取舍。协作协议的效果依赖任务，因此本次采用一个可复现的失败场景和兼容场景分别验收。[实验协议](https://github.com/karpathy/autoresearch/blob/master/program.md)

自动统计反馈条数或通过测试总数，很难回答一次交接有没有拿到正确的任务。此次只在有人决定试改时补比较步骤，普通任务沿用现有表单。模板可复用的经验是触发条件、改动与可观察结果三者之间的联系。

## 验证记录

Windows / Python 3.13.8，设置 `PYTHONUTF8=1`。将新增用例与基线检查器组合运行，再在同一环境复跑候选版本。聚焦命令为 `python -m unittest discover -s tests -p test_project_template.py -k duplicate -v`。

| 分发副本输入 | 基线检查器 | 候选检查器 |
| --- | --- | --- |
| 索引含两个「最近完成」，前一区段引用 cancelled 任务 | 返回 0，漏报 | 返回 1，指出重名分区 |
| CURRENT 含上述两个区段 | 返回 0，漏报 | 返回 1，指出重名分区 |
| CURRENT 含两个自定义「备注」和代码块里的「最近完成」示例 | 返回 0 | 返回 0 |

保留这项检查和复现用例，错误时由维护者合并同名标准区段。使用说明与原反馈入口相连，继续使用已有任务记录。真实客户端能否因复用经验而减少接手时间或返工，尚待实际项目验证。

Windows 上运行 `python -m unittest discover -s tests -v`，Python 3.13.8 通过 132 项（690.143 秒），Python 3.9.25 通过 132 项（713.681 秒）。两版运行 `python tools/check_template.py --root . --maintenance` 均返回 `TEMPLATE_OK files=35`。本轮未运行 Ubuntu 或远端 CI。

## 推送后的 CI 修正

提交 c954379 的[首次远端检查](https://github.com/duskbreakmist/mulagent-project-template/actions/runs/44885774391)中，Windows 两组出现中文诊断编码断言失败，Ubuntu 26.04 在安装 Python 3.9 时失败。此次修正范围为测试子进程和 CI 运行器，验收包括关闭父进程 UTF-8 模式后运行原失败用例，以及核对修正提交上全部四组远端结果。

测试现在用 `-X utf8` 启动需要解码中文诊断的检查器。Windows / Python 3.13.8 设置 `PYTHONUTF8=0`，重跑失败日志对应的四个测试方法（含两个分区子用例），全部通过。维护检查返回 `TEMPLATE_OK files=35`。根据 [setup-python 构建清单](https://github.com/actions/python-versions/blob/main/versions-manifest.json)，Linux / Python 3.9 使用提供 x64 构建的 Ubuntu 24.04，3.13 继续跟随 ubuntu-latest。

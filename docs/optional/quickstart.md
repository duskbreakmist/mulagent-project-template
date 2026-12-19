# mulagent_template 首次安装与日常命令

## 1. 在新电脑上安装一次

Windows PowerShell 需要 Git、Python 3.9+，推荐使用已测试的 Python 3.13。先确认 Python 能启动，Git 已配置自己的提交身份。

```powershell
git --version
python --version
git config --get user.name
git config --get user.email
```

如果没有配置身份，将下面的示例替换为本人信息后执行。已有配置可跳过。--global 对当前用户的所有 Git 仓库生效。

```powershell
git config --global user.name "你的名字"
git config --global user.email "你的提交邮箱"
```

将第一行换成自选的空目录或尚未创建的目录。工具目录与业务工程分开放。

```powershell
$Tool = "H:\Tools\mulagent_template"
git clone --branch main https://github.com/duskbreakmist/mulagent-project-template.git "$Tool"
& "$Tool\bin\mulagent_template.cmd" version
& "$Tool\bin\mulagent_template.cmd" doctor
```

手动打开“编辑账户的环境变量”，选择用户变量 Path → 编辑 → 新建，填入实际的 bin 目录，如 `H:\Tools\mulagent_template\bin`。保留原有条目。重新打开终端后执行下列命令。

```powershell
Get-Command mulagent_template
mulagent_template version
mulagent_template doctor
```

只想在当前终端生效时，在首次克隆的同一个 PowerShell 会话中运行 `$env:Path = "$Tool\bin;$env:Path"`。不加 PATH 也可沿用上面的完整路径调用方式。

Linux 或 macOS 已有 Git、python3 及提交身份时可用以下命令。要永久生效，自行把 export 一行按实际路径写入 shell 配置。

```sh
git clone --branch main https://github.com/duskbreakmist/mulagent-project-template.git "$HOME/tools/mulagent_template"
export PATH="$HOME/tools/mulagent_template/bin:$PATH"
mulagent_template doctor
```

## 2. 新建业务工程

换成实际业务路径。init 仅用于空目录，会建立 Git 初始提交、检查模板并登记看板。默认从 GitHub main 获取模板，不需要重复安装看板。

```powershell
New-Item -ItemType Directory -Path "H:\Work\Demo"
Set-Location "H:\Work\Demo"
mulagent_template init --name "演示工程"
mulagent_template check
mulagent_template list
mulagent_template dashboard
```

浏览器打开 [本机看板](http://127.0.0.1:8765/)。新服务在前台运行，可在另一终端继续工作，Ctrl+C 停止。重复调用会复用同一安装的服务。端口被其他应用占用时可执行 `mulagent_template dashboard --port 8766`。

## 3. 接入已有项目

已有模板的工程仅需登记一次。旁路模式使用协作目录。首次接入已有业务代码且没有模板时，先阅读[已有工程说明](../template-usage.md)或[旁路说明](../sidecar.md)。

```powershell
Set-Location "H:\Work\Demo"
mulagent_template register
mulagent_template status
mulagent_template check
```

当 Agent 按进度规范更新 .agents/tasks 中的 Markdown 时，看板每 3 秒刷新。刚初始化没有正式任务时，空列表属于正常情况。

## 4. 更新与自维护

升级已安装的工具可在任意目录执行，要求工具仓库位于 main 且工作区干净。升级后重启正在运行的看板，刷新页面。

```powershell
mulagent_template self-update
mulagent_template doctor
```

更新一个业务工程前先保存改动。检查预览没有冲突后执行 update，它会自动提交模板变更。升级工具不会批量更新业务工程。

```powershell
Set-Location "H:\Work\Demo"
git status --short
mulagent_template update --check
mulagent_template update
mulagent_template check
```

母模板开发目录使用 status 和 check 查看维护任务、验证分发种子。母模板无需 init 或业务 update。个人登记和估算保存在工具目录 config/projects.json，迁移前单独备份。详见[完整命令参考](../../components/dashboard/README.md)。

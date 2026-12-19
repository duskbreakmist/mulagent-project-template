# <标题>（系统与环境档案）

- kind: environment
- target: 本机 / WSL / 虚拟机 / 远端服务器 / 开发板（按实际填写）
- updated: YYYY-MM-DD

> 只记录与具体机器、操作系统、连接方式和工具安装位置相关的环境事实。严禁写入密码、私钥、API Key 或会话令牌；跨机器通用的编程／工具踩坑请放入 `config/playbooks/`。

## 连接与环境确认

- 连接命令：如本机 PowerShell、`wsl` 或 `ssh <host-alias>`
- 首条确认命令：如 `uname -a && pwd && whoami` 或 `python --version`
- 系统与架构：如 Windows 11 x64 / Ubuntu 20.04 x86_64 / armhf

## 工具链与本地路径

- Python / 虚拟环境：记录解释器命令与编码注意事项（如 `-X utf8`）
- 专用软件／SDK 路径：如本机 Blender、交叉编译器或构建工具路径
- 目录与挂载边界：源码工作区、共享目录或远端同步位置

## 本环境特有注意事项

- 记录终端编码、权限限制、端口占用或网络代理等机器级特征。

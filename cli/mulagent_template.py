"""便携式模板管理。安装目录跟随启动器，工程目录跟随调用者。"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME))
from components.dashboard import memory, server


def git(*args):
    return subprocess.check_output(["git", "-C", str(HOME), *args], text=True,
                                   encoding="utf8").strip()


def tool(name, root, *args):
    # 只执行安装目录中的受信脚本，不执行目标工程中的同名程序。
    command = [sys.executable, "-B", "-X", "utf8", str(HOME / "tools" / name)]
    if name == "template_manager.py":
        command.append(args[0])
        args = args[1:]
    return subprocess.call([*command, "--root", str(root), *args])


def check(root):
    flags = ["--maintenance"] if server.maintenance(root) else []
    return tool("check_template.py", root, *flags)


def register(root, name=None, remove=False):
    raw = server.load()
    entries = json.loads(raw)["projects"]
    index = next((i for i, e in enumerate(entries)
                  if (HOME / e["path"]).resolve() == root), None)
    if remove:
        if index is None:
            raise ValueError("工程未登记")
        server.change(dict(action="remove", index=index, version=server.version(raw)))
        print("已移除登记及本地估算，源工程保留", root)
    elif index is None:
        server.change(dict(action="add", path=str(root), name=name or root.name,
                           version=server.version(raw)))
        print("已登记", root)
    else:
        print("已登记，保留原有配置", root)


def parser():
    p = argparse.ArgumentParser(prog="mulagent_template", description=__doc__)
    commands = p.add_subparsers(dest="cmd", required=True)
    for key, label in (("version", "显示安装目录及 Git 版本"), ("self-update", "快进更新工具仓库"),
                       ("list", "列出登记工程"), ("doctor", "检查安装和登记状态")):
        commands.add_parser(key, help=label)
    dash = commands.add_parser("dashboard", help="启动本机看板")
    dash.add_argument("--port", type=int, default=8765)
    dash.add_argument("--no-open", action="store_true")
    dig = commands.add_parser("digest", help="只读聚合跨工程反馈、踩坑与分层档案摘要")
    dig.add_argument("--no-write", action="store_true", help="仅终端输出，不写 config/feedback-digest.md")
    dig.add_argument("--include-maintenance", action="store_true", help="包含母模板自身维护任务记录")
    mem = commands.add_parser("memory", help="管理本机系统环境档案与跨工程领域手册")
    mem_sub = mem.add_subparsers(dest="mem_cmd", required=True)
    mem_list = mem_sub.add_parser("list", help="列出系统环境档案与领域手册")
    mem_list.add_argument("--kind", choices=("all", "env", "playbook"), default="all")
    mem_init = mem_sub.add_parser("init", help="从模板初始化系统环境档案或领域手册")
    mem_init.add_argument("kind", choices=("env", "playbook"), help="env=系统环境档案，playbook=技术领域手册")
    mem_init.add_argument("slug", help="文件名标识，如 local-win11 或 blender-mmd")
    mem_init.add_argument("--title", help="自定义标题")
    recall = mem_sub.add_parser("recall", help="按需查本工程和共享手册，最多三条")
    recall.add_argument("query")
    recall.add_argument("--root", type=Path, default=Path.cwd())
    recall.add_argument("--env", action="store_true", help="仅查本机环境档案")
    verify = mem_sub.add_parser("verify", help="核对跨工程复验记录，不执行命令")
    verify.add_argument("key", help="手册名@版本指纹")
    verify.add_argument("--source", type=Path, required=True, help="来源协作目录")
    verify.add_argument("--origin", required=True, help="来源任务 ID")
    verify.add_argument("--root", type=Path, default=Path.cwd())
    verify.add_argument("--task", required=True, help="目标任务 ID")
    mem_search = mem_sub.add_parser("search", help="跨环境档案、领域手册、单工程 lessons 与反馈检索")
    mem_search.add_argument("query", help="搜索关键词（空格分隔多词同时匹配）")
    mem_search.add_argument("--kind", choices=("all", "env", "playbook", "lessons", "feedback"), default="all")
    for key, label in (("init", "初始化空工程并登记"), ("update", "更新业务工程"),
                       ("check", "检查工程或母模板"), ("status", "查看模块进度"),
                       ("register", "登记已有协作目录"), ("unregister", "移除登记及本地估算")):
        sub = commands.add_parser(key, help=label)
        sub.add_argument("--root", default=".", type=Path, help="协作目录，默认当前目录")
        if key in ("init", "register"):
            sub.add_argument("--name", help="看板项目名称")
        if key in ("init", "update"):
            sub.add_argument("--source", help="模板 Git 地址或本地 Git 仓库")
            sub.add_argument("--ref", help="分支或标签")
        if key == "init":
            sub.add_argument("--sidecar", type=Path, metavar="PROJECT", help="绑定现有业务仓库")
            sub.add_argument("--no-register", action="store_true")
        if key == "update":
            sub.add_argument("--check", action="store_true", help="只预览")
        if key == "unregister":
            sub.add_argument("--yes", action="store_true", required=True, help="确认清除本地估算")
    return p


def main():
    args = parser().parse_args()
    cmd = args.cmd
    root = getattr(args, "root", Path.cwd()).resolve()
    if cmd == "version":
        print("mulagent_template", git("rev-parse", "--short", "HEAD"), HOME)
    elif cmd == "self-update":
        if (Path(git("rev-parse", "--show-toplevel")).resolve() != HOME
                or git("branch", "--show-current") != "main" or git("status", "--porcelain")):
            raise ValueError("请先保存工具仓库改动并切回 main")
        subprocess.run(["git", "-C", str(HOME), "pull", "--ff-only", "origin", "main"], check=True)
        return check(HOME)
    elif cmd == "dashboard":
        if not 1 <= args.port <= 65535:
            raise ValueError("无效端口")
        server.serve(args.port, not args.no_open)
    elif cmd == "digest":
        projects = server.snapshot(with_hub=False)["projects"]
        report = memory.build_digest(server.CONFIG.parent, projects,
                                     args.include_maintenance, not args.no_write)
        if args.no_write:
            print(report["content"])
        else:
            print(f"已生成摘要 {report['path']}（完整 {report['projects']}，部分 {report['partial']}，失败 {report['failed']}，反馈 {report['feedbacks']}，"
                  f"问题/备注 {report['signals']}，环境 {report['environments']}，领域手册 {report['playbooks']}）")
    elif cmd == "memory":
        cfg = server.CONFIG.parent
        if args.mem_cmd == "list":
            items = memory.list_notes(cfg, args.kind)
            for item in items:
                label = "系统环境" if item["kind"] == "env" else "领域手册"
                print(f"[{label}] {item['slug']} · {item['title']} ({item['updated']}) {item['file']}")
            if not items:
                print("暂无记录。可用 mulagent_template memory init env|playbook <名称> 创建。")
        elif args.mem_cmd == "init":
            print("已创建", memory.init_note(cfg, args.kind, args.slug, args.title))
        elif args.mem_cmd == "verify":
            records = memory.verify_reuse(cfg, args.key, args.source, args.origin, root, args.task)
            print("两工程复验证据一致（未执行记录中的命令）", args.key)
            for path, proof in records:
                print(path, proof)
        else:
            if args.mem_cmd == "recall":
                hits = memory.recall(cfg, root, args.query, args.env)
            else:
                hits = memory.search_memory(cfg, server.snapshot(with_hub=False)["projects"], args.query, args.kind)
            for h in hits:
                if "key" in h:
                    print(h["key"])
                print(f"[{h['layer']} · {h['source']}] {h['title']} -> {h['file']}\n  {h['snippet']}")
            if not hits:
                print("未找到匹配项")
    elif cmd in ("list", "doctor"):
        if cmd == "doctor":
            print("安装目录", HOME, "Python", sys.version.split()[0], git("--version"))
            if check(HOME):
                return 1
        failed = False
        for item in server.snapshot(with_hub=False)["projects"]:
            print(item["name"], item["path"], "；".join(item["errors"]))
            failed |= bool(item["errors"])
        return int(failed and cmd == "doctor")
    elif cmd == "status":
        entries = json.loads(server.load())["projects"]
        entry = next((e for e in entries if (HOME / e["path"]).resolve() == root),
                     dict(name=root.name, path=str(root)))
        info = server.project(entry, 0)
        print(info["name"], root)
        for m in info["modules"]:
            stats = m.get("stats")
            detail = f"任务 {stats['done']}/{stats['total']} ({stats['progress']}%)" if stats else ""
            estimate = "" if m.get("auto") else f"估算 {m['progress']}%"
            print(m["name"], estimate, detail)
        for error in info["errors"]:
            print(error, file=sys.stderr)
        return int(bool(info["errors"]))
    elif cmd in ("register", "unregister"):
        register(root, getattr(args, "name", None), cmd == "unregister")
    elif cmd == "check":
        return check(root)
    else:
        if root == HOME or server.maintenance(root) or (cmd == "init" and HOME in root.parents):
            raise ValueError("母模板自身使用 check 和 self-update，业务工程请放在安装目录之外")
        flags = []
        if args.source:
            flags.extend(["--source", args.source])
        if args.ref:
            flags.extend(["--ref", args.ref])
        if cmd == "init":
            flags.append("--commit")
            if args.sidecar:
                flags.extend(["--mode", "sidecar", "--project-root", str(args.sidecar.resolve())])
        elif args.check:
            flags.append("--check")
        # 临时下载留在安装目录，环境只影响本次调用及其子进程。
        cache = HOME / "config/cache"
        cache.mkdir(exist_ok=True)
        for key in ("TMPDIR", "TEMP", "TMP"):
            os.environ[key] = str(cache)
        result = tool("template_manager.py", root, cmd, *flags)
        if result or (cmd == "update" and args.check):
            return result
        if check(root):
            return 1
        if cmd == "init" and not args.no_register:
            try:
                register(root, args.name)
            except (OSError, ValueError, KeyError, TypeError):
                print("工程已初始化，请修复配置后执行 register，无需重复 init。", file=sys.stderr)
                raise
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        print("错误", exc, file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)

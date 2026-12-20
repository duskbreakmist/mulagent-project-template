"""工程目录只读，个人配置独立保存。"""
import argparse
import hashlib
import json
import re
import socket
import threading
import webbrowser
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

try:
    from . import memory
except ImportError:
    import memory

ASSETS = Path(__file__).resolve().parent
BASE = ASSETS.parents[1]
CONFIG = BASE / "config/projects.json"
LOCK = threading.Lock()
STATES = "todo in_progress blocked review done cancelled".split()


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False).encode()


def load():
    return (CONFIG if CONFIG.exists() else CONFIG.with_name("projects.example.json")).read_bytes()


def version(raw):
    return hashlib.sha256(raw).hexdigest()


def tasks(root, folder, errors):
    items = {}
    for file in memory.markdown(root, folder, errors):
        if file.stem.lower() == "readme" or file.stem.lower().startswith("template"):
            continue
        try:
            head = re.split(r"(?m)^ {0,3}##[ \t]", file.read_text(encoding="utf-8-sig"), maxsplit=1)[0]
        except (OSError, UnicodeError) as exc:
            errors.append(f"{file.name} · {exc}")
            continue
        fields = {k: v.strip(" "+chr(96)) for k, v in
                  re.findall(r"(?m)^[-*] +([\w-]+) *[:：] *(.*)$", head)}
        if fields.get("status") not in STATES:
            errors.append(file.name + " 缺少有效 status")
            continue
        title = re.search(r"(?m)^# +(.+)", head)
        task = {k: fields.get(k, "") for k in
                "module status priority owner updated parent blocker summary".split()}
        task.update(id=file.stem, file=str(file),
                    title=title[1].removeprefix(file.stem).strip() if title else file.stem)
        task["parent"] = task["parent"].split("]")[0].lstrip("[").removesuffix(".md").strip()
        if task["blocker"] == "无":
            task["blocker"] = ""
        items[file.stem] = task
    return items


def maintenance(path):
    # 母模板的根任务目录只保存可分发种子，真实维护任务在 docs 下。
    return ((path / "docs/maintenance/COORDINATION.md").is_file()
            and (path / "docs/maintenance/tasks").is_dir()
            and (path / ".agents/template_manifest.json").is_file())


def project(entry, index):
    errors, modules = [], []
    out = dict(index=index, name=entry.get("name", "?"), path=entry.get("path", ""),
               tasks=[], modules=modules, errors=errors, external=False)
    try:
        path = (BASE / entry["path"]).resolve()
        out["path"] = str(path)
        out["builtin"] = path == BASE
        meta = path / ".agents"
        if not memory.inside(path, meta) or not meta.is_dir():
            raise ValueError("找不到 .agents，请检查路径")
        if maintenance(path):
            meta = path / "docs/maintenance"
            out["maintenance"] = True
        items = tasks(path, meta / "tasks", errors)
        if out.get("maintenance"):
            for task in items.values():
                task["module"] = task["module"] or "历史维护"
        out["tasks"] = list(items.values())
        source = meta / "progress.json"
        out["external"] = memory.inside(path, source, errors) and source.exists()
        specs = json.loads(source.read_bytes())["modules"] if out["external"] else entry.get("modules", [])
        names = set()
        if not isinstance(specs, list):
            raise ValueError("modules 应为数组")
        for m in specs:
            name, pct = m["name"], m["progress"]
            if not isinstance(name, str) or not name.strip() or name in names:
                raise ValueError("模块名称缺失或重复")
            if type(pct) not in (int, float) or not 0 <= pct <= 100:
                raise ValueError(name + " 进度应为 0–100")
            names.add(name)
            modules.append({k: m.get(k, "") for k in "name progress summary priority updated".split()})
            for key in m.get("tasks", []):
                if key in items:
                    items[key]["module"] = name
        # 继承最近上级的模块，异常父链断开并提示。
        for t in items.values():
            node, seen = t, set()
            while node["parent"] in items:
                if node["id"] in seen:
                    errors.append(t["id"] + " 父任务循环")
                    t["parent"] = ""
                    break
                seen.add(node["id"])
                node = items[node["parent"]]
                t["module"] = t["module"] or node["module"]
            if t["parent"] not in ("", "无", "-", "none") and t["parent"] not in items:
                errors.append(t["id"] + " 缺少父任务 " + t["parent"])
        # 仅统计未取消的叶任务。
        active = [t for t in items.values() if t["status"] != "cancelled"]
        parents = {t["parent"] for t in active}
        leaves = [t for t in active if t["id"] not in parents]
        out.update(total=len(leaves), done=sum(t["status"] == "done" for t in leaves))
        # 同名估算与验收口径并存，不重复计算模块数。
        by_name = {m["name"]: m for m in modules}
        groups = {}
        for task in leaves:
            groups.setdefault(task["module"] or "未分类", []).append(task)
        for name, group in sorted(groups.items()):
            done = sum(t["status"] == "done" for t in group)
            pct = round(done * 100 / len(group))
            latest = max(group, key=lambda t: (t["updated"], t["id"]))
            detail = dict(done=done, total=len(group), progress=pct,
                          updated=latest["updated"], summary=latest["summary"])
            if name in by_name:
                by_name[name]["stats"] = detail
            else:
                modules.append(dict(name=name, progress=pct, updated=latest["updated"],
                                    summary=latest["summary"], stats=detail, auto=True))
    except (ValueError, OSError, KeyError, TypeError, RuntimeError, AttributeError) as exc:
        errors.append(str(exc))
    return out


def snapshot(with_hub=True):
    raw = load()
    entries = json.loads(raw)["projects"]
    projects = [project(e, i) for i, e in enumerate(entries)]
    return dict(version=version(raw), projects=projects,
                hub=memory.hub_snapshot(CONFIG.parent, projects) if with_hub else None)


def change(body):
    raw = load()
    if body["version"] != version(raw):
        raise ValueError("配置已更新，请关闭表单后重新编辑")
    config = json.loads(raw)
    entries = config["projects"]
    action = body["action"]
    if action == "add":
        path = Path(body["path"].strip())
        if not path.is_absolute() or not (path / ".agents").is_dir():
            raise ValueError("请填写含 .agents 的工程绝对路径")
        if any((BASE / e["path"]).resolve() == path.resolve() for e in entries):
            raise ValueError("项目已登记")
        entries.append(dict(path=str(path.resolve()), name=body["name"].strip() or path.name))
    else:
        i = body["index"]
        if type(i) != int or not 0 <= i < len(entries):
            raise ValueError("项目不存在")
        if action == "remove":
            if (BASE / entries[i]["path"]).resolve() == BASE:
                raise ValueError("保留本安装的母模板维护入口")
            entries.pop(i)
        elif action == "edit":
            target = (BASE / entries[i]["path"]).resolve()
            meta = "docs/maintenance" if maintenance(target) else ".agents"
            if (target / meta / "progress.json").exists():
                raise ValueError("请在工程 progress.json 中维护模块")
            mods = entries[i].setdefault("modules", [])
            name, value = body["name"].strip(), body["progress"]
            if not name or type(value) is not int or not 0 <= value <= 100:
                raise ValueError("请填写模块名及 0–100 的整数")
            old = next((m for m in mods if m["name"] == name), None)
            if old is None:
                old = dict(name=name)
                mods.append(old)
            old.update(progress=value, summary=body["summary"].strip(),
                       priority=body["priority"], updated=date.today().isoformat())
        else:
            raise ValueError("未知操作")
    tmp = CONFIG.with_suffix(".tmp")
    # CLI 和浏览器可能同时写登记表。独占临时文件后再核对版本。
    try:
        stream = tmp.open("xb")
    except FileExistsError:
        raise ValueError(f"登记表正在写入，请重试或检查临时文件 {tmp}") from None
    try:
        with stream:
            stream.write(encode(config))
        if raw != load():
            raise ValueError("配置已变化，请刷新后重试")
        tmp.replace(CONFIG)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


class Handler(BaseHTTPRequestHandler):
    def send(self, code, data, mime="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def valid(self):
        return self.headers.get("Host") in (f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}")

    def do_GET(self):
        if not self.valid():
            return self.send_error(403)
        files = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
                 "/style.css": ("style.css", "text/css")}
        if self.path in files:
            name, mime = files[self.path]
            return self.send(200, (ASSETS / "web" / name).read_bytes(), mime)
        if self.path == "/health":
            return self.send(200, encode({"mulagent_template": str(BASE)}))
        if self.path != "/api":
            return self.send_error(404)
        try:
            self.send(200, encode(snapshot()))
        except (ValueError, OSError, TypeError, KeyError, AttributeError) as exc:
            self.send(500, encode(dict(error=str(exc))))

    def do_POST(self):
        if not self.valid() or self.path != "/api" or self.headers.get("Origin") != "http://" + self.headers["Host"] or self.headers.get("Content-Type") != "application/json":
            return self.send_error(403)
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= 65536:
                raise ValueError("请求长度无效")
            with LOCK:
                change(json.loads(self.rfile.read(n)))
            self.send(200, b"{}")
        except (ValueError, TypeError, KeyError, OSError, AttributeError, RuntimeError) as exc:
            self.send(400, encode(dict(error=str(exc))))

    def log_message(self, *args):
        pass


class LocalServer(ThreadingHTTPServer):
    # Windows 上 SO_REUSEADDR 允许多个服务同时监听，同端口必须独占。
    allow_reuse_address = not hasattr(socket, "SO_EXCLUSIVEADDRUSE")

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def serve(port=8765, launch=False):
    try:
        listener = LocalServer(("127.0.0.1", port), Handler)
    except OSError as exc:
        # 只复用明确报告同一安装目录的本地服务。
        from http.client import HTTPConnection, HTTPException
        conn = HTTPConnection("127.0.0.1", port, timeout=2)
        try:
            conn.request("GET", "/health")
            response = conn.getresponse()
            if response.status != 200 or json.loads(response.read(4096))["mulagent_template"] != str(BASE):
                raise ValueError("不是当前安装")
        except (HTTPException, OSError, ValueError, KeyError, TypeError) as error:
            raise OSError(f"端口 {port} 不可用，请指定其他 --port。{exc}") from error
        finally:
            conn.close()
        url = f"http://127.0.0.1:{port}"
        print("看板已启动", url)
        if launch:
            webbrowser.open(url)
        return
    with listener as server:
        url = f"http://127.0.0.1:{server.server_port}"
        print(url, flush=True)
        if launch:
            webbrowser.open(url)
        server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args()
    serve(args.port, args.open)

"""只读检查模板完整性、链接及标准任务记录。"""
import argparse
from datetime import date
import ast
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
from urllib.parse import unquote, urlsplit

ACTIVE_STATUSES = {"todo", "in_progress", "blocked", "review"}
TASK_STATUSES = ACTIVE_STATUSES | {"done", "cancelled"}
# 固定最小协议／工具锚点，而不是复制整个分发清单；允许新增组成文件。
CORE_FILES = {"AGENTS.md", ".agents/PROTOCOL.md", ".agents/coordination.md",
              ".agents/guides/git.md", ".agents/guides/modes.md",
              ".agents/tasks/TEMPLATE-lite.md", ".agents/template_manifest.json",
              "tools/check_template.py", "tools/template_manager.py"}
DEVELOPMENT_PREFIXES = ("docs/maintenance/", "tests/", ".github/", "tools/legacy/",
                        "bin/", "cli/", "components/", "config/")
SEEDS = {"README.md", "agents_list.md", ".agents/coordination.md",
         ".agents/tasks/README.md", "docs/CURRENT.md"}
RUNTIME_DIRS = {".agents/tasks", ".agents/messages", ".agents/handoffs",
                ".agents/feedback", ".agents/plans", ".agents/runs",
                ".agents/scratch", "results", "docs/history"}


def path_key(name):
    # 与管理器保持同一静态路径约束；交叉回归防止漂移，不导入待检查代码。
    if not isinstance(name, str) or re.search(r'[\x00-\x1f<>:"\\|?*]', name):
        raise ValueError("非法模板路径")
    relative = PurePosixPath(name)
    if (relative.is_absolute() or ".." in relative.parts or not relative.parts or
            name != relative.as_posix()):
        raise ValueError("非法模板路径: " + name)
    for part in relative.parts:
        if (part.endswith((".", " ")) or
                re.fullmatch(r"(?:con|prn|aux|nul|com[1-9]|lpt[1-9]|conin\$|conout\$)(?:\..*)?",
                             part, re.IGNORECASE)):
            raise ValueError("不可移植的模板路径: " + name)
    key = name.casefold()
    if (any(part.casefold() == ".git" for part in relative.parts) or
            key in (".agents/template-state.json", ".agents/.template-update.lock",
                    ".agents/template-updates", ".agents/sidecar.json") or
            key.startswith((".agents/template-updates/", ".agents/sidecar.json/"))):
        raise ValueError("保留路径: " + name)
    return key


def protected(name):
    name = path_key(name)
    if name in {seed.casefold() for seed in SEEDS} or name == ".agents/progress.json":
        return True
    parent = PurePosixPath(name).parent.as_posix()
    for directory in RUNTIME_DIRS:
        if name.startswith(directory + "/"):
            leaf = PurePosixPath(name).name
            return parent != directory or not (leaf == "readme.md" or leaf.startswith("template"))
    return False


def safe_path(root, relative):
    # 解析符号链接后再核对边界，清单、链接和任务扫描都不能越出工程。
    path = root / relative
    if not path.resolve().is_relative_to(root):
        raise ValueError("路径逃逸工程: " + str(relative))
    return path


def readable_text(path):
    text = path.read_text(encoding="utf-8")
    if not text.strip() or text.startswith("\ufeff") or "\ufffd" in text:
        raise ValueError("空文件或编码异常: " + str(path))
    return text


def unfenced_lines(text):
    # 示例代码不参与链接校验；支持反引号和波浪线围栏，长度必须匹配。
    fence = None
    for line in text.splitlines():
        match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if match and match[1][0] == fence[0] and len(match[1]) >= len(fence) and not match[2].strip():
                fence = None
            continue
        if match:
            fence = match[1]
            continue
        yield line


def prose_only(text):
    return re.sub(r"(`+).*?\1", "", "\n".join(unfenced_lines(text)))


def destination(text, start):
    """读取链接首个目标，允许尖括号、转义和括号文件名；标题不属于目标。"""
    while start < len(text) and text[start].isspace():
        start += 1
    if start < len(text) and text[start] == "<":
        end = text.find(">", start + 1)
        return text[start + 1:end] if end >= 0 else ""
    result = []
    depth = 0
    while start < len(text):
        char = text[start]
        if char == "\\" and start + 1 < len(text):
            result.append(text[start + 1])
            start += 2
            continue
        if char.isspace() or (char == ")" and depth == 0):
            break
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        result.append(char)
        start += 1
    return "".join(result)


def check_links(root, path, text):
    prose = prose_only(text)
    targets = [destination(prose, match.end()) for match in re.finditer(r"\]\(", prose)]
    # 引用式链接的目标在定义中；不把脚注定义当文件路径。
    targets += [destination(prose, match.end()) for match in
                re.finditer(r"(?m)^ {0,3}\[(?!\^)[^\]\n]+\]:\s*", prose)]
    for target in targets:
        if not target or target.startswith("#"):
            continue
        parts = urlsplit(target)
        if parts.scheme or parts.netloc:
            continue  # 不联网验证外部 URL／mailto／Codex 链接。
        local = unquote(parts.path)
        if not local:
            continue
        relative = (path.parent / local).relative_to(root) if not Path(local).is_absolute() else Path(local)
        resolved = safe_path(root, relative)
        if not resolved.exists():
            raise ValueError("断链: " + str(path.relative_to(root)) + " -> " + target)


def normalize_parent(value):
    # 与看板一致，兼容纯任务 ID 与同目录 Markdown 链接写法。
    return value.split("]")[0].lstrip("[").removesuffix(".md").strip()


def check_progress(text, path, in_subdir=False):
    # 显式版本区分旧任务和新格式，避免更新模板破坏存量记录。
    if not re.search(r"(?m)^- +progress_schema *:", text):
        return None
    if in_subdir:
        raise ValueError(f"{path} 必须直接放在任务目录下")
    fields = {}
    keys = "progress_schema module parent priority owner status summary blocker updated".split()
    for key, value in re.findall(r"(?m)^- +([a-z_]+) *: *(.*)$", text):
        if key in keys:
            if key in fields:
                raise ValueError(f"{path} 重复进度字段 {key}")
            fields[key] = value.strip().strip(chr(96))
    for key in keys:
        value = fields.get(key, "")
        if not value or (value.startswith("<") and value.endswith(">")):
            raise ValueError(f"{path} 请填写进度字段 {key}")
    if fields["progress_schema"] != "1":
        raise ValueError(f"{path} 未知 progress_schema")
    if fields["priority"] not in ("P0", "P1", "P2", "P3"):
        raise ValueError(f"{path} 非法 priority")
    parent = normalize_parent(fields["parent"])
    if not parent or parent == path.stem:
        raise ValueError(f"{path} parent 不能指向自身或为空")
    if (fields["status"] == "blocked") == (fields["blocker"] == "无"):
        raise ValueError(f"{path} blocker 与 status 不一致")
    try:
        if date.fromisoformat(fields["updated"]).isoformat() != fields["updated"]:
            raise ValueError()
    except ValueError:
        raise ValueError(f"{path} updated 应为 YYYY-MM-DD") from None
    return parent


def task_statuses(root, directory=".agents/tasks"):
    tasks = safe_path(root, directory)
    result = {}
    parents = {}
    for path in sorted(tasks.rglob("*.md")):
        rel = path.relative_to(root)
        safe_path(root, rel)
        if path.stem.lower() == "readme" or path.stem.lower().startswith("template"):
            continue
        text = re.split(r"(?m)^ {0,3}##[ \t]", readable_text(path), maxsplit=1)[0]
        parent = check_progress(text, rel, path.parent != tasks)
        # 只读取任务头部字段；正文示例或检查输出中的 status 不是任务状态。
        statuses = re.findall(r"(?m)^\s*(?:-\s*)?status\s*:\s*([^\n]*)$", text)
        if len(statuses) > 1:
            raise ValueError("重复 status: " + str(rel))
        if not statuses:
            continue
        status = statuses[0].split("#", 1)[0].strip().strip("`")
        if status not in TASK_STATUSES:
            raise ValueError("非法任务 status: " + str(rel))
        result[path.resolve()] = status
        if path.parent == tasks:
            if parent is None:
                raw_parent = re.findall(r"(?m)^- +parent *: *(.*)$", text)
                parent = normalize_parent(raw_parent[0].strip().strip("`")) if raw_parent else "无"
                no_parent = ("", "无", "-", "none")
            else:
                no_parent = ("无",)
            parents[path.stem] = (rel, "" if parent in no_parent else parent)
    for stem, (rel, parent) in parents.items():
        if not parent:
            continue
        if parent not in parents:
            raise ValueError(f"{rel} 缺少父任务 {parent}")
        node, seen = stem, set()
        while node:
            if node in seen:
                raise ValueError(f"{rel} 父任务循环")
            seen.add(node)
            node = parents[node][1]
    return result


def record_sections(text, standard_titles, path):
    # 合并记录可能留下同名标题，不能用后一段覆盖前一段的验收内容。
    parts = re.split(r"(?m)^ {0,3}##[ \t]+(.+?)[ \t]*$", "\n".join(unfenced_lines(text)))
    sections = {}
    for title, content in zip(parts[1::2], parts[2::2]):
        if title in standard_titles:
            if title in sections:
                raise ValueError(f"{path}: 重复标准分区: {title}")
            sections[title] = content
    return sections


def linked_task(root, path, text):
    prose = prose_only(text)
    for match in re.finditer(r"\]\(", prose):
        target = urlsplit(destination(prose, match.end()))
        if target.scheme or target.netloc or not target.path:
            continue
        candidate = safe_path(root, path.parent / unquote(target.path)).resolve()
        if (candidate.is_relative_to(root / ".agents/tasks") and candidate.suffix == ".md" and
                candidate.name != "README.md" and not candidate.name.startswith("TEMPLATE")):
            return candidate
    return None


def check_record_status(root, path, section, task, statuses, allowed):
    status = statuses.get(task)
    if status not in allowed:
        raise ValueError(f"{path.relative_to(root)} / {section}: {task.relative_to(root)} "
                         f"的 status 为 {status or '缺失'}，不属于此区段")
    return status


def check_task_index(root, path, text, statuses):
    allowed_by_section = {"活跃任务": ACTIVE_STATUSES, "最近完成": {"done"}}
    sections = record_sections(text, allowed_by_section, path.relative_to(root))
    seen = set()
    for section, allowed in allowed_by_section.items():
        rows = sections.get(section, "").strip().splitlines()
        # 旧版表格带 status 列；新版只保留导航所需的两列。
        for index, line in enumerate(rows):
            if re.match(r"^\s*\|\s*ID／文件\s*\|", line):
                break
        else:
            continue
        header = rows[index].strip().strip("|").split("|")
        columns = [cell.strip().strip("`") for cell in header]
        status_column = columns.index("status") if "status" in columns else None
        count = 0
        for row in rows[index + 2:]:
            if not row.lstrip().startswith("|"):
                break
            cells = re.split(r"(?<!\\)\|", row.strip().strip("|"))
            task = linked_task(root, path, cells[0])
            if task is None:
                raise ValueError(f"{path.relative_to(root)} / {section}: 首列缺少任务链接")
            status = check_record_status(root, path, section, task, statuses, allowed)
            if status_column is not None and (
                    status_column >= len(cells) or cells[status_column].strip().strip("`") != status):
                raise ValueError(f"{path.relative_to(root)}: {task.relative_to(root)} 的 status 列与 task 不一致")
            if task in seen:
                raise ValueError(f"{path.relative_to(root)}: 重复索引 {task.relative_to(root)}")
            seen.add(task)
            count += 1
        if section == "活跃任务":
            missing = sorted(task for task, status in statuses.items()
                             if status in ACTIVE_STATUSES and task not in seen)
            if missing:
                names = "、".join(str(task.relative_to(root)) for task in missing)
                raise ValueError(f"{path.relative_to(root)}: 活跃任务缺少索引 {names}")
        elif count > 10:
            raise ValueError(f"{path.relative_to(root)} / {section}: 最多保留 10 项")


def check_current(root, path, text, statuses):
    allowed_by_section = {"活跃与待办": ACTIVE_STATUSES, "最近完成": {"done"}}
    sections = record_sections(text, allowed_by_section, path.relative_to(root))
    for section, allowed in allowed_by_section.items():
        content = sections.get(section, "")
        blocks = re.split(r"(?m)^ {0,3}###[ \t]+", content)
        # 三级标题后的正文可引用其他任务，只以标题首行判定归类。
        entries = [[line] for line in blocks[0].splitlines()
                   if re.match(r"(?:[-*+] |\d+[.)] |\[)", line)]
        entries.extend(block.splitlines() for block in blocks[1:] if block.strip())
        count = 0
        for lines in entries:
            task = linked_task(root, path, lines[0])
            if task is None:
                continue
            check_record_status(root, path, section, task, statuses, allowed)
            count += 1
            if section == "最近完成" and sum(bool(line.strip()) for line in lines[1:]) > 10:
                raise ValueError(f"{path.relative_to(root)} / {section}: {task.relative_to(root)} 摘要超过 10 行")
        if section == "最近完成" and count > 3:
            raise ValueError(f"{path.relative_to(root)} / {section}: 最多保留 3 项")


def check_maintenance_seeds(root):
    # 只在母仓库比较经审阅的空种子基准；业务工程可以正常填写这四份文件。
    baseline = json.loads(readable_text(safe_path(root, "tests/fixtures/template-seeds.json")))
    seeds = SEEDS - {"README.md"}
    if not isinstance(baseline, dict) or set(baseline) != seeds:
        raise ValueError("母模板空种子基准不完整")
    for name, expected in baseline.items():
        content = readable_text(safe_path(root, name)).encode("utf-8")
        if hashlib.sha256(content).hexdigest() != expected:
            raise ValueError("母模板分发种子发生变化，请核对空状态及基准: " + name)
    if safe_path(root, ".agents/progress.json").exists():
        raise ValueError("母模板根目录不能保存业务 progress.json")
    # 除默认忽略的 scratch 外，所有根运行目录只保留说明和格式模板，防止维护记录混入骨架。
    for directory in sorted(RUNTIME_DIRS - {".agents/scratch"}):
        folder = safe_path(root, directory)
        if not folder.exists():
            continue
        for path in folder.iterdir():
            rel = f"{directory}/{path.name}"
            if not path.is_file() or not (
                    path.name == "README.md" or (path.name.startswith("TEMPLATE") and path.suffix == ".md")):
                raise ValueError("母模板根运行目录不能保存实际记录: " + rel)


def check_sidecar(root):
    """独立核对本机双根绑定；不导入、执行待检查目录中的管理器。"""
    marker = safe_path(root, ".agents/sidecar.json")
    state_path = safe_path(root, ".agents/template-state.json")
    state = json.loads(readable_text(state_path)) if state_path.exists() else {}
    mode = state.get("installation_mode", "in-tree")
    if mode not in ("in-tree", "sidecar") or (mode != "sidecar" and marker.exists()):
        raise ValueError("旁路描述与安装模式不一致")
    if mode != "sidecar":
        return
    descriptor = json.loads(readable_text(marker))
    if (not isinstance(descriptor, dict) or descriptor.get("version") != 1 or
            not re.fullmatch(r"[0-9a-f]{32}", str(descriptor.get("id", ""))) or
            not re.fullmatch(r"[0-9a-f]{40,64}", str(descriptor.get("project_base_commit", "")))):
        raise ValueError("不支持的旁路描述")

    def git(repo, *args):
        result = subprocess.run(["git", *args], cwd=repo, capture_output=True)
        if result.returncode:
            raise ValueError("旁路 Git 检查失败；使用 bind 显式恢复: " +
                             result.stderr.decode("utf-8", "replace").strip())
        return result.stdout.decode("utf-8").strip()

    def config(repo, key):
        values = git(repo, "config", "--local", "--get-all", key).splitlines()
        if len(values) != 1:
            raise ValueError("旁路 Git 绑定缺失或重复: " + key)
        return values[0]

    project_path = config(root, "agent.projectRoot")
    if not Path(project_path).is_absolute():
        raise ValueError("旁路业务路径必须是本机绝对路径；使用 bind 恢复")
    project = Path(project_path).resolve()
    if root.is_relative_to(project) or project.is_relative_to(root):
        raise ValueError("协作与业务目录相同或嵌套")
    if not project.is_dir():
        raise ValueError("旁路业务目录不可达；使用 bind 显式恢复")
    if (project / ".agents/PROTOCOL.md").exists() or (project / ".agents/template-state.json").exists():
        raise ValueError("业务目录存在另一份模板任务板")
    common = []
    for repo in (root, project):
        if Path(git(repo, "rev-parse", "--show-toplevel")).resolve() != repo:
            raise ValueError("旁路绑定不是实际 Git 工作树根")
        pointer = config(repo, "agent.coordinationRoot")
        if not Path(pointer).is_absolute() or Path(pointer).resolve() != root:
            raise ValueError("旁路主协作目录绑定失效；使用 bind 显式恢复")
        common.append((repo / git(repo, "rev-parse", "--git-common-dir")).resolve())
    if common[0] == common[1]:
        raise ValueError("旁路需要两个独立 Git 仓库")
    git(project, "rev-parse", "--verify", "HEAD^{commit}")
    git(project, "cat-file", "-e", descriptor["project_base_commit"] + "^{commit}")
    if config(project, "agent.sidecarId") != descriptor["id"]:
        raise ValueError("旁路身份绑定失效；使用 bind 显式恢复")


def validate(root, maintenance=False):
    root = Path(root).resolve()
    check_sidecar(root)
    manifest_path = safe_path(root, ".agents/template_manifest.json")
    manifest = json.loads(readable_text(manifest_path))
    version = manifest.get("version")
    if manifest.get("format") != "project_templateA" or type(version) is not int or version not in (1, 2):
        raise ValueError("不支持的模板格式或版本")
    required = manifest.get("required")
    if not isinstance(required, list) or not required:
        raise ValueError("模板清单缺失")
    if version == 2 and not CORE_FILES.issubset(name for name in required if isinstance(name, str)):
        raise ValueError("清单缺少核心协议／工具: " + ", ".join(sorted(CORE_FILES - set(
            name for name in required if isinstance(name, str)))))
    seen = set()
    markdown = []
    for name in required:
        if not isinstance(name, str):
            raise ValueError("清单项必须是相对路径字符串")
        key = path_key(name)
        if key in seen:
            raise ValueError("非法或重复路径: " + name)
        seen.add(key)
        if key.startswith(DEVELOPMENT_PREFIXES):
            raise ValueError("开发资产不属于业务分发清单: " + name)
        if protected(name) and key not in {seed.casefold() for seed in SEEDS}:
            raise ValueError("工程运行记录不属于业务分发清单: " + name)
        path = safe_path(root, name)
        if not path.is_file():
            raise ValueError("缺少文件: " + name)
        text = readable_text(path)
        if version == 2 and path.suffix.lower() == ".py":
            ast.parse(text, filename=name)  # 只校验语法，绝不执行待检查代码。
        if path.suffix.lower() == ".md":
            markdown.append((path, text))
    if version == 2:
        # 业务README不属于模板清单；存在时仍检查编码和链接，缺失时不伪装为漏分发。
        readme = safe_path(root, "README.md")
        if "readme.md" not in seen and readme.is_file():
            markdown.append((readme, readable_text(readme)))
        for path, text in markdown:
            check_links(root, path, text)
        statuses = task_statuses(root)
        index = safe_path(root, ".agents/tasks/README.md")
        current = safe_path(root, "docs/CURRENT.md")
        if index.is_file():
            check_task_index(root, index, readable_text(index), statuses)
        if current.is_file():
            check_current(root, current, readable_text(current), statuses)
    if maintenance:
        # 显式维护模式，避免把业务项目同名目录或历史快照当成活跃任务板。
        check_maintenance_seeds(root)
        for name in ("README.md", "CURRENT.md", "COORDINATION.md"):
            path = safe_path(root, "docs/maintenance/" + name)
            check_links(root, path, readable_text(path))
        for directory in ("tasks", "runs", "history", "results", "reviews"):
            folder = safe_path(root, "docs/maintenance/" + directory)
            if folder.is_dir():
                for path in folder.rglob("*.md"):
                    safe_path(root, path.relative_to(root))
                    check_links(root, path, readable_text(path))
        maint_statuses = task_statuses(root, "docs/maintenance/tasks")
        maint_current = safe_path(root, "docs/maintenance/CURRENT.md")
        maint_prose = prose_only(readable_text(maint_current))
        linked_maint = set()
        for match in re.finditer(r"\]\(", maint_prose):
            target = urlsplit(destination(maint_prose, match.end()))
            if not (target.scheme or target.netloc) and target.path:
                linked_maint.add(safe_path(root, maint_current.parent / unquote(target.path)).resolve())
        missing_maint = sorted(task for task, status in maint_statuses.items()
                               if status in ACTIVE_STATUSES and task not in linked_maint)
        if missing_maint:
            names = "、".join(str(task.relative_to(root)) for task in missing_maint)
            raise ValueError(f"docs/maintenance/CURRENT.md: 活跃维护任务缺少入口 {names}")
    return len(required)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--maintenance", action="store_true", help="另检查母模板维护入口、记录链接和任务状态")
    args = parser.parse_args()
    try:
        count = validate(args.root, args.maintenance)
    except (OSError, ValueError, SyntaxError) as error:
        parser.exit(1, str(error) + "\n")
    print("TEMPLATE_OK files=" + str(count))


if __name__ == "__main__":
    main()

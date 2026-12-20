"""便携工具侧的文档整理。只改标准记录和可唯一定位的链接。"""
from datetime import datetime, timezone
import difflib
import json
import re
import uuid

from tools import check_template as check
from tools import template_manager as manager


def fix_links(root, path, text):
    # 只纠正向上层数。不会全盘查找同名文件、猜测远端或重写代码示例。
    def replace(match):
        target = match[1]
        original = path.parent / target
        if original.resolve().is_relative_to(root) and original.exists():
            return match[0]
        tail = re.sub(r"^(?:\.\./)+", "", target)
        if not tail or any(part in ("", ".", "..", ".git") for part in tail.split("/")):
            return match[0]
        options = []
        for level in range(len(path.parent.relative_to(root).parts) + 1):
            candidate = "../" * level + tail
            file = path.parent / candidate
            if file.resolve().is_relative_to(root) and file.is_file():
                options.append(candidate)
        return "](" + options[0] if len(options) == 1 else match[0]

    lines = text.splitlines(True)
    fence = None
    for i, line in enumerate(lines):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = None
        elif marker:
            fence = marker[1]
        elif not line.startswith(("    ", "\t")):
            # 行内代码只读，链接标题或正文也可能出现反引号。
            spans = re.split(r"(`+[^`]*`+)", line)
            if any("`" in part for part in spans[::2]):
                continue
            for n in range(0, len(spans), 2):
                spans[n] = re.sub(r"\]\(((?:\.\./)*[\w.-]+(?:/[\w.-]+)*)(?=[#?)])", replace, spans[n])
            lines[i] = "".join(spans)
    return "".join(lines)


def tables(root, path, text, statuses):
    """只重排两张同构标准表。保留原始行、表外说明以及滚出最近列表的索引。"""
    pattern = r"(?m)^## (活跃任务|最近完成)[ \t]*\n+(?P<head>\| *ID／文件 *\|.*\n\|[ :|-]+\n)(?P<rows>(?:\|.*(?:\n|$))*)"
    groups = list(re.finditer(pattern, text))
    if [m[1] for m in groups] != ["活跃任务", "最近完成"]:
        return text
    if groups[0]["head"] != groups[1]["head"] or any(text.count("## " + m[1] + "\n") != 1 for m in groups):
        return text
    columns = [cell.strip(" `") for cell in groups[0]["head"].splitlines()[0].strip("|").split("|")]
    if len(columns) < 2 or columns[1] != "标题":
        return text
    active, done, seen = [], [], set()
    notes = [[], []]
    for index, group in enumerate(groups):
        for row in group["rows"].splitlines():
            cells = re.split(r"(?<!\\)\|", row.strip().strip("|"))
            if len(cells) != len(columns):
                return text
            if cells[0].strip() in ("—", "-", "暂无", "无", ""):
                if all(x.strip() in ("", "-", "—") for x in cells[2:]):
                    if cells[1].strip() not in ("", "-", "—"):
                        notes[index].append(cells[1].strip())
                    continue
            task = check.linked_task(root, path, cells[0])
            status = statuses.get(task)
            if status not in check.ACTIVE_STATUSES | {"done"} or task in seen:
                return text
            seen.add(task)
            if "status" in columns:
                k = columns.index("status")
                if cells[k].strip(" `") != status:
                    cells[k] = f" {status} "
                    row = "|" + "|".join(cells) + "|"
            (done if status == "done" else active).append(row)

    if len(columns) == 2:
        for task, status in sorted(statuses.items()):
            if (status in check.ACTIVE_STATUSES and task not in seen and task.parent == path.parent
                    and re.fullmatch(r"[\w.-]+", task.stem)):
                title = check.readable_text(task).splitlines()[0].lstrip("# ").removeprefix(task.stem).strip()
                if title and not re.search(r"[\[\]|<>]", title):
                    active.append(f"| [{task.stem}]({task.name}) | {title} |")

    if "updated" in columns and len(done) > 10:
        column = columns.index("updated")
        done.sort(key=lambda row: re.split(r"(?<!\\)\|", row.strip().strip("|"))[column].strip(), reverse=True)
    for i in (1, 0):
        a, b = groups[i].span("rows")
        rows = "".join(row + "\n" for row in (active if i == 0 else done[:10]))
        if notes[i]:
            rows += "\n" + "\n".join(notes[i]) + "\n"
        text = text[:a] + rows + text[b:]
    if len(done) > 10:
        text = text.rstrip("\n") + "\n\n## 历史索引\n\n" + groups[1]["head"] + "\n".join(done[10:]) + "\n"
    return text


def current(root, path, text, statuses):
    # 整段移动，归档仍在当前文件，避免改写相对链接。无法辨认边界时留给人工。
    chunks = re.split(r"(?m)(^## [^\n]+\n)", text)
    headings = ["## 活跃与待办\n", "## 最近完成\n"]
    if any(chunks.count(h) != 1 for h in headings):
        return text
    slots = [chunks.index(h) + 1 for h in headings]
    entries = [[], []]
    style = set()
    keep = set()
    for slot in slots:
        body = chunks[slot]
        if not check.linked_task(root, path, body):
            keep.add(slot)
            continue
        blocks = re.split(r"(?m)(?=^(?:### |[-*+] \[|\[))", body)
        for block in blocks:
            if not block.strip():
                continue
            line = block.splitlines()[0]
            task = check.linked_task(root, path, line)
            status = statuses.get(task)
            if status not in check.ACTIVE_STATUSES | {"done"}:
                return text
            heading = line.startswith("### ")
            if not heading and any(s.strip() and not s.startswith("  ") for s in block.splitlines()[1:]):
                return text
            style.add(heading)
            entries[int(status == "done")].append(block.rstrip("\n"))
    if len(style) > 1:
        return text
    for slot, rows in zip(slots, (entries[0], entries[1][:3])):
        if slot in keep and chunks[slot].strip():
            if rows:
                return text
            continue
        chunks[slot] = "\n" + "\n\n".join(rows) + "\n\n"
    result = "".join(chunks)
    if len(entries[1]) > 3:
        result = result.rstrip("\n") + "\n\n## 历史摘要\n\n" + "\n\n".join(entries[1][3:]) + "\n"
    return result


def plan(root):
    check.check_sidecar(root)
    manifest = json.loads(check.readable_text(check.safe_path(root, ".agents/template_manifest.json")))
    if (manifest.get("version") != 2 or manifest.get("format") != "project_templateA"
            or not check.CORE_FILES.issubset(x for x in manifest["required"] if isinstance(x, str))):
        raise ValueError("仅支持第二版模板清单")
    # 任务头错误由 audit 报告。仅使用可明确解析的状态，未知状态的行不移动。
    statuses = check.task_statuses(root, errors=[])
    changes = {}
    for name, organize in (("docs/CURRENT.md", current), (".agents/tasks/README.md", tables)):
        path = check.safe_path(root, name)
        if not path.is_file() or path.resolve() != path:
            continue
        old = path.read_bytes()
        try:
            text = old.decode("utf-8")
            if text.startswith("\ufeff") or "\ufffd" in text:
                continue
            newline = "\r\n" if "\r\n" in text else "\n"
            if newline == "\r\n" and "\n" in text.replace(newline, ""):
                continue
            fixed = fix_links(root, path, text.replace(newline, "\n"))
            if not re.search(r"(?m)^ {0,3}(?:`{3,}|~{3,})", fixed):
                errors = []
                validate = check.check_current if organize == current else check.check_task_index
                validate(root, path, fixed, statuses, errors)
                if errors:
                    fixed = organize(root, path, fixed, statuses)
            new = fixed.replace("\n", newline).encode()
            if new != old:
                changes[path] = (old, new)
        except (ValueError, OSError, RuntimeError):
            continue
    return changes


def apply(root, changes):
    if (root / ".agents").resolve() != root / ".agents":
        raise ValueError("协作目录含链接")
    with manager.write_lock(root):
        if plan(root) != changes:
            raise ValueError("预览后工程内容改变，请重新预览")
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup = check.safe_path(root, manager.REPORTS) / f"repair-{stamp}-{uuid.uuid4().hex[:8]}"
        if backup.resolve() != backup:
            raise ValueError("备份路径含链接")
        backup.mkdir(parents=True)
        print("备份", backup)
        for path, (old, new) in changes.items():
            manager.atomic_write(backup / path.relative_to(root), old)
        written = []
        try:
            for path, (old, new) in changes.items():
                if path.resolve() != path or path.read_bytes() != old:
                    raise ValueError(f"文件已变化 {path}")
                manager.atomic_write(path, new)
                written.append(path)
        except Exception:
            for path in reversed(written):
                old, new = changes[path]
                if path.resolve() == path and path.read_bytes() == new:
                    manager.atomic_write(path, old)
            raise


def repair(root, write=False, maintenance=False):
    count, errors = check.audit(root, maintenance)
    if not errors:
        print(f"TEMPLATE_OK files={count}")
        return 0
    print("\n".join(errors))
    if maintenance or not count:
        print("请人工核对母模板或清单")
        return 1
    changes = plan(root)
    preview = {path: new.decode().replace("\r\n", "\n") for path, (_, new) in changes.items()}
    _, remaining = check.audit(root, overrides=preview)
    if set(remaining) - set(errors) or len(remaining) >= len(errors):
        print("无可安全应用的修复，请人工核对")
        return 1
    for path, (old, new) in changes.items():
        name = path.relative_to(root).as_posix()
        print("".join(difflib.unified_diff(old.decode().splitlines(True), new.decode().splitlines(True),
                                           "a/" + name, "b/" + name)))
    if write:
        apply(root, changes)
        count, remaining = check.audit(root)
    if remaining:
        print("需人工核对", *remaining, sep="\n")
        return 1
    print(f"TEMPLATE_OK files={count}" if write else "预览可修复全部已检出问题，未写入")
    return 0

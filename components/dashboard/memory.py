"""四层经验分离（系统环境／领域手册／单工程经验／模板反馈）只读聚合与本地检索。"""
from datetime import date
import hashlib
import os
from pathlib import Path
import re
import uuid

ENV_TEMPLATE = """# {title}

- kind: environment
- target: 待填写（本机 / WSL / SSH 主机别名 / 开发板）
- updated: {today}

> 只记录机器、系统、连接方式与本机工具链路径；禁止保存密码、私钥或 Token。跨机器通用的技术规律请写入 `config/playbooks/`。

## 连接与环境确认

- 连接方式：
- 环境确认命令：
- 系统与架构：

## 工具链与路径特征

- 待填写
"""

PLAYBOOK_TEMPLATE = """# {title}

- kind: playbook
- scope: {slug}
- updated: {today}

> 仅记录经历「失败尝试 → 排查定位 → 验证修复」的可跨项目复用经验；旧结论过时直接原地修订，不写入本机私有绝对路径或单工程特定资产名。

## 经验条目

- **症状**：
- **根因**：
- **已验证解法**：
- **验证证据**：
"""

PROBLEM_PLACEHOLDERS = {"", "无", "无。", "-", "none", "依赖、冲突、失败尝试；无则写无。"}
NOTE_PLACEHOLDERS = {"", "无", "无。", "-", "none", "模板备注／mechanisms 按需写", "模板备注／mechanisms 按需写。"}


def safe_slug(slug):
    if not isinstance(slug, str):
        raise ValueError("名称不能为空")
    slug = slug.strip().removesuffix(".md")
    if (not re.fullmatch(r"[A-Za-z0-9\u4e00-\u9fff][A-Za-z0-9._\u4e00-\u9fff-]{0,63}", slug)
            or slug.endswith(".")
            or re.fullmatch(r"(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?", slug, re.IGNORECASE)):
        raise ValueError("非法档案标识: " + slug)
    return slug


def _folder(config_dir, kind):
    if kind == "env":
        return Path(config_dir) / "environments"
    if kind == "playbook":
        return Path(config_dir) / "playbooks"
    raise ValueError("未知知识类型: " + str(kind))


def _unfenced(text):
    fence = None
    for line in text.splitlines():
        m = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if m and m[1][0] == fence[0] and len(m[1]) >= len(fence) and not m[2].strip():
                fence = None
            continue
        if m:
            fence = m[1]
            continue
        yield line


def _sections(text):
    lines = list(_unfenced(text))
    parts = re.split(r"(?m)^ {0,3}##+[ \t]+(.+?)[ \t]*$", "\n".join(lines))
    result = {}
    for title, body in zip(parts[1::2], parts[2::2]):
        result.setdefault(title.strip(), body.strip())
    return parts[0].strip(), result


def _clean_excerpt(text, limit=220):
    compact = " ".join(line.strip() for line in text.splitlines()
                       if line.strip() and not line.lstrip().startswith(">"))
    return (compact[:limit - 1] + "…") if len(compact) > limit else compact


def _parse_markdown_card(path, kind):
    text = path.read_text(encoding="utf-8-sig")
    head, secs = _sections(text)
    title_match = re.search(r"(?m)^# +(.+)", head)
    fields = {k.lower(): v.strip(" `") for k, v in
              re.findall(r"(?m)^[-*] +([\w-]+) *[:：] *(.*)$", head)}
    updated = fields.get("updated")
    if not updated:
        updated = date.fromtimestamp(path.stat().st_mtime).isoformat()
    prose = [line.strip() for line in head.splitlines()
             if line.strip() and not line.lstrip().startswith(("#", "-", "*", ">"))]
    first_body = next((v for v in secs.values() if v.strip()), "")
    summary = _clean_excerpt(" ".join(prose) or first_body, 160)
    return dict(
        kind=kind,
        slug=path.stem,
        title=title_match[1].strip() if title_match else path.stem,
        scope=fields.get("scope") or fields.get("target") or "",
        updated=updated,
        headings=list(secs.keys())[:8],
        summary=summary,
        file=str(path),
    )


def inside(root, path, errors=None):
    """目录和单文件都检查，避免链接把读取范围扩展到登记边界外。"""
    try:
        if path.resolve().is_relative_to(root.resolve()):
            return True
    except (OSError, RuntimeError):
        pass
    if errors is not None:
        errors.append(f"路径越界或不可解析 {path}")
    return False


def markdown(root, folder, errors, recursive=False):
    if not inside(root, folder, errors):
        return
    try:
        entries = sorted(folder.iterdir())
    except FileNotFoundError:
        return
    except OSError as exc:
        errors.append(str(exc))
        return
    for file in entries:
        if not inside(root, file, errors):
            continue
        if file.is_dir():
            # 不跟随目录链接或 Windows 联接点，防止递归环。
            if recursive and file.resolve() == folder.resolve() / file.name:
                yield from markdown(root, file, errors, True)
        elif file.suffix.lower() == ".md" and file.is_file():
            yield file


def list_notes(config_dir, kind="all", errors=None):
    config_dir = Path(config_dir)
    kinds = ("env", "playbook") if kind == "all" else (kind,)
    items = []
    for k in kinds:
        folder = _folder(config_dir, k)
        for file in markdown(config_dir, folder, errors if errors is not None else []):
            if file.stem.lower() == "readme" or file.name.endswith(".example.md"):
                continue
            try:
                items.append(_parse_markdown_card(file, k))
            except (OSError, UnicodeError) as exc:
                if errors is not None:
                    errors.append(f"{file} · {exc}")
    return items


def init_note(config_dir, kind, slug, title=None):
    config_dir = Path(config_dir).resolve()
    slug = safe_slug(slug)
    folder = _folder(config_dir, kind)
    if not inside(config_dir, folder):
        raise ValueError("档案目录越界")
    folder.mkdir(parents=True, exist_ok=True)
    target = (folder / (slug + ".md")).resolve()
    if not target.is_relative_to(folder.resolve()):
        raise ValueError("档案路径越界")
    if target.exists():
        raise ValueError("档案已存在，请直接编辑: " + str(target))
    today = date.today().isoformat()
    heading = (title or slug).strip()
    example = config_dir / ("environment.example.md" if kind == "env" else "playbook.example.md")
    if inside(config_dir, example) and example.is_file():
        content = (example.read_text(encoding="utf-8")
                   .replace("<标题>", heading)
                   .replace("YYYY-MM-DD", today))
        if kind == "playbook":
            content = content.replace("技术栈或领域标识（如 blender-mmd / python-cli / embedded-linux / rust）", slug)
    else:
        template = ENV_TEMPLATE if kind == "env" else PLAYBOOK_TEMPLATE
        content = template.format(title=heading, slug=slug, today=today)
    with target.open("xb") as stream:
        stream.write(content.replace("\r\n", "\n").encode("utf-8"))
    return target


def collect_project_signals(project_root, project_name, is_maintenance=False):
    """只读提取单个工程中的正式反馈、任务踩坑／模板备注与单工程经验索引。"""
    root = Path(project_root).resolve()
    feedbacks, signals, errors = [], [], []
    lessons = None
    feedback_dir = root / ".agents/feedback"
    for file in markdown(root, feedback_dir, errors, True):
        if file.stem.lower() == "readme" or file.stem.lower().startswith("template"):
            continue
        try:
            text = file.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            errors.append(f"{file} · {exc}")
            continue
        head, secs = _sections(text)
        title_m = re.search(r"(?m)^# +(.+)", head)
        fields = {k.lower(): v.strip(" `") for k, v in
                  re.findall(r"(?m)^[-*] +([\w-]+) *[:：] *(.*)$", head)}
        problem = _clean_excerpt(secs.get("问题", "") or head, 220)
        suggestion = _clean_excerpt(secs.get("建议", ""), 220)
        feedbacks.append(dict(
            project=project_name,
            title=title_m[1].strip() if title_m else file.stem,
            author=fields.get("author", file.parent.name if file.parent != feedback_dir else ""),
            date=fields.get("date", ""),
            problem=problem,
            suggestion=suggestion,
            file=str(file),
        ))
    tasks_dir = root / ("docs/maintenance/tasks" if is_maintenance else ".agents/tasks")
    for file in markdown(root, tasks_dir, errors, False):
        if file.stem.lower() == "readme" or file.stem.lower().startswith("template"):
            continue
        try:
            text = file.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            errors.append(f"{file} · {exc}")
            continue
        head, secs = _sections(text)
        fields = {k.lower(): v.strip(" `") for k, v in
                  re.findall(r"(?m)^[-*] +([\w-]+) *[:：] *(.*)$", head)}
        updated = fields.get("updated", "")
        problems = secs.get("Problems", "").strip()
        if problems and problems not in PROBLEM_PLACEHOLDERS:
            signals.append(dict(
                project=project_name,
                task=file.stem,
                kind="problem",
                updated=updated,
                summary=_clean_excerpt(problems, 220),
                file=str(file),
            ))
        for note_m in re.finditer(r"(?m)^(?:[-*]\s*)?模板备注\s*[:：]\s*(.+)$", "\n".join(_unfenced(text))):
            note = note_m[1].strip()
            if note not in NOTE_PLACEHOLDERS:
                signals.append(dict(
                    project=project_name,
                    task=file.stem,
                    kind="template_note",
                    updated=updated,
                    summary=_clean_excerpt(note, 220),
                    file=str(file),
                ))
    lessons_file = root / "docs/lessons.md"
    if inside(root, lessons_file, errors) and lessons_file.is_file():
        try:
            card = _parse_markdown_card(lessons_file, "lessons")
            card["project"] = project_name
            lessons = card
        except (OSError, UnicodeError) as exc:
            errors.append(f"{lessons_file} · {exc}")
    return dict(feedbacks=feedbacks, signals=signals, lessons=lessons, errors=errors)


def hub_snapshot(config_dir, projects):
    """汇总看板『经验与反馈』所需数据；对各工程完全只读。"""
    errors, failed, partial = [], 0, 0
    environments = list_notes(config_dir, "env", errors)
    playbooks = list_notes(config_dir, "playbook", errors)
    feedbacks, signals, lessons = [], [], []
    for p in projects:
        root = Path(p.get("path", ""))
        if not p.get("path") or not inside(root, root / ".agents") or not (root / ".agents").is_dir():
            failed += 1
            errors.append(f"{p['name']} · 协作目录不可用 {root}")
            continue
        collected = collect_project_signals(p["path"], p["name"], bool(p.get("maintenance")))
        issues = list(dict.fromkeys(p.get("errors", []) + collected["errors"]))
        if issues:
            partial += 1
            errors.extend(f"{p['name']} · {issue}" for issue in issues)
        feedbacks.extend(collected["feedbacks"])
        signals.extend(collected["signals"])
        if collected["lessons"]:
            lessons.append(collected["lessons"])
    return dict(
        failed=failed, partial=partial, errors=errors,
        environments=environments,
        playbooks=playbooks,
        lessons=lessons,
        feedbacks=feedbacks,
        signals=signals,
    )


def search_memory(config_dir, projects, query, kind="all"):
    tokens = [t.lower() for t in (query or "").split() if t.strip()]
    if not tokens:
        raise ValueError("搜索关键词不能为空")
    allowed = {"env", "playbook", "lessons", "feedback"} if kind == "all" else {kind}
    candidates = []
    if "env" in allowed:
        for item in list_notes(config_dir, "env"):
            candidates.append(("env", "本机系统环境", item["title"], Path(item["file"])))
    if "playbook" in allowed:
        for item in list_notes(config_dir, "playbook"):
            candidates.append(("playbook", "跨工程领域手册", item["title"], Path(item["file"])))
    for p in projects:
        root = Path(p.get("path", ""))
        if not p.get("path") or not root.is_dir():
            continue
        if "lessons" in allowed:
            lf = root / "docs/lessons.md"
            if inside(root, lf) and lf.is_file():
                candidates.append(("lessons", p["name"], "docs/lessons.md", lf))
        if "feedback" in allowed:
            fb_dir = root / ".agents/feedback"
            if inside(root, fb_dir) and fb_dir.is_dir():
                for f in markdown(root, fb_dir, [], True):
                    if f.stem.lower() != "readme" and not f.stem.lower().startswith("template"):
                        candidates.append(("feedback", p["name"], f.name, f))
    matches = []
    for layer, source, title, path in candidates:
        try:
            raw = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            continue
        lower = (title + "\n" + raw).lower()
        if not all(tok in lower for tok in tokens):
            continue
        hit_lines = [line.strip() for line in raw.splitlines()
                     if line.strip() and any(tok in line.lower() for tok in tokens)]
        # 优先返回多词同时命中的正文，避免标题和 scope 占满摘要。
        hit_lines.sort(key=lambda line: (line.startswith(("#", "- scope:", "- target:")),
                                         -sum(tok in line.lower() for tok in tokens)))
        snippet = _clean_excerpt(" / ".join(hit_lines[:2]) or raw, 200)
        matches.append(dict(layer=layer, source=source, title=title, snippet=snippet, file=str(path)))
    return matches


def fingerprint(path):
    # 换行符差异不影响跨平台复用，手册内容改变则要求重新核验。
    text = path.read_text(encoding="utf-8-sig")
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def recall(config_dir, root, query, environment=False):
    """只读当前工程及共享手册，不加载项目登记表或其他工程。"""
    local = [dict(name=root.name, path=str(root))]
    if environment:
        return search_memory(config_dir, [], query, "env")[:3]
    hits = search_memory(config_dir, local, query, "lessons")
    for hit in search_memory(config_dir, [], query, "playbook")[:3 - len(hits)]:
        path = Path(hit["file"])
        hit["key"] = f"{path.stem}@{fingerprint(path)}"
        hits.append(hit)
    return hits


def verify_reuse(config_dir, key, source, origin, root, task):
    """核对两份任务证据的一致性，不执行经验文本中的命令。"""
    slug, _, revision = key.partition("@")
    note = config_dir / "playbooks" / (safe_slug(slug) + ".md")
    if not inside(config_dir, note) or not note.is_file() or fingerprint(note) != revision:
        raise ValueError("手册不存在或版本已变，请重新检索和复验")
    source, root = source.resolve(), root.resolve()
    if source == root or source.samefile(root):
        raise ValueError("需要不同的来源与目标工程")
    evidence = []
    for project, ident, action in ((source, origin, "沉淀"), (root, task, "复用")):
        folder = project / ".agents/tasks"
        if inside(project, project / "docs/maintenance/COORDINATION.md") and (
                project / "docs/maintenance/COORDINATION.md").is_file():
            folder = project / "docs/maintenance/tasks"
        path = folder / (safe_slug(ident) + ".md")
        if not inside(project, path) or not path.is_file():
            raise ValueError(f"任务不可用 {path}")
        _, sections = _sections(path.read_text(encoding="utf-8-sig"))
        prefix = f"- 经验{action}: {key} | "
        rows = [s[len(prefix):] for s in sections.get("Verification", "").splitlines()
                if s.startswith(prefix)]
        if len(rows) != 1 or not rows[0].startswith("pass | ") or rows[0][7:].strip() in ("", "无", "-"):
            raise ValueError(f"{path} 需要唯一通过的经验{action}记录及验证证据")
        evidence.append((path, rows[0][7:].strip()))
    if evidence[0][0].samefile(evidence[1][0]):
        raise ValueError("来源与目标不能共用同一份任务记录")
    return evidence


def build_digest(config_dir, projects, include_maintenance=False, write=True):
    config_dir = Path(config_dir).resolve()
    targets = [p for p in projects if include_maintenance or not p.get("maintenance")]
    hub = hub_snapshot(config_dir, targets)
    complete = len(targets) - hub["partial"] - hub["failed"]
    blocked = [dict(project=p["name"], id=t["id"], title=t["title"], blocker=t["blocker"], file=t["file"])
               for p in targets for t in p.get("tasks", []) if t.get("status") == "blocked"]
    lines = [
        "# 跨工程反馈与分层经验聚合摘要",
        "",
        f"- 生成日期：{date.today().isoformat()}",
        f"- 登记 {len(targets)}，完整 {complete}，部分 {hub['partial']}，失败 {hub['failed']}（正式反馈 {len(hub['feedbacks'])} 条，任务问题／备注 {len(hub['signals'])} 条，当前阻塞 {len(blocked)} 条）",
        f"- 本地分层档案：系统环境 {len(hub['environments'])} 份，领域手册 {len(hub['playbooks'])} 份，单工程 lessons {len(hub['lessons'])} 份",
        "",
        *(f"- 读取警告 {issue}" for issue in hub["errors"]),
        "",
        "## 1. 正式模板反馈（.agents/feedback）",
        "",
    ]
    if hub["feedbacks"]:
        for fb in hub["feedbacks"]:
            meta = " · ".join(x for x in (fb["project"], fb["author"], fb["date"]) if x)
            lines.append(f"### [{fb['project']}] {fb['title']}")
            lines.append(f"- 来源：{meta}（`{fb['file']}`）")
            if fb["problem"]:
                lines.append(f"- 问题：{fb['problem']}")
            if fb["suggestion"]:
                lines.append(f"- 建议：{fb['suggestion']}")
            lines.append("")
    else:
        lines.extend(["暂无跨工程正式反馈文件。", ""])

    lines.extend(["## 2. 任务踩坑、模板备注与活跃阻塞", ""])
    if hub["signals"] or blocked:
        for b in blocked:
            lines.append(f"- **[阻塞 · {b['project']} · {b['id']}]** {b['title']}：{b['blocker']}（`{b['file']}`）")
        for sig in hub["signals"]:
            tag = "模板备注" if sig["kind"] == "template_note" else "Problems"
            lines.append(f"- **[{tag} · {sig['project']} · {sig['task']}]** {sig['summary']}（`{sig['file']}`）")
        lines.append("")
    else:
        lines.extend(["暂无非空任务 Problems、模板备注或活跃阻塞。", ""])

    lines.extend(["## 3. 已沉淀的分层档案索引", ""])
    lines.append(f"- **系统与环境档案（`config/environments/`）**：" +
                 ("、".join(f"`{e['slug']}`（{e['title']}）" for e in hub["environments"]) or "暂无"))
    lines.append(f"- **跨工程领域手册（`config/playbooks/`）**：" +
                 ("、".join(f"`{p['slug']}`（{p['title']}）" for p in hub["playbooks"]) or "暂无"))
    lines.append(f"- **单工程经验（各工程 `docs/lessons.md`）**：" +
                 ("、".join(f"{l['project']}（`{l['file']}`）" for l in hub["lessons"]) or "暂无"))
    lines.extend([
        "",
        "## 4. 母模板 AI 归纳与自进化审阅提示词",
        "",
        "```text",
        "请只读审阅 config/feedback-digest.md 中的跨工程反馈与踩坑摘要，按四层边界分流建议：",
        "1. 属于本机／远端机器、SSH/WSL、路径与终端编码的事实 -> 建议更新 config/environments/<env>.md（不含凭据）；",
        "2. 属于特定技术栈（如 Blender/Rust/嵌入式）且已验证的踩坑规律 -> 建议合并修订 config/playbooks/<domain>.md；",
        "3. 仅属于单个业务工程的特殊约定 -> 建议保留在该业务工程 docs/lessons.md，不上升为通用规则；",
        "4. 跨多个工程重复出现的通用协作协议摩擦 -> 提议 1~2 个 docs/maintenance/tasks/ 下的 todo 候选任务。",
        "注意遵守规则预算守恒：优先下沉为 check_template.py 自动校验，保持 AGENTS.md <= 15 行，不直接修改未授权文件。",
        "```",
        "",
    ])
    content = "\n".join(lines)
    digest_path = config_dir / "feedback-digest.md"
    if write:
        config_dir.mkdir(parents=True, exist_ok=True)
        tmp = config_dir / f".feedback-digest.{uuid.uuid4().hex}.tmp"
        try:
            tmp.write_bytes(content.encode("utf-8"))
            os.replace(tmp, digest_path)
        finally:
            tmp.unlink(missing_ok=True)
    return dict(
        path=str(digest_path),
        content=content,
        projects=complete, partial=hub["partial"], failed=hub["failed"],
        feedbacks=len(hub["feedbacks"]),
        signals=len(hub["signals"]),
        blocked=len(blocked),
        environments=len(hub["environments"]),
        playbooks=len(hub["playbooks"]),
        lessons=len(hub["lessons"]),
    )

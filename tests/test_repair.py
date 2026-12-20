"""使用临时分发副本验证只读诊断和修复边界。"""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from cli import repair
from tools import check_template as check

HOME = Path(__file__).resolve().parents[1]


class RepairTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "project"
        for name in json.loads((HOME / ".agents/template_manifest.json").read_bytes())["required"]:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(HOME / name, path)
        self.index = self.root / ".agents/tasks/README.md"
        self.current = self.root / "docs/CURRENT.md"
        self.reports = self.root / ".agents/template-updates"
        self.header = "| ID／文件 | 标题 |\n| --- | --- |\n"

    def task(self, name, status="done", extra=""):
        (self.index.parent / (name + ".md")).write_bytes(
            f"# {name} 标题\n- status: {status}\n{extra}".encode())

    def cli(self, *args, code=0, root=None):
        result = subprocess.run([sys.executable, "-X", "utf8", str(HOME / "cli/mulagent_template.py"),
                                 *args, "--root", str(root or self.root)], capture_output=True, encoding="utf8")
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, code, output)
        return output

    def test_all_diagnostics(self):
        self.task("A", "todo", "- parent: MISSING\n")
        self.task("B", "blocked", "- progress_schema: 1\n- priority: P9\n- updated: invalid\n")
        self.current.write_bytes(b"[x](bad-one) [y](bad-two)")
        (self.root / ".agents/guides/git.md").unlink()
        output = self.cli("check", code=1)
        for problem in ("MISSING", "非法 priority", "updated 应为", "bad-one", "bad-two",
                        "缺少文件", "活跃任务缺少索引"):
            self.assertIn(problem, output)

    def test_preview_backup_and_repeat(self):
        self.task("A", "review")
        self.task("B")
        text = "## 活跃任务\n" + self.header + "| — | 待验证 |\n| [B](B.md) | 旧任务 |\n\n## 最近完成\n" + self.header
        self.index.write_bytes(text.replace("\n", "\r\n").encode())
        (self.root / "test.py").write_bytes(b"ok")
        self.current.write_bytes(b"[a](../../test.py) `[b](../../test.py)`\n~~~\n[c](../../test.py)\n~~~\n")
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.assertIn("+++ b/docs/CURRENT.md", self.cli("repair", "--preview"))
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        self.assertIn("TEMPLATE_OK", self.cli("repair", "--apply"))
        self.assertIn(b"[a](../test.py)", self.current.read_bytes())
        self.assertEqual(self.current.read_bytes().count(b"../../test.py"), 2)
        self.assertIn("待验证", self.index.read_text(encoding="utf8"))
        self.assertIn(b"\r\n", self.index.read_bytes())
        backup = next(self.reports.iterdir())
        self.assertEqual((backup / "docs/CURRENT.md").read_bytes(), before[self.current])
        self.cli("repair", "--apply")
        self.assertEqual(list(self.reports.iterdir()), [backup])

    def test_archive_keeps_each_summary(self):
        self.index.write_bytes(("## 活跃任务\n" + self.header + "\n## 最近完成\n" + self.header +
            "".join(f"| [T{i}](T{i}.md) | 任务 |\n" for i in range(12))).encode())
        for i in range(12):
            self.task("T" + str(i))
        self.current.write_bytes(("## 活跃与待办\n\n## 最近完成\n" +
            "".join(f"### [T{i}](../.agents/tasks/T{i}.md)\n摘要 {i}\n" for i in range(5))).encode())
        self.cli("repair", "--apply")
        self.assertIn("## 历史索引", self.index.read_text(encoding="utf8"))
        text = self.current.read_text(encoding="utf8")
        self.assertIn("## 历史摘要", text)
        self.assertEqual(text.count("摘要 "), 5)
        self.assertEqual(check.validate(self.root), 35)

    def test_review_only_and_ambiguous(self):
        self.task("A", "done", "- parent: NO_TASK\n")
        (self.root / "README.md").write_bytes(b"[external](../repo/manual.md)")
        for directory in (self.root, self.root / "docs"):
            (directory / "x").write_bytes(b"ok")
        self.current.write_bytes(b"[x](../../x)")
        out = self.cli("repair", "--apply", code=1)
        for token in ("NO_TASK", "../repo/manual.md", "../../x"):
            self.assertIn(token, out)
        self.assertFalse(self.reports.exists())

    def test_changed_after_preview_and_rollback(self):
        self.task("T", "review")
        self.current.write_bytes(b"[a](../../AGENTS.md)")
        changes = repair.plan(self.root)
        self.assertEqual(len(changes), 2)
        self.current.write_bytes(b"other")
        with self.assertRaises(ValueError):
            repair.apply(self.root, changes)
        self.assertEqual(self.current.read_bytes(), b"other")
        self.current.write_bytes(changes[self.current][0])
        real = repair.manager.atomic_write

        def fail(path, data):
            if path == self.index:
                raise OSError("模拟写入失败")
            real(path, data)

        with patch.object(repair.manager, "atomic_write", fail), redirect_stdout(StringIO()), self.assertRaises(OSError):
            repair.apply(self.root, changes)
        self.assertEqual(self.current.read_bytes(), changes[self.current][0])

    def test_nested_batch(self):
        (self.root / ".agents/template-state.json").write_bytes(b"{}")
        other = self.root.parent / "nested/second"
        shutil.copytree(self.root, other)
        (other / "README.md").write_bytes(b"[broken](missing)")
        result = self.cli("check", "--all", code=1, root=self.root.parent)
        self.assertIn("已检查 2，失败 1", result)
        self.assertIn("missing", result)

    def test_partial_repair_does_not_invent_parents_or_remotes(self):
        self.task("A", "done", "- parent: missing\n")
        readme = self.root / "README.md"
        readme.write_bytes(b"[external](../other/manual.md)")
        self.current.write_bytes(b"[local](../../AGENTS.md)")
        output = self.cli("repair", "--apply", code=1)
        self.assertIn("需人工核对", output)
        self.assertIn("缺少父任务", output)
        self.assertIn("../other/manual.md", output)
        self.assertEqual(readme.read_bytes(), b"[external](../other/manual.md)")
        self.assertEqual(self.current.read_bytes(), b"[local](../AGENTS.md)")

    def test_malformed_state_and_multiple_missing_files(self):
        (self.root / ".agents/template-state.json").write_bytes(b"[]")
        self.current.unlink()
        self.index.unlink()
        out = self.cli("check", code=1)
        self.assertIn("JSON 对象", out)
        self.assertIn("docs/CURRENT.md", out)
        self.assertIn(".agents/tasks/README.md", out)
        self.assertNotIn("Traceback", out)

    def test_misplaced_status_and_placeholder(self):
        self.task("H", "review")
        self.task("D")
        header = "| ID／文件 | 标题 | status |\n| --- | --- | --- |\n"
        self.index.write_bytes(("## 活跃任务\n" + header + "| [D](D.md) | 标题 | todo |\n"
                                "| — | 文字 | — |\n## 最近完成\n" + header +
                                "| [H](H.md) | 标题 | review |\n").encode())
        self.cli("repair", "--apply")
        before, after = self.index.read_text(encoding="utf8").split("## 最近完成")
        self.assertIn("H.md", before)
        self.assertIn("文字", before)
        self.assertIn("done", after)

    def test_linked_backup_is_rejected(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        try:
            self.reports.symlink_to(outside, target_is_directory=True)
        except OSError as exc:
            self.skipTest(str(exc))
        self.current.write_bytes(b"[x](../../AGENTS.md)")
        self.cli("repair", "--apply", code=1)
        self.assertEqual(self.current.read_bytes(), b"[x](../../AGENTS.md)")
        self.assertEqual(list(outside.iterdir()), [])

"""验证两种分发模板及旧任务兼容性。"""
from pathlib import Path
import tempfile
import unittest
from tools.check_template import task_statuses


class ProgressTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.folder = self.root / ".agents/tasks"
        self.folder.mkdir(parents=True)
        self.file = self.folder / "T1.md"

    def test_templates(self):
        for name in ("TEMPLATE.md", "TEMPLATE-lite.md"):
            template = Path(__file__).resolve().parents[1] / ".agents/tasks" / name
            text = template.read_text(encoding="utf8")
            self.assertIn("- progress_schema: 1", text)
            text = text.replace("<模块名>", "测试").replace("<agent-id>", "agent")
            text = text.replace("<当前进展或下一步>", "待测试").replace("YYYY-MM-DD", "2026-12-19")
            self.file.write_text(text, encoding="utf8")
            self.assertEqual(task_statuses(self.root)[self.file], "todo")
            for old, new in (("P2", "P9"), ("status: todo", "status: blocked"),
                             ("2026-12-19", "2026-02-30"), ("parent: 无", "parent: T1"),
                             ("module: 测试", "module: "), ("summary:", "missing:")):
                self.file.write_text(text.replace(old, new), encoding="utf8")
                with self.assertRaises(ValueError, msg=old):
                    task_statuses(self.root)

    def test_legacy(self):
        self.file.write_text("- status: done", encoding="utf8")
        self.assertEqual(task_statuses(self.root)[self.file], "done")

    def test_parent_cycle_missing_and_subdir_are_rejected(self):
        template = (Path(__file__).resolve().parents[1] / ".agents/tasks/TEMPLATE-lite.md").read_text(encoding="utf8")
        base = (template.replace("<模块名>", "测试").replace("<agent-id>", "agent")
                .replace("<当前进展或下一步>", "待测试").replace("YYYY-MM-DD", "2026-12-20"))
        t2 = self.folder / "T2.md"
        self.file.write_text(base.replace("parent: 无", "parent: MISSING"), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "缺少父任务 MISSING"):
            task_statuses(self.root)
        self.file.write_text(base.replace("parent: 无", "parent: [T2](T2.md)"), encoding="utf8")
        t2.write_text(base, encoding="utf8")
        self.assertEqual(len(task_statuses(self.root)), 2)
        t2.write_text(base.replace("parent: 无", "parent: T1"), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "父任务循环"):
            task_statuses(self.root)
        t2.unlink()
        self.file.write_text(base, encoding="utf8")
        nested = self.folder / "sub/T3.md"
        nested.parent.mkdir()
        nested.write_text(base, encoding="utf8")
        with self.assertRaisesRegex(ValueError, "必须直接放在任务目录下"):
            task_statuses(self.root)

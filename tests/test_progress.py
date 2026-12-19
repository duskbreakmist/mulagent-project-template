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

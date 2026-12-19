from contextlib import redirect_stdout
from io import StringIO
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from components.dashboard import memory, server


class DashboardTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.tasks = self.root / ".agents/tasks"
        self.tasks.mkdir(parents=True)
        config = self.root / "projects.json"
        mock = patch.object(server, "CONFIG", config)
        mock.start()
        self.addCleanup(mock.stop)
        config.write_bytes(server.encode({"projects": [{"name": "A", "path": str(self.root)}]}))

    def task(self, name, status, parent="无"):
        (self.tasks / (name + ".md")).write_text(
            f"# {name} 测试\n- status: {status}\n- parent: {parent}\n## Scope\n- status: done",
            encoding="utf-8-sig")

    def first(self):
        return server.snapshot()["projects"][0]

    def test_leaf(self):
        for row in [("README", "todo"), ("TEMPLATE-lite", "todo"), ("A", "in_progress"),
                    ("B", "done", "A"), ("C", "blocked", "[A](A.md)"), ("D", "cancelled")]:
            self.task(*row)
        p = self.first()
        self.assertEqual((len(p["tasks"]), p["total"], p["done"]), (4, 2, 1))
        self.assertEqual(p["modules"][0]["progress"], 50)
        self.task("C", "done", "A")
        self.assertEqual(self.first()["done"], 2)

    def test_same_module(self):
        server.change(dict(action="edit", name="导出", progress=30, summary="估算",
                           priority="P1", index=0, version=server.snapshot()["version"]))
        self.task("A", "done")
        self.task("B", "blocked")
        for key in ["A", "B"]:
            path = self.tasks / (key + ".md")
            header = "- module: 导出\n- updated: 2026-12-19\n- summary: 样例已生成\n"
            path.write_text(path.read_text(encoding="utf-8-sig").replace("## Scope", header + "## Scope"), encoding="utf8")
        modules = self.first()["modules"]
        self.assertEqual(len(modules), 1)
        self.assertEqual(modules[0]["progress"], 30)
        self.assertEqual(modules[0]["stats"]["progress"], 50)
        self.assertEqual(modules[0]["stats"]["summary"], "样例已生成")

    def test_dashboard_reuses_own_listener(self):
        with server.LocalServer(("127.0.0.1", 0), server.Handler) as listener:
            thread = threading.Thread(target=listener.serve_forever, daemon=True)
            thread.start()
            try:
                with patch.object(server.webbrowser, "open") as launch:
                    # Windows CI 的日志编码可能是 CP1252，直接检查 Unicode 输出。
                    url = f"http://127.0.0.1:{listener.server_port}"
                    with redirect_stdout(StringIO()) as output:
                        server.serve(listener.server_port, True)
                    self.assertIn(url, output.getvalue())
                    launch.assert_called_once_with(url)
            finally:
                listener.shutdown()
                thread.join()

    def test_cycle(self):
        self.task("A", "todo", "B")
        self.task("B", "blocked", "A")
        self.assertTrue(self.first()["errors"])

    def test_conflict(self):
        body = dict(action="edit", name="模型", progress=70, summary="测试",
                    priority="P0", index=0, version=server.snapshot()["version"])
        server.change(body)
        self.assertEqual(self.first()["modules"][0]["progress"], 70)
        with self.assertRaises(ValueError):
            server.change(body)

    def test_external(self):
        progress = self.root / ".agents/progress.json"
        progress.write_bytes(server.encode(dict(modules=[dict(name="X", progress=15)])))
        self.assertTrue(self.first()["external"])
        with self.assertRaises(ValueError):
            server.change(dict(action="edit", index=0, version=server.snapshot()["version"]))
        progress.write_text("{")
        self.assertTrue(self.first()["errors"])

    def test_register(self):
        other = self.root / "other"
        (other / ".agents").mkdir(parents=True)
        server.change(dict(action="add", name="B", path=str(other), version=server.snapshot()["version"]))
        self.assertEqual(len(server.snapshot()["projects"]), 2)
        server.change(dict(action="remove", index=1, version=server.snapshot()["version"]))
        self.assertTrue((other / ".agents").exists())
        self.assertEqual(len(server.snapshot()["projects"]), 1)

    def test_four_layer_memory_and_digest(self):
        cfg = server.CONFIG.parent
        for bad in ("../escape", "a/b", "CON", ""):
            with self.assertRaises(ValueError):
                memory.init_note(cfg, "env", bad)
        env_path = memory.init_note(cfg, "env", "ssh-board", "嵌入式板卡环境")
        play_path = memory.init_note(cfg, "playbook", "blender-mmd", "Blender MMD 踩坑")
        self.assertEqual(env_path.parent.name, "environments")
        self.assertEqual(play_path.parent.name, "playbooks")
        with self.assertRaises(ValueError):
            memory.init_note(cfg, "env", "ssh-board")
        play_path.write_text(play_path.read_text(encoding="utf-8") + "\n校正 T-pose 后再叠加手势关键帧。\n",
                             encoding="utf-8")
        fb_dir = self.root / ".agents/feedback"
        fb_dir.mkdir(parents=True)
        (fb_dir / "README.md").write_text("# 说明\n", encoding="utf-8")
        (fb_dir / "TEMPLATE.md").write_text("# 模板\n", encoding="utf-8")
        fb = fb_dir / "agent-1/2026-12-20-flow.md"
        fb.parent.mkdir(parents=True)
        fb.write_text("# 减少重复读取\n- author: agent-1\n- date: 2026-12-20\n## 问题\n启动读取过多\n## 建议\n按需加载\n",
                      encoding="utf-8")
        (self.tasks / "T1.md").write_text(
            "# T1 渲染修复\n- status: done\n- updated: 2026-12-20\n## Problems\nCP1252 输出报错\n## Remaining\n- 模板备注: 建议检查器提示编码\n",
            encoding="utf-8")
        (self.tasks / "T2.md").write_text(
            "# T2 常规任务\n- status: done\n## Problems\n依赖、冲突、失败尝试；无则写无。\n## Remaining\n模板备注／mechanisms 按需写\n",
            encoding="utf-8")
        lessons = self.root / "docs/lessons.md"
        lessons.parent.mkdir(parents=True)
        lessons.write_text("# 单工程经验\n\n## 角色骨骼命名\n\n双人镜头需固定主骨骼前缀。\n", encoding="utf-8")

        snap = server.snapshot()
        hub = snap["hub"]
        self.assertEqual(len(hub["environments"]), 1)
        self.assertEqual(len(hub["playbooks"]), 1)
        self.assertEqual(len(hub["lessons"]), 1)
        self.assertEqual(len(hub["feedbacks"]), 1)
        self.assertEqual({s["kind"] for s in hub["signals"]}, {"problem", "template_note"})

        self.assertEqual(len(memory.search_memory(cfg, snap["projects"], "T-pose", "playbook")), 1)
        self.assertEqual(len(memory.search_memory(cfg, snap["projects"], "T-pose", "env")), 0)
        self.assertEqual(len(memory.search_memory(cfg, snap["projects"], "主骨骼", "lessons")), 1)
        self.assertEqual(len(memory.search_memory(cfg, snap["projects"], "按需加载", "feedback")), 1)

        report = memory.build_digest(cfg, snap["projects"])
        self.assertTrue(Path(report["path"]).is_file())
        self.assertIn("减少重复读取", report["content"])
        self.assertIn("CP1252 输出报错", report["content"])
        self.assertIn("建议检查器提示编码", report["content"])
        self.assertNotIn("依赖、冲突、失败尝试", report["content"])

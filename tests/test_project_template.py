"""验证多文件模板独立复制、只读检查及错误检测，不依赖原工程运行时。"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT


class ProjectTemplateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "new-project"
        # 只复制分发集，避免worktree／维护记录混入副本验收并拖慢用例。
        required = json.loads((SOURCE / ".agents/template_manifest.json").read_text(encoding="utf-8"))["required"]
        for name in required:
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE / name, target)

    def tearDown(self):
        self.temp.cleanup()

    def run_check(self, *extra):
        # 从新目录运行已复制的脚本，检查它没有引用原工程。
        return subprocess.run(
            [sys.executable, "-X", "utf8", "tools/check_template.py", "--root", ".", *extra],
            cwd=self.root, capture_output=True)

    def digest(self):
        return {str(path.relative_to(self.root)): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in self.root.rglob("*") if path.is_file()}

    def rewrite_manifest(self, transform):
        path = self.root / ".agents/template_manifest.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        transform(data)
        path.write_text(json.dumps(data), encoding="utf-8")

    def maintenance_fixture(self):
        base = self.root / "docs/maintenance"
        base.mkdir(exist_ok=True)
        for name in ("README.md", "CURRENT.md", "COORDINATION.md"):
            (base / name).write_text("# 维护入口\n", encoding="utf-8")
        fixture = "tests/fixtures/template-seeds.json"
        (self.root / fixture).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE / fixture, self.root / fixture)
        return base

    def test_copied_package_runs_independently_and_check_is_read_only(self):
        before = self.digest()
        for _ in range(2):
            result = self.run_check()
            self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(before, self.digest())
        self.assertFalse((self.root / ".git").exists())
        self.assertFalse((self.root / ".agents/.bootstrap-v1").exists())

    def test_missing_required_protocol_or_mode_files_reported_without_repair(self):
        for name in (".agents/PROTOCOL.md", ".agents/guides/modes.md",
                     ".agents/coordination.md", ".agents/guides/coordination.md",
                     ".agents/guides/tools.md", ".agents/feedback/README.md",
                     ".agents/feedback/TEMPLATE.md", ".agents/tasks/TEMPLATE-lite.md",
                     ".agents/guides/records.md", "docs/history/README.md",
                     "results/README.md", "docs/template-usage.md",
                     "tools/template_manager.py"):
            with self.subTest(name=name):
                path = self.root / name
                path.unlink()
                before = self.digest()
                self.assertEqual(1, self.run_check().returncode)
                self.assertEqual(before, self.digest())
                self.assertFalse(path.exists())
                # 下一种漏复制情形独立验证；只恢复本测试临时副本。
                shutil.copyfile(SOURCE / name, path)

    def test_business_readme_is_optional_but_checked_when_present(self):
        self.assertFalse((self.root / "README.md").exists())
        self.assertEqual(0, self.run_check().returncode)
        path = self.root / "README.md"
        path.write_text("# 业务项目\n\n[坏链接](missing-business-guide.md)\n", encoding="utf-8")
        before = self.digest()
        self.assertEqual(1, self.run_check().returncode)
        self.assertEqual(before, self.digest())

    def test_custom_project_state_is_preserved(self):
        path = self.root / "agents_list.md"
        path.write_text("# 用户自己的登记表\n\ncustom state\n", encoding="utf-8")
        # 用户反馈不属于固定清单；检查器仍须保持它原样，不清空或自动采纳。
        feedback = self.root / ".agents/feedback/example-agent/feedback.md"
        feedback.parent.mkdir()
        feedback.write_text("# 用户反馈\n\n觉得步骤繁琐，尚未采纳。\n", encoding="utf-8")
        before = self.digest()
        self.assertEqual(0, self.run_check().returncode)
        self.assertEqual(before, self.digest())

    def test_invalid_encoding_is_reported_without_rewriting(self):
        path = self.root / "agents_list.md"
        path.write_bytes(b"\xff\xfe")
        before = self.digest()
        self.assertEqual(1, self.run_check().returncode)
        self.assertEqual(before, self.digest())

    def test_empty_template_file_is_rejected(self):
        (self.root / ".agents/tasks/TEMPLATE.md").write_bytes(b"")
        self.assertEqual(1, self.run_check().returncode)

    def test_path_escape_in_manifest_is_rejected(self):
        self.rewrite_manifest(lambda data: data["required"].append("../outside.md"))
        self.assertEqual(1, self.run_check().returncode)

    def test_absolute_path_in_manifest_is_rejected(self):
        self.rewrite_manifest(lambda data: data["required"].append(str(self.root / "AGENTS.md")))
        self.assertEqual(1, self.run_check().returncode)

    def test_duplicate_manifest_entry_is_rejected(self):
        self.rewrite_manifest(lambda data: data["required"].append("AGENTS.md"))
        self.assertEqual(1, self.run_check().returncode)

    def test_unknown_version_is_rejected(self):
        self.rewrite_manifest(lambda data: data.update(version=99))
        self.assertEqual(1, self.run_check().returncode)

    def test_entry_is_short_and_has_no_embedded_program_or_runtime_registration(self):
        text = (self.root / "AGENTS.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(text.splitlines()), 15)
        self.assertNotIn("```python", text)
        self.assertNotIn("COLLAB001", (self.root / "agents_list.md").read_text(encoding="utf-8"))
        self.assertEqual(["README.md", "TEMPLATE-lite.md", "TEMPLATE.md"],
                         sorted(path.name for path in (self.root / ".agents/tasks").iterdir()))

    def test_broken_inline_link_is_rejected_without_repair(self):
        path = self.root / "AGENTS.md"
        path.write_text(path.read_text(encoding="utf-8") + "\n[缺失](missing.md)\n", encoding="utf-8")
        before = self.digest()
        self.assertEqual(1, self.run_check().returncode)
        self.assertEqual(before, self.digest())

    def test_reference_links_are_checked(self):
        path = self.root / "AGENTS.md"
        original = path.read_text(encoding="utf-8")
        path.write_text(original + "\n[说明][guide]\n[guide]: .agents/PROTOCOL.md\n", encoding="utf-8")
        self.assertEqual(0, self.run_check().returncode)
        path.write_text(original + "\n[说明][guide]\n[guide]: missing.md\n", encoding="utf-8")
        self.assertEqual(1, self.run_check().returncode)

    def test_code_examples_external_urls_and_anchors_are_ignored(self):
        path = self.root / "AGENTS.md"
        examples = "\n".join([
            "\n````markdown", "[示例](missing.md)", "````",
            "~~~markdown", "[示例](missing.md)", "~~~",
            "`[内联代码](missing.md)`", "[网址](https://example.invalid/missing)",
            "[锚点](#missing)", "[邮件](mailto:example@example.invalid)",
        ])
        path.write_text(path.read_text(encoding="utf-8") + examples, encoding="utf-8")
        self.assertEqual(0, self.run_check().returncode)

    def test_link_with_spaces_parentheses_encoding_and_title(self):
        target = self.root / ".agents/feedback/a file (中文).md"
        target.write_text("# 用户的文档\n", encoding="utf-8")
        path = self.root / "AGENTS.md"
        extra = ('\n[本地](<.agents/feedback/a file (中文).md> "标题")\n'
                 '[编码](.agents/feedback/a%20file%20(中文).md#section)\n')
        path.write_text(path.read_text(encoding="utf-8") + extra, encoding="utf-8")
        self.assertEqual(0, self.run_check().returncode)

    def test_local_link_cannot_escape_root_even_when_target_exists(self):
        (Path(self.temp.name) / "outside.md").write_text("# 外部文档\n", encoding="utf-8")
        path = self.root / "AGENTS.md"
        path.write_text(path.read_text(encoding="utf-8") + "\n[外部](../outside.md)\n", encoding="utf-8")
        self.assertEqual(1, self.run_check().returncode)

    def test_invalid_task_status_and_duplicate_status_are_rejected(self):
        path = self.root / ".agents/tasks/DEV001.md"
        for metadata in ("- status: finished", "- status: done\n- status: todo"):
            with self.subTest(metadata=metadata):
                path.write_text("# DEV001\n\n" + metadata + "\n", encoding="utf-8")
                before = self.digest()
                self.assertEqual(1, self.run_check().returncode)
                self.assertEqual(before, self.digest())

    def test_valid_task_states_do_not_treat_body_examples_as_metadata(self):
        path = self.root / ".agents/tasks/DEV001.md"
        for status in ("todo", "in_progress", "blocked", "review", "done", "cancelled"):
            with self.subTest(status=status):
                path.write_text("# DEV001\n\n- status: " + status +
                                "\n\n## Verification\n```yaml\nstatus: example\n```\n",
                                encoding="utf-8")
                self.write_board(active=["DEV001"] if status not in ("done", "cancelled") else [])
                self.assertEqual(0, self.run_check().returncode)

    def write_board(self, active=(), done=()):
        sections = ["# 共享任务板", ""]
        for name, entries in (("活跃任务", active), ("最近完成", done)):
            sections.extend([f"## {name}", "", "| ID／文件 | 标题 |", "| --- | --- |"])
            sections.extend(f"| [{task}]({task}.md) | 示例 |" for task in entries)
            sections.append("")
        (self.root / ".agents/tasks/README.md").write_text("\n".join(sections), encoding="utf-8")

    def write_task(self, task, status):
        (self.root / f".agents/tasks/{task}.md").write_text(
            f"# {task}\n\n- status: {status}\n", encoding="utf-8")

    def assert_record_error(self, message):
        before = self.digest()
        result = self.run_check()
        self.assertEqual(1, result.returncode, result.stderr)
        self.assertIn(message, result.stderr.decode("utf-8"))
        self.assertEqual(before, self.digest())

    def test_index_uses_task_as_status_source(self):
        self.write_task("DEMO001", "review")
        self.assert_record_error("活跃任务缺少索引")
        self.write_board(active=["DEMO001"])
        self.assertEqual(0, self.run_check().returncode)
        self.write_task("DEMO001", "blocked")
        self.assertEqual(0, self.run_check().returncode)
        index = self.root / ".agents/tasks/README.md"
        index.write_text("## 活跃任务\n"
                         "| ID／文件 | 标题 | status | owner | updated |\n"
                         "| --- | --- | --- | --- | --- |\n"
                         "| [DEMO001](DEMO001.md) | 示例 | review | demo | 2026-01-01 |\n",
                         encoding="utf-8")
        self.assert_record_error("status 列与 task 不一致")
        index.write_text(index.read_text(encoding="utf-8").replace("| review |", "| blocked |"),
                         encoding="utf-8")
        self.assertEqual(0, self.run_check().returncode)
        self.write_task("DEMO001", "cancelled")
        self.assert_record_error("status 为 cancelled")
        self.write_board(done=["DEMO001"])
        self.assert_record_error("status 为 cancelled")
        self.write_board()
        self.assertEqual(0, self.run_check().returncode)

    def test_index_and_current_limits_and_sections(self):
        tasks = [f"DEMO{number:03}" for number in range(11)]
        for task in tasks:
            self.write_task(task, "done")
        self.write_board(done=tasks)
        self.assert_record_error("最多保留 10 项")
        self.write_board(done=tasks[:10])
        current = self.root / "docs/CURRENT.md"

        def entry(task, prefix="### "):
            return f"{prefix}[{task}](../.agents/tasks/{task}.md)\n"

        current.write_text("## 活跃与待办\n\n" + entry(tasks[0], "- "), encoding="utf-8")
        self.assert_record_error("status 为 done")
        current.write_text("## 最近完成\n\n" + "".join(map(entry, tasks[:4])), encoding="utf-8")
        self.assert_record_error("最多保留 3 项")
        summary = "## 最近完成\n\n" + entry(tasks[0])
        current.write_text(summary + "摘要正文\n" * 11, encoding="utf-8")
        self.assert_record_error("摘要超过 10 行")
        self.write_task(tasks[10], "cancelled")
        current.write_text(summary + entry(tasks[10], "- ") + "摘要正文\n" * 9, encoding="utf-8")
        self.assertEqual(0, self.run_check().returncode)  # 正文可引用已停止的历史任务。
        current.write_text(summary + entry(tasks[10]), encoding="utf-8")
        self.assert_record_error("status 为 cancelled")

    def test_duplicate_standard_sections_cannot_hide_stale_task(self):
        self.write_task("DEMO001", "cancelled")
        for name, row in (
                (".agents/tasks/README.md", "| ID／文件 | 标题 |\n| --- | --- |\n| [任务](DEMO001.md) | 示例 |"),
                ("docs/CURRENT.md", "- [任务](../.agents/tasks/DEMO001.md)")):
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_text(encoding="utf-8")
                try:
                    path.write_text(f"## 最近完成\n\n{row}\n\n## 最近完成\n", encoding="utf-8")
                    self.assert_record_error("重复标准分区: 最近完成")
                finally:
                    path.write_text(original, encoding="utf-8")

    def test_duplicate_custom_and_fenced_headings_are_allowed(self):
        path = self.root / "docs/CURRENT.md"
        with path.open("a", encoding="utf-8") as stream:
            stream.write("\n## 备注\n\n## 备注\n\n```markdown\n## 最近完成\n```\n")
        self.assertEqual(0, self.run_check().returncode)

    def test_version_one_remains_a_basic_integrity_check(self):
        self.rewrite_manifest(lambda data: data.update(version=1))
        path = self.root / "AGENTS.md"
        path.write_text(path.read_text(encoding="utf-8") + "\n[缺失](missing.md)\n", encoding="utf-8")
        (self.root / ".agents/tasks/DEV001.md").write_text("# DEV001\n- status: custom\n", encoding="utf-8")
        before = self.digest()
        self.assertEqual(0, self.run_check().returncode)
        self.assertEqual(before, self.digest())


    def test_core_tools_cannot_be_removed_from_manifest(self):
        path = self.root / ".agents/template_manifest.json"
        original = path.read_bytes()
        for name in ("tools/check_template.py", ".agents/guides/git.md"):
            with self.subTest(name=name):
                path.write_bytes(original)
                self.rewrite_manifest(lambda data: data["required"].remove(name))
                before = self.digest()
                self.assertEqual(1, self.run_check().returncode)
                self.assertEqual(before, self.digest())

    def test_managed_python_syntax_is_checked_without_execution(self):
        path = self.root / "tools/template_manager.py"
        path.write_text("def invalid(:\n", encoding="utf-8")
        self.assertEqual(1, self.run_check().returncode)
        path.write_text("raise RuntimeError('must not execute')\n", encoding="utf-8")
        self.assertEqual(0, self.run_check().returncode)

    def test_development_assets_cannot_enter_distribution(self):
        name = "docs/maintenance/COORDINATION.md"
        path = self.root / name
        path.parent.mkdir(parents=True)
        path.write_text("# 维护身份\n", encoding="utf-8")
        self.rewrite_manifest(lambda data: data["required"].append(name))
        self.assertEqual(1, self.run_check().returncode)

    def test_explicit_maintenance_checks_status_and_links(self):
        base = self.maintenance_fixture()
        task = base / "tasks/AUDIT.md"
        task.parent.mkdir()
        task.write_text("# AUDIT\n- status: invalid\n", encoding="utf-8")
        self.assertEqual(0, self.run_check().returncode)
        before = self.digest()
        self.assertEqual(1, self.run_check("--maintenance").returncode)
        self.assertEqual(before, self.digest())
        task.write_text("# AUDIT\n- status: done\n", encoding="utf-8")
        self.assertEqual(0, self.run_check("--maintenance").returncode)
        (base / "CURRENT.md").write_text("# 维护\n[坏链接](missing.md)\n", encoding="utf-8")
        self.assertEqual(1, self.run_check("--maintenance").returncode)
        task.write_text("# AUDIT\n- status: blocked\n", encoding="utf-8")
        (base / "CURRENT.md").write_text("# 维护\n", encoding="utf-8")
        self.assertEqual(1, self.run_check("--maintenance").returncode)
        (base / "CURRENT.md").write_text("# 维护\n- [AUDIT](tasks/AUDIT.md)\n", encoding="utf-8")
        self.assertEqual(0, self.run_check("--maintenance").returncode)

    def test_maintenance_rejects_real_state_while_business_check_allows_it(self):
        self.maintenance_fixture()
        for name in ("agents_list.md", ".agents/coordination.md",
                     ".agents/tasks/README.md", "docs/CURRENT.md"):
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_bytes()
                path.write_text("# 真实工程状态\n\nowner: real-maintainer\n", encoding="utf-8")
                before = self.digest()
                self.assertEqual(0, self.run_check().returncode)
                self.assertEqual(1, self.run_check("--maintenance").returncode)
                self.assertEqual(before, self.digest())
                path.write_bytes(original)
        (self.root / ".agents/tasks/REAL001.md").write_text("# 真实任务\n- status: done\n", encoding="utf-8")
        self.assertEqual(0, self.run_check().returncode)
        self.assertEqual(1, self.run_check("--maintenance").returncode)
        (self.root / ".agents/tasks/REAL001.md").unlink()
        for leak in ("docs/history/CURRENT-2026-10.md", "results/BOOT001/report.md", ".agents/progress.json"):
            with self.subTest(leak=leak):
                path = self.root / leak
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('{"modules":[]}\n' if leak.endswith(".json") else "# 记录\n", encoding="utf-8")
                self.assertEqual(0, self.run_check().returncode)
                self.assertEqual(1, self.run_check("--maintenance").returncode)
                path.unlink()
                if leak.startswith("results/"):
                    path.parent.rmdir()

    def test_manifest_rejects_runtime_records_aliases_and_case_collisions(self):
        manifest = self.root / ".agents/template_manifest.json"
        original = manifest.read_bytes()
        for name in (".agents/tasks/REAL001.md", "./docs/maintenance/secret.md",
                     ".git/config", "./AGENTS.md", "agents.md"):
            with self.subTest(name=name):
                manifest.write_bytes(original)
                self.rewrite_manifest(lambda data: data["required"].append(name))
                before = self.digest()
                self.assertEqual(1, self.run_check().returncode)
                self.assertEqual(before, self.digest())


if __name__ == "__main__":
    unittest.main()

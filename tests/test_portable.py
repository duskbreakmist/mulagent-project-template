"""便携工具与业务分发隔离测试，完全使用临时本地 Git 源。"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from components.dashboard import server

ROOT = Path(__file__).resolve().parents[1]


class PortableTests(unittest.TestCase):
    def test_maintenance_uses_real_tasks(self):
        info = server.project({"name": "自身", "path": str(ROOT)}, 0)
        self.assertTrue(info["maintenance"])
        self.assertFalse(info["errors"])
        self.assertTrue(info["tasks"])
        for task in info["tasks"]:
            self.assertEqual(Path(task["file"]).parent, ROOT / "docs/maintenance/tasks")

    def test_portable_lifecycle(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        home = base / "便携 tool"
        source = base / "source"
        target = base / "多级" / "业务 project"
        target.mkdir(parents=True)
        source.mkdir()
        # 只拷贝发布资产，不使用开发者机器上的私有登记。
        manifest = json.loads((ROOT / ".agents/template_manifest.json").read_bytes())
        for name in manifest["required"]:
            dest = source / name
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(ROOT / name, dest)
        for folder in ("bin", "cli", "components", "tools"):
            shutil.copytree(ROOT / folder, home / folder, ignore=shutil.ignore_patterns("__pycache__"))
        (home / "config").mkdir()
        (home / "config/projects.example.json").write_bytes(b'{"projects":[]}')
        for ex in ("environment.example.md", "playbook.example.md"):
            shutil.copyfile(ROOT / "config" / ex, home / "config" / ex)
        env = os.environ.copy()
        env["GIT_CEILING_DIRECTORIES"] = str(base)
        for who in ("AUTHOR", "COMMITTER"):
            env["GIT_" + who + "_NAME"] = "Test"
            env["GIT_" + who + "_EMAIL"] = "test@example.invalid"
        env["PATH"] = str(home / "bin") + os.pathsep + env["PATH"]
        command = shutil.which("mulagent_template", path=env["PATH"])
        self.assertIsNotNone(command)
        self.assertEqual(Path(command).parent, home / "bin")

        def run(*args, cwd=target, ok=True):
            result = subprocess.run(args, env=env, cwd=cwd, capture_output=True)
            self.assertEqual(result.returncode == 0, ok, (args, result.stdout, result.stderr))
            return result.stdout

        run("git", "init", "-b", "main", cwd=source)
        run("git", "add", "-f", "--", *manifest["required"], cwd=source)
        run("git", "commit", "-m", "fixture", cwd=source)
        run(command, "init", "--source", str(source), "--name", "业务工程")
        self.assertFalse(run("git", "status", "--porcelain").strip())
        for folder in ("bin", "components", "cli", "config", "docs/maintenance"):
            self.assertFalse((target / folder).exists())
        run(command, "check")
        run(command, "update", "--check")
        run(command, "update")
        run(command, "register")
        run(command, "memory", "init", "env", "local-host", "--title", "本机环境")
        run(command, "memory", "init", "playbook", "blender-mmd", "--title", "Blender 经验")
        self.assertIn("local-host", run(command, "memory", "list", "--kind", "env").decode("utf-8"))
        self.assertIn("Blender 经验", run(command, "memory", "search", "Blender", "--kind", "playbook").decode("utf-8"))
        recalled = run(command, "memory", "recall", "Blender").decode("utf-8")
        self.assertIn("blender-mmd@", recalled)
        run(command, "digest")
        self.assertTrue((home / "config/feedback-digest.md").is_file())
        self.assertFalse(run("git", "status", "--porcelain").strip())
        config = home / "config/projects.json"
        rows = json.loads(config.read_bytes())["projects"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "业务工程")
        self.assertEqual(Path(rows[0]["path"]), target)
        run(command, "unregister", ok=False)
        run(command, "unregister", "--yes")
        self.assertEqual(json.loads(config.read_bytes())["projects"], [])
        self.assertTrue((target / ".agents/template-state.json").exists())
        run(command, "update", cwd=home, ok=False)
        self.assertFalse((home / ".agents/template-state.json").exists())

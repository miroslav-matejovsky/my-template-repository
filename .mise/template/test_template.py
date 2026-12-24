"""Unit tests for template validation and maintenance scripts."""

from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest import mock

TEMPLATE_DIR = Path(__file__).resolve().parent
TASKS_DIR = TEMPLATE_DIR.parent / "tasks"
for directory in (TEMPLATE_DIR, TASKS_DIR):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))

import check  # noqa: E402
import clean  # noqa: E402
import dev  # noqa: E402
import outdated_stacks  # noqa: E402


class StripJsoncCommentsTest(unittest.TestCase):
    """Verify JSONC comment stripping preserves string literals."""

    def test_strips_line_and_block_comments_outside_strings(self) -> None:
        raw = """
        {
          // full-line comment
          "url": "https://example.com//keep",
          "inline": true, // trailing comment
          /* block comment */
          "star": "/* keep */"
        }
        """
        parsed = check.parse_jsonc(raw)
        self.assertEqual(parsed["url"], "https://example.com//keep")
        self.assertTrue(parsed["inline"])
        self.assertEqual(parsed["star"], "/* keep */")


class ValidateRepoTest(unittest.TestCase):
    """Verify check.validate_repo catches structural and syntax defects."""

    def _build_valid_repo(self, root: Path) -> None:
        (root / ".mise" / "conf.d").mkdir(parents=True)
        (root / ".mise" / "tasks").mkdir(parents=True)
        (root / ".mise" / "template").mkdir(parents=True)
        (root / ".agents" / "skills").mkdir(parents=True)
        (root / ".claude").mkdir(parents=True)
        (root / ".claude" / "skills").symlink_to("../.agents/skills")
        (root / ".vscode").mkdir(parents=True)

        (root / ".mise" / "config.toml").write_text(
            '[tools]\npython = "3.15.3"\n', encoding="utf-8",
        )
        (root / ".claude" / "settings.json").write_text(
            '{"env": {"ENABLE_LSP_TOOL": "1"}}\n', encoding="utf-8",
        )
        (root / ".vscode" / "settings.json").write_text(
            '{\n  // comment\n  "editor.tabSize": 2\n}\n', encoding="utf-8",
        )

        task = root / ".mise" / "tasks" / "sample.py"
        task.write_text(
            "#!/usr/bin/env python\n#MISE description=\"Sample\"\nprint('ok')\n",
            encoding="utf-8",
        )
        task.chmod(0o755)

        stack = root / "stacks" / "go"
        (stack / ".mise" / "conf.d").mkdir(parents=True)
        (stack / ".mise" / "tasks").mkdir(parents=True)
        (stack / ".agents" / "skills" / "go").mkdir(parents=True)
        (stack / ".claude").mkdir(parents=True)
        (stack / ".mise" / "conf.d" / "go.toml").write_text(
            '[tools]\ngo = "1.27.5"\n', encoding="utf-8",
        )
        stack_task = stack / ".mise" / "tasks" / "test.py"
        stack_task.write_text(
            "#!/usr/bin/env python\n#MISE description=\"Test\"\nprint('ok')\n",
            encoding="utf-8",
        )
        stack_task.chmod(0o755)
        (stack / ".agents" / "skills" / "go" / "SKILL.md").write_text(
            "---\nname: go\ndescription: Go skill.\n---\n\n# Go\n",
            encoding="utf-8",
        )
        (stack / ".claude" / "settings.go.json").write_text(
            '{"env": {"ENABLE_LSP_TOOL": "1"}}\n', encoding="utf-8",
        )

    def test_valid_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._build_valid_repo(root)
            errors = check.validate_repo(root)
            self.assertEqual(errors, [])

    def test_detects_stack_root_readme_collision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._build_valid_repo(root)
            (root / "stacks" / "go" / "README.md").write_text("# Clash\n", encoding="utf-8")
            errors = check.validate_repo(root)
            self.assertTrue(any("README.md" in err for err in errors))

    def test_detects_invalid_toml(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._build_valid_repo(root)
            (root / "stacks" / "go" / ".mise" / "conf.d" / "go.toml").write_text(
                "[tools\ngo = 1\n", encoding="utf-8",
            )
            errors = check.validate_repo(root)
            self.assertTrue(any("go.toml" in err for err in errors))

    def test_detects_skill_name_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._build_valid_repo(root)
            (root / "stacks" / "go" / ".agents" / "skills" / "go" / "SKILL.md").write_text(
                "---\nname: wrong\ndescription: Mismatched.\n---\n", encoding="utf-8",
            )
            errors = check.validate_repo(root)
            self.assertTrue(any("SKILL.md" in err and "name" in err for err in errors))

    def test_detects_crlf_and_missing_shebang_in_task(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._build_valid_repo(root)
            task = root / ".mise" / "tasks" / "sample.py"
            task.write_bytes(b"print('no shebang')\r\n")
            errors = check.validate_repo(root)
            self.assertTrue(any("shebang" in err for err in errors))
            self.assertTrue(any("LF" in err for err in errors))

    def test_detects_non_executable_task_on_posix(self) -> None:
        if sys.platform == "win32":
            self.skipTest("executable bit check is POSIX-only")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._build_valid_repo(root)
            task = root / ".mise" / "tasks" / "sample.py"
            task.chmod(stat.S_IRUSR | stat.S_IWUSR)
            errors = check.validate_repo(root)
            self.assertTrue(any("executable" in err for err in errors))


class OutdatedStacksTest(unittest.TestCase):
    """Verify stack discovery and isolated mise invocation."""

    def test_discovers_only_stacks_with_tools(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "stacks" / "go" / ".mise" / "conf.d").mkdir(parents=True)
            (root / "stacks" / "go" / ".mise" / "conf.d" / "go.toml").write_text(
                '[tools]\ngo = "1.27.5"\n', encoding="utf-8",
            )
            (root / "stacks" / "phoenix" / ".mise" / "conf.d").mkdir(parents=True)
            (root / "stacks" / "phoenix" / ".mise" / "conf.d" / "phoenix.toml").write_text(
                '[tasks.run]\nrun = "mix phx.server"\n', encoding="utf-8",
            )
            found = outdated_stacks.discover_tool_stacks(root)
            self.assertEqual([path.name for path in found], ["go"])

    def test_passes_ceiling_and_extra_args_to_mise(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stack = root / "stacks" / "go"
            (stack / ".mise" / "conf.d").mkdir(parents=True)
            (stack / ".mise" / "conf.d" / "go.toml").write_text(
                '[tools]\ngo = "1.27.5"\n', encoding="utf-8",
            )
            fake_result = mock.Mock(returncode=0)
            with mock.patch("outdated_stacks.subprocess.run", return_value=fake_result) as run_mock:
                rc = outdated_stacks.run_outdated(root, ["--bump"])
            self.assertEqual(rc, 0)
            run_mock.assert_called_once()
            args, kwargs = run_mock.call_args
            self.assertEqual(args[0], ["mise", "outdated", "--bump"])
            self.assertEqual(kwargs["cwd"], stack)
            self.assertEqual(kwargs["env"]["MISE_CEILING_PATHS"], str((root / "stacks").resolve()))


class CleanTaskTest(unittest.TestCase):
    """Verify clean skips dependency and build directories for all stacks."""

    def test_clean_skips_stack_dependency_and_build_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".test-results").mkdir()
            (root / ".test-results" / "unit.log").write_text("log", encoding="utf-8")
            (root / "app.exe").write_bytes(b"bin")
            preserved = []
            for folder in ("node_modules", "_build", "deps", "target", ".astro", "vendor", ".venv"):
                path = root / folder / "tool.exe"
                path.parent.mkdir(parents=True)
                path.write_bytes(b"keep")
                preserved.append(path)

            clean.clean(root)

            self.assertFalse((root / ".test-results").exists())
            self.assertFalse((root / "app.exe").exists())
            for path in preserved:
                self.assertTrue(path.exists(), f"expected {path} to be preserved")


class DevTaskTest(unittest.TestCase):
    """Verify dev overview scans dev/ deterministically."""

    def test_scans_categories(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "dev" / "principles").mkdir(parents=True)
            (root / "dev" / "principles" / "p1.md").write_text("# Principle One\n", encoding="utf-8")
            reports = dev.scan_dev(root)
            by_name = {report.name: report for report in reports}
            self.assertEqual(len(by_name["principles"].items), 1)
            self.assertEqual(by_name["principles"].items[0].title, "Principle One")


if __name__ == "__main__":
    unittest.main()

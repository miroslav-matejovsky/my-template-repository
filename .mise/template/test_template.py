"""Unit tests for template validation and maintenance scripts."""

import importlib.util
import os
from pathlib import Path
import stat
import subprocess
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


def _load_task_module(module_name: str, filename: str):
    path = TASKS_DIR / filename
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load task module from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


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

    def test_detects_duplicate_skill_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._build_valid_repo(root)
            dup = root / ".agents" / "skills" / "go"
            dup.mkdir(parents=True)
            (dup / "SKILL.md").write_text(
                "---\nname: go\ndescription: Duplicate Go skill.\n---\n",
                encoding="utf-8",
            )
            errors = check.validate_repo(root)
            self.assertTrue(any("duplicate skill" in err for err in errors))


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


class UpdateTemplateTaskTest(unittest.TestCase):
    """Verify update-template replaces dev READMEs and local matching skills safely."""

    @staticmethod
    def _git(repo: Path, *args: str) -> None:
        env = dict(os.environ)
        env["GIT_CONFIG_GLOBAL"] = os.devnull
        env["GIT_CONFIG_NOSYSTEM"] = "1"
        subprocess.run(
            ["git", *args],
            cwd=repo,
            env=env,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def _init_git_repo(self, repo: Path) -> None:
        self._git(repo, "init", "-b", "main")
        self._git(repo, "config", "user.email", "test@example.com")
        self._git(repo, "config", "user.name", "Test User")
        self._git(repo, "config", "commit.gpgsign", "false")
        self._git(repo, "add", "-A")
        self._git(repo, "commit", "-m", "initial")

    def _create_template_repo(self, path: Path) -> None:
        (path / "dev" / "plans").mkdir(parents=True)
        (path / "dev" / "studies" / "template-study").mkdir(parents=True)
        (path / "dev" / "issues").mkdir(parents=True)
        (path / "dev" / "backlog").mkdir(parents=True)
        (path / "dev" / "principles").mkdir(parents=True)
        (path / "dev" / "README.md").write_text("# Dev v2\n", encoding="utf-8")
        (path / "dev" / "plans" / "README.md").write_text("# Plans v2\n", encoding="utf-8")
        (path / "dev" / "studies" / "README.md").write_text("# Studies v2\n", encoding="utf-8")
        (path / "dev" / "studies" / "template-study" / "README.md").write_text(
            "# Template Only Study\n", encoding="utf-8",
        )
        (path / "dev" / "issues" / "README.md").write_text("# Issues v2\n", encoding="utf-8")
        (path / "dev" / "backlog" / "README.md").write_text("# Backlog v2\n", encoding="utf-8")
        (path / "dev" / "principles" / "README.md").write_text(
            "# Principles v2 (must stay out of sync)\n", encoding="utf-8",
        )
        (path / "dev" / "principles" / "evidence.md").write_text(
            "# Evidence v2 (must stay out of sync)\n", encoding="utf-8",
        )

        # Shared root skill (must NOT be auto-installed into derived project).
        shared = path / ".agents" / "skills" / "shared-skill"
        shared.mkdir(parents=True)
        (shared / "SKILL.md").write_text(
            "---\nname: shared-skill\ndescription: Shared.\n---\n# Shared v2\n",
            encoding="utf-8",
        )

        # Stack skills.
        go_skill = path / "stacks" / "go" / ".agents" / "skills" / "go"
        go_skill.mkdir(parents=True)
        (go_skill / "SKILL.md").write_text(
            "---\nname: go\ndescription: Go skill.\n---\n# Go v2\n",
            encoding="utf-8",
        )
        (go_skill / "extra.md").write_text("Go extra v2\n", encoding="utf-8")

        elixir_skill = path / "stacks" / "elixir" / ".agents" / "skills" / "elixir"
        elixir_skill.mkdir(parents=True)
        (elixir_skill / "SKILL.md").write_text(
            "---\nname: elixir\ndescription: Elixir skill.\n---\n# Elixir v2\n",
            encoding="utf-8",
        )

        self._init_git_repo(path)

    def _create_derived_repo(self, path: Path) -> None:
        (path / "dev" / "plans" / "my-plan").mkdir(parents=True)
        (path / "dev" / "studies" / "my-study").mkdir(parents=True)
        (path / "dev" / "issues").mkdir(parents=True)
        (path / "dev" / "backlog").mkdir(parents=True)
        (path / "dev" / "principles").mkdir(parents=True)
        (path / "dev" / "README.md").write_text("# Dev v1\n", encoding="utf-8")
        (path / "dev" / "plans" / "README.md").write_text("# Plans v1\n", encoding="utf-8")
        (path / "dev" / "plans" / "my-plan" / "README.md").write_text(
            "# My Plan\n", encoding="utf-8",
        )
        (path / "dev" / "studies" / "README.md").write_text("# Studies v1\n", encoding="utf-8")
        (path / "dev" / "studies" / "my-study" / "README.md").write_text(
            "# My Study\n", encoding="utf-8",
        )
        (path / "dev" / "issues" / "README.md").write_text(
            "# Issues v1\n\n## Open issues\n- item\n", encoding="utf-8",
        )
        (path / "dev" / "backlog" / "README.md").write_text(
            "# Backlog v1\n\n| 1 | item |\n", encoding="utf-8",
        )
        (path / "dev" / "principles" / "README.md").write_text(
            "# Project Principles\n", encoding="utf-8",
        )
        (path / "dev" / "principles" / "evidence.md").write_text(
            "# Project Evidence\n", encoding="utf-8",
        )

        # Installed Go skill (with an obsolete file to verify full dir replacement).
        go_skill = path / ".agents" / "skills" / "go"
        go_skill.mkdir(parents=True)
        (go_skill / "SKILL.md").write_text(
            "---\nname: go\ndescription: Go skill.\n---\n# Go v1\n",
            encoding="utf-8",
        )
        (go_skill / "obsolete.md").write_text("old\n", encoding="utf-8")

        # Project-specific skill (must be preserved).
        custom_skill = path / ".agents" / "skills" / "billing"
        custom_skill.mkdir(parents=True)
        (custom_skill / "SKILL.md").write_text(
            "---\nname: billing\ndescription: Billing.\n---\n# Billing\n",
            encoding="utf-8",
        )

        (path / ".agents" / "skills" / ".gitkeep").write_text("", encoding="utf-8")
        self._init_git_repo(path)

    def test_updates_dev_readmes_and_existing_skills_only(self) -> None:
        update_template = _load_task_module("update_template", "update-template.py")
        with tempfile.TemporaryDirectory() as tmp:
            template_repo = Path(tmp) / "template"
            derived_repo = Path(tmp) / "derived"
            self._create_template_repo(template_repo)
            self._create_derived_repo(derived_repo)

            result = update_template.update_template(
                derived_repo, target="all", repo=str(template_repo), branch="main",
            )

            self.assertTrue(result.commit)
            # Non-principles dev READMEs updated.
            self.assertEqual((derived_repo / "dev" / "README.md").read_text(encoding="utf-8"), "# Dev v2\n")
            self.assertEqual((derived_repo / "dev" / "plans" / "README.md").read_text(encoding="utf-8"), "# Plans v2\n")
            self.assertEqual((derived_repo / "dev" / "studies" / "README.md").read_text(encoding="utf-8"), "# Studies v2\n")
            self.assertEqual((derived_repo / "dev" / "issues" / "README.md").read_text(encoding="utf-8"), "# Issues v2\n")
            self.assertEqual((derived_repo / "dev" / "backlog" / "README.md").read_text(encoding="utf-8"), "# Backlog v2\n")

            # dev/principles/ kept completely out of sync.
            self.assertEqual(
                (derived_repo / "dev" / "principles" / "README.md").read_text(encoding="utf-8"),
                "# Project Principles\n",
            )
            self.assertEqual(
                (derived_repo / "dev" / "principles" / "evidence.md").read_text(encoding="utf-8"),
                "# Project Evidence\n",
            )

            # Project working records preserved and template study not copied.
            self.assertTrue((derived_repo / "dev" / "plans" / "my-plan" / "README.md").is_file())
            self.assertTrue((derived_repo / "dev" / "studies" / "my-study" / "README.md").is_file())
            self.assertFalse((derived_repo / "dev" / "studies" / "template-study").exists())

            # Existing go skill replaced (including extra file added and obsolete file removed).
            self.assertIn("# Go v2", (derived_repo / ".agents" / "skills" / "go" / "SKILL.md").read_text(encoding="utf-8"))
            self.assertTrue((derived_repo / ".agents" / "skills" / "go" / "extra.md").is_file())
            self.assertFalse((derived_repo / ".agents" / "skills" / "go" / "obsolete.md").exists())

            # Custom skill preserved; non-installed stack/shared skills NOT auto-installed.
            self.assertIn("# Billing", (derived_repo / ".agents" / "skills" / "billing" / "SKILL.md").read_text(encoding="utf-8"))
            self.assertFalse((derived_repo / ".agents" / "skills" / "elixir").exists())
            self.assertFalse((derived_repo / ".agents" / "skills" / "shared-skill").exists())
            self.assertTrue((derived_repo / ".agents" / "skills" / ".gitkeep").is_file())

    def test_target_dev_does_not_touch_skills_and_target_skills_does_not_touch_dev(self) -> None:
        update_template = _load_task_module("update_template", "update-template.py")
        with tempfile.TemporaryDirectory() as tmp:
            template_repo = Path(tmp) / "template"
            derived_repo = Path(tmp) / "derived"
            self._create_template_repo(template_repo)
            self._create_derived_repo(derived_repo)

            update_template.update_template(
                derived_repo, target="dev", repo=str(template_repo), branch="main",
            )
            self.assertEqual((derived_repo / "dev" / "README.md").read_text(encoding="utf-8"), "# Dev v2\n")
            self.assertIn("# Go v1", (derived_repo / ".agents" / "skills" / "go" / "SKILL.md").read_text(encoding="utf-8"))

            update_template.update_template(
                derived_repo, target="skills", repo=str(template_repo), branch="main",
            )
            self.assertIn("# Go v2", (derived_repo / ".agents" / "skills" / "go" / "SKILL.md").read_text(encoding="utf-8"))

    def test_dry_run_makes_no_changes(self) -> None:
        update_template = _load_task_module("update_template", "update-template.py")
        with tempfile.TemporaryDirectory() as tmp:
            template_repo = Path(tmp) / "template"
            derived_repo = Path(tmp) / "derived"
            self._create_template_repo(template_repo)
            self._create_derived_repo(derived_repo)

            result = update_template.update_template(
                derived_repo, target="all", repo=str(template_repo), branch="main", dry_run=True,
            )

            statuses = {action.path: action.status for action in result.actions}
            self.assertEqual(statuses["dev/README.md"], "updated")
            self.assertEqual(statuses[".agents/skills/go"], "updated")
            self.assertEqual(statuses[".agents/skills/billing"], "preserved")
            self.assertEqual((derived_repo / "dev" / "README.md").read_text(encoding="utf-8"), "# Dev v1\n")
            self.assertIn("# Go v1", (derived_repo / ".agents" / "skills" / "go" / "SKILL.md").read_text(encoding="utf-8"))

    def test_refuses_dirty_target_without_force_and_allows_unrelated_dirty_files(self) -> None:
        update_template = _load_task_module("update_template", "update-template.py")
        with tempfile.TemporaryDirectory() as tmp:
            template_repo = Path(tmp) / "template"
            derived_repo = Path(tmp) / "derived"
            self._create_template_repo(template_repo)
            self._create_derived_repo(derived_repo)

            # Unrelated dirty file does not block update-dev.
            (derived_repo / "notes.txt").write_text("wip\n", encoding="utf-8")
            update_template.update_template(
                derived_repo, target="dev", repo=str(template_repo), branch="main",
            )

            # Dirty file inside target blocks update-dev unless --force.
            with self.assertRaisesRegex(ValueError, "uncommitted changes"):
                update_template.update_template(
                    derived_repo, target="dev", repo=str(template_repo), branch="main",
                )

            update_template.update_template(
                derived_repo, target="dev", repo=str(template_repo), branch="main", force=True,
            )

    def test_refuses_running_inside_template_repo(self) -> None:
        update_template = _load_task_module("update_template", "update-template.py")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "template"
            (repo / "stacks" / "go").mkdir(parents=True)
            (repo / ".mise" / "template").mkdir(parents=True)
            with self.assertRaisesRegex(ValueError, "template repository"):
                update_template.update_template(repo, target="all", repo=str(repo), branch="main")

    def test_adds_new_dev_category_updates_local_shared_skill_and_reports_unchanged(self) -> None:
        update_template = _load_task_module("update_template", "update-template.py")
        with tempfile.TemporaryDirectory() as tmp:
            template_repo = Path(tmp) / "template"
            derived_repo = Path(tmp) / "derived"
            self._create_template_repo(template_repo)
            (template_repo / "dev" / "decisions").mkdir(parents=True)
            (template_repo / "dev" / "decisions" / "README.md").write_text(
                "# Decisions\n", encoding="utf-8",
            )
            self._git(template_repo, "add", "-A")
            self._git(template_repo, "commit", "-m", "add decisions")

            self._create_derived_repo(derived_repo)
            local_shared = derived_repo / ".agents" / "skills" / "shared-skill"
            local_shared.mkdir(parents=True)
            (local_shared / "SKILL.md").write_text(
                "---\nname: shared-skill\ndescription: Shared.\n---\n# Shared v1\n",
                encoding="utf-8",
            )
            self._git(derived_repo, "add", "-A")
            self._git(derived_repo, "commit", "-m", "add local shared skill")

            first = update_template.update_template(
                derived_repo, target="all", repo=str(template_repo), branch="main",
            )
            first_statuses = {action.path: action.status for action in first.actions}
            self.assertEqual(first_statuses["dev/decisions/README.md"], "added")
            self.assertEqual(first_statuses[".agents/skills/shared-skill"], "updated")
            self.assertIn(
                "# Shared v2",
                (local_shared / "SKILL.md").read_text(encoding="utf-8"),
            )

            second = update_template.update_template(
                derived_repo, target="all", repo=str(template_repo), branch="main", force=True,
            )
            second_statuses = {action.path: action.status for action in second.actions}
            self.assertEqual(second_statuses["dev/decisions/README.md"], "unchanged")
            self.assertEqual(second_statuses[".agents/skills/shared-skill"], "unchanged")
            self.assertEqual(second_statuses[".agents/skills/go"], "unchanged")
            self.assertEqual(second_statuses[".agents/skills/billing"], "preserved")

    def test_env_defaults_are_used_when_cli_flags_omitted(self) -> None:
        update_template = _load_task_module("update_template", "update-template.py")
        with mock.patch.dict(
            os.environ,
            {"TEMPLATE_REPO": "https://example.com/tpl.git", "TEMPLATE_BRANCH": "develop"},
            clear=False,
        ):
            self.assertEqual(update_template.resolve_repo(None), "https://example.com/tpl.git")
            self.assertEqual(update_template.resolve_branch(None), "develop")
            self.assertEqual(update_template.resolve_repo("/local/repo"), "/local/repo")
            self.assertEqual(update_template.resolve_branch("main"), "main")


if __name__ == "__main__":
    unittest.main()

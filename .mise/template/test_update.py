"""Tests that update a project from a changed copy of this repository."""

import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import git_fixture
import init
import manifest
import update
from repository import list_files

TEMPLATE_REPO = "https://github.com/example/tool.git"


class UpdateTest(unittest.TestCase):
    """Verify which files an update replaces, adds, and leaves alone."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.template = Path(folder.name) / "template"
        self.project = Path(folder.name) / "project"
        git_fixture.copy_template(self.template)

    def _create_project(self, stack: str = "go") -> None:
        git_fixture.copy_template(self.project)
        init.init_project(self.project, [stack], TEMPLATE_REPO)
        git_fixture.commit_all(self.project, "init")

    def _append(self, root: Path, path: str, text: str) -> None:
        with (root / path).open("a", encoding="utf-8", newline="\n") as file:
            file.write(text)

    def _replace(self, root: Path, path: str, old: str, new: str) -> None:
        text = (root / path).read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1, f"{old!r} in {path}")
        (root / path).write_text(text.replace(old, new), encoding="utf-8", newline="\n")

    def _write(self, root: Path, path: str, text: str) -> None:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8", newline="\n")

    def _commit(self) -> None:
        for root in (self.template, self.project):
            if git_fixture.git(root, "status", "--porcelain"):
                git_fixture.commit_all(root, "change")

    def _update(self) -> dict[str, str]:
        """Commit both repositories, update the project, and return path -> status."""
        self._commit()
        actions = update.plan_update(self.template, self.project)
        update.apply_update(self.template, self.project, actions)
        return {action.path: action.status for action in actions}

    def _read(self, path: str) -> str:
        return (self.project / path).read_text(encoding="utf-8")

    def _project_list(self) -> dict[str, manifest.Section]:
        return manifest.load_manifest(self.project / manifest.PROJECT_PATH)

    def test_unchanged_template_changes_nothing(self) -> None:
        for stack in ("go", "phoenix"):
            with self.subTest(stack):
                self._create_project(stack)
                self.assertEqual(self._update(), {})
                self.assertEqual(git_fixture.git(self.project, "status", "--porcelain"), "")
                for path in sorted(self.project.rglob("*"), reverse=True):
                    path.rmdir() if path.is_dir() and not path.is_symlink() else path.unlink()

    def test_replaces_files_listed_under_update(self) -> None:
        self._create_project()
        self._append(self.template, "AGENTS.md", "- New rule.\n")
        self._append(self.template, "stacks/go/.golangci.yml", "# new\n")
        self._append(self.project, "AGENTS.md", "- Local edit.\n")
        self.assertEqual(self._update(), {"AGENTS.md": "updated", ".golangci.yml": "updated"})
        self.assertTrue(self._read("AGENTS.md").endswith("- New rule.\n"))
        self.assertNotIn("Local edit", self._read("AGENTS.md"))
        self.assertTrue(self._read(".golangci.yml").endswith("# new\n"))
        self.assertEqual(self._update(), {})

    def test_never_touches_files_listed_under_keep(self) -> None:
        self._create_project()
        for path in ("docs/principles/evidence.md", "stacks/go/.go-arch-lint.yml", "stacks/common/.gitignore"):
            self._append(self.template, path, "# template\n")
        self._append(self.project, "docs/principles/evidence.md", "project\n")
        self.assertEqual(self._update(), {})
        self.assertTrue(self._read("docs/principles/evidence.md").endswith("project\n"))

    def test_project_can_move_a_file_to_keep(self) -> None:
        self._create_project()
        line = '  ".golangci.yml",\n'
        self._replace(self.project, manifest.PROJECT_PATH, line, "")
        self._replace(self.project, manifest.PROJECT_PATH, '  ".go-arch-lint.yml",\n', '  ".go-arch-lint.yml",\n' + line)
        self._append(self.template, "stacks/go/.golangci.yml", "# template\n")
        self.assertEqual(self._update(), {})
        self.assertNotIn("# template", self._read(".golangci.yml"))

    def test_project_can_move_a_file_to_update(self) -> None:
        self._create_project()
        line = '  ".go-arch-lint.yml",\n'
        self._replace(self.project, manifest.PROJECT_PATH, line, "")
        self._replace(self.project, manifest.PROJECT_PATH, '  ".golangci.yml",\n', line + '  ".golangci.yml",\n')
        self._append(self.template, "stacks/go/.go-arch-lint.yml", "# template\n")
        self.assertEqual(self._update(), {".go-arch-lint.yml": "updated"})

    def test_adds_new_template_files(self) -> None:
        self._create_project()
        self._write(self.template, "work/ideas/README.md", "# Ideas\n")
        self._replace(
            self.template, manifest.DEFAULTS_PATH,
            '  "work/issues/README.md",\n', '  "work/ideas/README.md",\n  "work/issues/README.md",\n',
        )
        self.assertEqual(self._update(), {"work/ideas/README.md": "added"})
        self.assertEqual(self._read("work/ideas/README.md"), "# Ideas\n")
        self.assertIn("work/ideas/README.md", self._project_list()["shared"].update)
        self.assertEqual(self._update(), {})

    def test_keeps_the_projects_own_file_when_the_template_adds_the_same_path(self) -> None:
        self._create_project()
        self._write(self.project, ".mise/tasks/audit.py", "# mine\n")
        self._write(self.template, "stacks/go/.mise/tasks/audit.py", "# template\n")
        self._replace(
            self.template, manifest.DEFAULTS_PATH,
            '  ".mise/tasks/deadcode.py",\n', '  ".mise/tasks/audit.py",\n  ".mise/tasks/deadcode.py",\n',
        )
        self.assertEqual(self._update(), {".mise/tasks/audit.py": "kept"})
        self.assertEqual(self._read(".mise/tasks/audit.py"), "# mine\n")
        self.assertIn(".mise/tasks/audit.py", self._project_list()["go"].keep)
        self.assertEqual(self._update(), {})

    def test_does_not_add_new_keep_files_records_or_other_stacks(self) -> None:
        self._create_project()
        before = list_files(self.project)
        self._write(self.template, "docs/principles/new.md", "# New\n")
        self._replace(
            self.template, manifest.DEFAULTS_PATH,
            '  "docs/principles/README.md",\n', '  "docs/principles/README.md",\n  "docs/principles/new.md",\n',
        )
        self._write(self.template, "work/studies/internal/README.md", "# Internal\n")
        self._append(self.template, "stacks/phoenix/.mise/conf.d/phoenix.toml", "# new\n")
        self.assertEqual(self._update(), {})
        self.assertEqual(list_files(self.project), before)

    def test_reports_files_that_left_the_template(self) -> None:
        self._create_project()
        (self.template / "stacks/go/.mise/tasks/deadcode.py").unlink()
        self._replace(self.template, manifest.DEFAULTS_PATH, '  ".mise/tasks/deadcode.py",\n', "")
        # Still in the root of the template, but no longer meant for projects.
        self._replace(self.template, manifest.DEFAULTS_PATH, '  "CLAUDE.md",\n', "")
        self._append(self.template, "CLAUDE.md", "tool only\n")
        self.assertEqual(self._update(), {".mise/tasks/deadcode.py": "gone", "CLAUDE.md": "gone"})
        self.assertTrue((self.project / ".mise/tasks/deadcode.py").is_file())
        self.assertNotIn("tool only", self._read("CLAUDE.md"))
        self.assertEqual(git_fixture.git(self.project, "status", "--porcelain"), "")

    def test_empty_section_adds_a_stack(self) -> None:
        self._create_project()
        self._write(self.template, "stacks/extra/extra.txt", "extra\n")
        self._append(self.template, manifest.DEFAULTS_PATH, '\n[extra]\nupdate = ["extra.txt"]\nkeep = []\n')
        self._append(self.project, manifest.PROJECT_PATH, "\n[extra]\nupdate = []\nkeep = []\n")
        self.assertEqual(self._update(), {"extra.txt": "added"})
        self.assertEqual(self._read("extra.txt"), "extra\n")

    @unittest.skipIf(sys.platform == "win32", "permissions are POSIX-only")
    def test_restores_the_executable_bit(self) -> None:
        self._create_project()
        (self.project / ".mise/tasks/test.py").chmod(0o644)
        self.assertEqual(self._update(), {".mise/tasks/test.py": "updated"})
        self.assertTrue(os.access(self.project / ".mise/tasks/test.py", os.X_OK))

    def _assert_refused(self, message: str) -> None:
        self._append(self.template, "AGENTS.md", "- New rule.\n")
        git_fixture.commit_all(self.template, "change")
        before = git_fixture.git(self.project, "status", "--porcelain")
        error = io.StringIO()
        with contextlib.redirect_stderr(error):
            self.assertEqual(update.main([str(self.project)], template_root=self.template), 1)
        self.assertTrue(error.getvalue().startswith("update-template: "), error.getvalue())
        self.assertIn(message, error.getvalue())
        self.assertEqual(git_fixture.git(self.project, "status", "--porcelain"), before)
        self.assertNotIn("New rule", self._read("AGENTS.md"))

    def test_refuses_uncommitted_changes(self) -> None:
        self._create_project()
        self._write(self.project, "notes.txt", "mine\n")
        self._assert_refused("commit or stash")

    def test_refuses_unknown_section(self) -> None:
        self._create_project()
        self._append(self.project, manifest.PROJECT_PATH, "\n[rust]\nupdate = []\nkeep = []\n")
        git_fixture.commit_all(self.project, "rust")
        self._assert_refused("[rust]")

    def test_refuses_invalid_file_list(self) -> None:
        self._create_project()
        self._append(self.project, manifest.PROJECT_PATH, "[broken\n")
        git_fixture.commit_all(self.project, "broken")
        self._assert_refused("invalid TOML")

    def test_refuses_files_that_init_builds(self) -> None:
        self._create_project()
        self._replace(
            self.project, manifest.PROJECT_PATH,
            '[common]\nupdate = []\nkeep = [\n  ".gitattributes",\n  ".gitignore",\n',
            '[common]\nupdate = [\n  ".gitignore",\n]\nkeep = [\n  ".gitattributes",\n',
        )
        git_fixture.commit_all(self.project, "ignore")
        self._assert_refused("must be under 'keep'")

    @unittest.skipIf(sys.platform == "win32", "links need extra rights on Windows")
    def test_refuses_links(self) -> None:
        self._create_project()
        (self.project / "AGENTS.md").rename(self.project / "RULES.md")
        (self.project / "AGENTS.md").symlink_to("RULES.md")
        git_fixture.commit_all(self.project, "link")
        self._assert_refused("is a link")


class StarterTest(unittest.TestCase):
    """Verify the task that projects run. It starts update.py from a clone."""

    def _run(self, project: Path, **variables: str) -> subprocess.CompletedProcess[str]:
        environment = {
            **os.environ,
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "MISE_PROJECT_ROOT": str(project),
            **variables,
        }
        return subprocess.run(
            [sys.executable, "-B", str(project / ".mise/tasks/update-template.py")],
            cwd=project, env=environment, check=False, capture_output=True, text=True, encoding="utf-8",
        )

    def test_updates_the_project_from_a_clone(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            template, project = Path(tmp) / "template", Path(tmp) / "project"
            for root in (template, project):
                git_fixture.copy_template(root)
            init.init_project(project, ["go"], TEMPLATE_REPO)
            git_fixture.commit_all(project, "init")
            variables = {"TEMPLATE_REPO": template.as_uri(), "TEMPLATE_BRANCH": "main"}

            result = self._run(project, **variables)
            self.assertEqual((result.returncode, result.stderr), (0, ""))
            self.assertIn("nothing to update", result.stdout)

            for path in ("AGENTS.md", ".mise/tasks/update-template.py"):
                with (template / path).open("a", encoding="utf-8", newline="\n") as file:
                    file.write("# new\n")
            git_fixture.commit_all(template, "change")
            result = self._run(project, **variables)
            self.assertEqual((result.returncode, result.stderr), (0, ""))
            self.assertIn("updated  AGENTS.md", result.stdout)
            self.assertIn("git diff", result.stdout)
            self.assertEqual(
                git_fixture.git(project, "status", "--porcelain").split(),
                ["M", ".mise/tasks/update-template.py", "M", "AGENTS.md"],
            )

    def test_stops_before_cloning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            git_fixture.copy_template(project)
            result = self._run(project, TEMPLATE_REPO="file:///does/not/exist", TEMPLATE_BRANCH="main")
            self.assertEqual(result.returncode, 1)
            self.assertIn(".mise/template.toml is missing", result.stderr)

            init.init_project(project, ["go"], TEMPLATE_REPO)
            result = self._run(project, TEMPLATE_REPO="", TEMPLATE_BRANCH="main")
            self.assertEqual(result.returncode, 1)
            self.assertIn("TEMPLATE_REPO", result.stderr)

    def test_reports_a_failed_clone(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            git_fixture.copy_template(project)
            init.init_project(project, ["go"], TEMPLATE_REPO)
            missing = (Path(tmp) / "missing").as_uri()
            result = self._run(project, TEMPLATE_REPO=missing, TEMPLATE_BRANCH="main")
            self.assertEqual(result.returncode, 1)
            self.assertIn("update-template: cannot clone", result.stderr)
            self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()

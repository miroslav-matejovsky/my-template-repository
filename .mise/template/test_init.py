"""Tests that build a project for every stack and inspect the result."""

import contextlib
import io
import os
from pathlib import Path
import re
import sys
import tempfile
import tomllib
import unittest
from unittest import mock

import check
import git_fixture
import init
import manifest
from repository import list_files

TEMPLATE_REPO = "https://github.com/example/tool.git"
DEFAULTS = manifest.load_manifest(git_fixture.TOOL_ROOT / manifest.DEFAULTS_PATH)
STACKS = [name for name in DEFAULTS if name not in (manifest.SHARED, manifest.COMMON)]
MARKDOWN_LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


class ProjectTest(unittest.TestCase):
    """Verify the files of a new project for every stack."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls._folder.cleanup)
        cls.projects: dict[str, Path] = {}
        for stack in STACKS:
            root = Path(cls._folder.name) / f"my-{stack}"
            git_fixture.copy_template(root)
            init.init_project(root, [stack], TEMPLATE_REPO)
            cls.projects[stack] = root

    def test_markdown_links_point_to_existing_files(self) -> None:
        for stack, root in self.projects.items():
            for path in list_files(root):
                if not path.endswith(".md"):
                    continue
                for link in MARKDOWN_LINK.findall((root / path).read_text(encoding="utf-8")):
                    if "://" not in link:
                        with self.subTest(stack=stack, file=path, link=link):
                            self.assertTrue((root / path).parent.joinpath(link).exists())

    def test_text_does_not_mention_tool_files(self) -> None:
        for stack, root in self.projects.items():
            for path in list_files(root):
                if path.endswith((".md", ".toml", ".py")):
                    text = (root / path).read_text(encoding="utf-8")
                    for word in ("stacks/", "outdated-stacks", "template-check"):
                        with self.subTest(stack=stack, file=path, word=word):
                            self.assertNotIn(word, text)

    def test_everyday_files_do_not_mention_the_template(self) -> None:
        """Only the update mechanism itself may know that a template exists."""
        mechanism = {manifest.PROJECT_PATH, ".mise/conf.d/00-shared.toml", ".mise/tasks/update-template.py"}
        for stack, root in self.projects.items():
            for path in list_files(root):
                if path in mechanism or (root / path).is_symlink():
                    continue
                text = (root / path).read_text(encoding="utf-8")
                if path == ".mise/tasks/README.md":
                    text = text.replace("`update-template`", "").replace(f"`{manifest.PROJECT_PATH}`", "")
                with self.subTest(stack=stack, file=path):
                    self.assertNotRegex(text, r"(?i)\btemplate\b")

    def test_files_match_the_file_list(self) -> None:
        for stack, root in self.projects.items():
            with self.subTest(stack):
                sections = manifest.load_manifest(root / manifest.PROJECT_PATH)
                listed = {path for section in sections.values() for path in section.files}
                self.assertEqual(sorted(listed | {manifest.PROJECT_PATH}), list_files(root))
                self.assertFalse((root / "docs" / "tooling.md").exists())
                for name, section in sections.items():
                    self.assertEqual(sorted(section.update), sorted(DEFAULTS[name].update))
                    self.assertEqual(sorted(section.keep), sorted(DEFAULTS[name].keep))

    def test_configuration_files_are_valid(self) -> None:
        for stack, root in self.projects.items():
            for path in list_files(root):
                with self.subTest(stack=stack, file=path):
                    if path.endswith(".toml"):
                        tomllib.loads((root / path).read_text(encoding="utf-8"))
                    elif path.endswith((".json", ".jsonc")):
                        check.read_json(root / path)

    @unittest.skipIf(sys.platform == "win32", "permissions and links are POSIX-only")
    def test_tasks_are_executable_and_skills_are_linked(self) -> None:
        for stack, root in self.projects.items():
            with self.subTest(stack):
                for task in (root / ".mise" / "tasks").glob("*.py"):
                    self.assertTrue(os.access(task, os.X_OK), task)
                self.assertEqual(os.readlink(root / ".claude" / "skills"), "../.agents/skills")
                self.assertTrue((root / ".claude" / "skills" / stack / "SKILL.md").is_file())

    def test_setup_tool_is_gone(self) -> None:
        for stack, root in self.projects.items():
            with self.subTest(stack):
                self.assertFalse((root / ".mise" / "template").exists())
                self.assertFalse((root / "stacks").exists())

    def test_starters_belong_to_the_project(self) -> None:
        for stack, root in self.projects.items():
            with self.subTest(stack):
                readme = (root / "README.md").read_text(encoding="utf-8")
                self.assertTrue(readme.startswith(f"# my-{stack}\n"), readme)
                self.assertNotIn("{{", readme)
                self.assertNotRegex((root / ".todo").read_text(encoding="utf-8"), r"(?m)^\s*[-*] ")

    def test_secrets_are_ignored_and_line_endings_fixed(self) -> None:
        for stack, root in self.projects.items():
            with self.subTest(stack):
                ignored = git_fixture.git(
                    root, "check-ignore", ".env", ".env.local", ".env.example", ".mise/config.local.toml",
                    ".test-results/unit.log",
                ).split()
                self.assertEqual(
                    ignored, [".env", ".env.local", ".mise/config.local.toml", ".test-results/unit.log"],
                )
                attributes = (root / ".gitattributes").read_text(encoding="utf-8").splitlines()
                self.assertIn("* text=auto eol=lf", attributes)

    def test_ignore_file_joins_common_and_stack(self) -> None:
        for stack, root in self.projects.items():
            with self.subTest(stack):
                self.assertEqual(
                    list(manifest.load_manifest(root / manifest.PROJECT_PATH)), ["shared", "common", stack],
                )
                parts = [
                    manifest.source_path(git_fixture.TOOL_ROOT, name, ".gitignore").read_text(encoding="utf-8")
                    for name in ("common", stack)
                ]
                self.assertEqual((root / ".gitignore").read_text(encoding="utf-8"), "\n".join(parts))

    def test_phoenix_ignores_generated_files_only(self) -> None:
        """The project keeps its own .gitignore, so it must cover the one from mix phx.new."""
        generated = [
            "_build/x", "cover/x", "deps/x", "doc/x", ".fetch", "erl_crash.dump", "x.ez", "tmp/x", "app-0.1.0.tar",
            "priv/static/assets/x", "priv/static/cache_manifest.json", "npm-debug.log", "assets/node_modules/x",
            "app_dev.db", "app_dev.db-shm", "app_dev.db-wal",
        ]
        # mix phx.gen.release writes the scripts that a deployment starts.
        committed = ["rel/overlays/bin/server", "rel/overlays/bin/migrate.bat", "lib/app/doc/x.ex", "priv/static/robots.txt"]
        ignored = git_fixture.git(self.projects["phoenix"], "check-ignore", *generated, *committed).split()
        self.assertEqual(ignored, generated)

    def test_astro_versions_agree(self) -> None:
        """`outdated-stacks --bump` raises only the versions in the mise file."""
        root = self.projects["astro"]
        tools = tomllib.loads((root / ".mise/conf.d/astro.toml").read_text(encoding="utf-8"))["tools"]
        packages = check.read_json(root / "package.json")["devDependencies"]
        schema = check.read_json(root / "biome.jsonc")["$schema"]
        self.assertEqual(schema, f"https://biomejs.dev/schemas/{tools['biome']}/schema.json")
        self.assertEqual(packages["@types/node"].lstrip("^").split(".")[0], tools["node"].split(".")[0])

    def test_astro_formatter_leaves_shared_files_alone(self) -> None:
        """Biome formats JSON and Markdown too. It must not change files that updates replace."""
        includes = check.read_json(self.projects["astro"] / "biome.jsonc")["files"]["includes"]
        self.assertEqual(includes, ["**", "!.*", "!**/*.md"])
        formatted = (".css", ".html", ".js", ".json", ".jsonc", ".ts", ".yaml", ".yml")
        for name in (manifest.SHARED, manifest.COMMON):
            for path in DEFAULTS[name].files:
                with self.subTest(path):
                    self.assertTrue(path.startswith(".") or not path.endswith(formatted))

    def test_ignore_rules_fit_the_stack(self) -> None:
        rules = {
            stack: (root / ".gitignore").read_text(encoding="utf-8").splitlines()
            for stack, root in self.projects.items()
        }
        self.assertIn("/_build/", rules["phoenix"])
        self.assertIn("node_modules/", rules["astro"])
        self.assertNotIn("/_build/", rules["go"])
        self.assertNotIn("node_modules/", rules["go"])


class SafetyTest(unittest.TestCase):
    """Verify that init stops before it changes anything."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "project"
        git_fixture.copy_template(self.root)

    def _assert_refused(self, stacks: list[str], message: str) -> None:
        before = {path: (self.root / path).lstat().st_mtime_ns for path in list_files(self.root)}
        with self.assertRaisesRegex(ValueError, message):
            init.init_project(self.root, stacks, TEMPLATE_REPO)
        after = {path: (self.root / path).lstat().st_mtime_ns for path in list_files(self.root)}
        self.assertEqual(before, after)

    def test_refuses_to_run_in_the_tool_repository(self) -> None:
        for url in ("git@github.com:example/tool.git", "https://github.com/Example/tool"):
            with self.subTest(url):
                git_fixture.git(self.root, "remote", "add", "origin", url)
                self._assert_refused(["go"], "origin is the template")
                git_fixture.git(self.root, "remote", "remove", "origin")

    def test_refuses_uncommitted_changes(self) -> None:
        (self.root / "notes.txt").write_text("mine\n", encoding="utf-8")
        self._assert_refused(["go"], "commit or stash")

    def test_refuses_missing_unknown_and_conflicting_stacks(self) -> None:
        self._assert_refused([], "name a stack")
        self._assert_refused(["rust"], "unknown stack 'rust'")
        self._assert_refused(["go", "phoenix"], r"\.mise/tasks/test\.py")

    def test_accepts_another_origin_and_keeps_ignored_files(self) -> None:
        git_fixture.git(self.root, "remote", "add", "origin", "git@github.com:example/project.git")
        private = self.root / ".mise" / "config.local.toml"
        private.write_text("[env]\n", encoding="utf-8")
        cache = self.root / ".mise" / "template" / "__pycache__" / "init.pyc"
        cache.parent.mkdir()
        cache.write_bytes(b"cache")
        init.init_project(self.root, ["go"], TEMPLATE_REPO)
        self.assertTrue(private.is_file())
        self.assertFalse((self.root / ".mise" / "template").exists())


class RepositoryIdTest(unittest.TestCase):
    """Verify that different addresses of one repository are equal."""

    def test_ssh_and_https_forms_are_equal(self) -> None:
        for url in (
            "git@github.com:owner/name.git",
            "ssh://git@github.com/owner/name.git",
            "https://github.com/owner/name",
            "https://user@github.com/owner/name.git/",
            "https://GitHub.com/Owner/Name.git",
        ):
            with self.subTest(url):
                self.assertEqual(init.repository_id(url), "github.com/owner/name")

    def test_other_repositories_differ(self) -> None:
        self.assertNotEqual(
            init.repository_id("git@github.com:owner/name.git"),
            init.repository_id("git@github.com:owner/name-2.git"),
        )
        self.assertEqual(init.repository_id("/srv/git/name"), "/srv/git/name")


class MainTest(unittest.TestCase):
    """Verify the command line: messages and exit codes."""

    def _run(self, root: Path, *args: str, repo: str = TEMPLATE_REPO) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        environment = {"MISE_PROJECT_ROOT": str(root), "TEMPLATE_REPO": repo}
        with (
            mock.patch.dict(os.environ, environment),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = init.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_success_and_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            git_fixture.copy_template(root)
            code, _, err = self._run(root, "go", repo="")
            self.assertEqual(code, 1)
            self.assertIn("init: TEMPLATE_REPO is not set", err)
            code, _, err = self._run(root)
            self.assertEqual(code, 1)
            self.assertIn("init: name a stack", err)
            code, out, err = self._run(root, "phoenix")
            self.assertEqual((code, err), (0, ""))
            self.assertIn("project created for phoenix\n", out)
            self.assertIn(manifest.PROJECT_PATH, out)


if __name__ == "__main__":
    unittest.main()

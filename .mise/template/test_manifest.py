"""Unit tests for the file list in stacks/template.toml."""

from pathlib import Path
import tempfile
import unittest

import git_fixture
import manifest


class LoadManifestTest(unittest.TestCase):
    """Verify that invalid file lists are rejected with a useful message."""

    def _load(self, text: str) -> dict[str, manifest.Section]:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "template.toml"
            path.write_text(text, encoding="utf-8")
            return manifest.load_manifest(path)

    def test_loads_sections_in_file_order(self) -> None:
        sections = self._load(
            '[shared]\nupdate = ["AGENTS.md"]\nkeep = ["LICENSE"]\n'
            '[phoenix]\nrequires = ["elixir"]\nupdate = []\nkeep = []\n'
        )
        self.assertEqual(list(sections), ["shared", "phoenix"])
        self.assertEqual(sections["shared"].update, ("AGENTS.md",))
        self.assertEqual(sections["shared"].keep, ("LICENSE",))
        self.assertEqual(sections["shared"].requires, ())
        self.assertEqual(sections["phoenix"].requires, ("elixir",))

    def test_rejects_invalid_content(self) -> None:
        cases = {
            "broken TOML": ("[go\n", "invalid TOML"),
            "top-level value": ("x = 1\n", "x"),
            "unknown key": ("[go]\nupdate = []\nkeep = []\nskip = []\n", "skip"),
            "missing list": ("[go]\nupdate = []\n", "keep"),
            "not a list": ('[go]\nupdate = "a"\nkeep = []\n', "update"),
            "not a string": ("[go]\nupdate = [1]\nkeep = []\n", "update"),
            "empty path": ('[go]\nupdate = [""]\nkeep = []\n', "path"),
            "absolute path": ('[go]\nupdate = ["/etc/hosts"]\nkeep = []\n', "/etc/hosts"),
            "drive path": ('[go]\nupdate = ["C:/x"]\nkeep = []\n', "C:/x"),
            "parent path": ('[go]\nupdate = ["../x"]\nkeep = []\n', "../x"),
            "not normalized": ('[go]\nupdate = ["a/./b"]\nkeep = []\n', "a/./b"),
            "backslash": ("[go]\nupdate = ['a\\b']\nkeep = []\n", r"a\b"),
            "built by init": ('[go]\nupdate = [".gitignore"]\nkeep = []\n', ".gitignore"),
            "listed twice": ('[go]\nupdate = ["a"]\nkeep = ["a"]\n', "twice"),
        }
        for name, (text, expected) in cases.items():
            with self.subTest(name):
                with self.assertRaises(manifest.ManifestError) as caught:
                    self._load(text)
                self.assertIn(expected, str(caught.exception))
                self.assertIn("template.toml", str(caught.exception))

    def test_missing_file_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(manifest.ManifestError, "missing"):
                manifest.load_manifest(Path(tmp) / "template.toml")


class SourcePathTest(unittest.TestCase):
    """Verify where the files of a section come from."""

    def test_shared_files_are_in_the_root_and_others_in_stacks(self) -> None:
        root = Path("tool")
        self.assertEqual(manifest.source_path(root, "shared", "work/README.md"), root / "work/README.md")
        self.assertEqual(manifest.source_path(root, "go", ".golangci.yml"), root / "stacks/go/.golangci.yml")


class ResolveSectionsTest(unittest.TestCase):
    """Verify which sections a project gets."""

    EMPTY = manifest.Section(update=(), keep=())
    SECTIONS = {
        "shared": EMPTY,
        "common": EMPTY,
        "elixir": EMPTY,
        "phoenix": manifest.Section(update=(), keep=(), requires=("elixir",)),
    }

    def test_required_stack_comes_first_and_only_once(self) -> None:
        expected = ["shared", "common", "elixir", "phoenix"]
        self.assertEqual(manifest.resolve_sections(self.SECTIONS, ["phoenix"]), expected)
        self.assertEqual(manifest.resolve_sections(self.SECTIONS, ["elixir", "phoenix"]), expected)

    def test_rejects_missing_and_unknown_stacks(self) -> None:
        for stacks in ([], ["rust"], ["shared"], ["common"]):
            with self.subTest(stacks), self.assertRaisesRegex(manifest.ManifestError, "elixir, phoenix"):
                manifest.resolve_sections(self.SECTIONS, stacks)


class FormatManifestTest(unittest.TestCase):
    """Verify the file list written into a project."""

    def test_output_is_sorted_and_loads_again(self) -> None:
        sections = {
            "shared": manifest.Section(update=("b", "a"), keep=()),
            "phoenix": manifest.Section(update=(), keep=('odd "name"',), requires=("elixir",)),
        }
        text = manifest.format_manifest(sections)
        self.assertTrue(text.startswith("# Files this project got from the template.\n"))
        self.assertIn('[shared]\nupdate = [\n  "a",\n  "b",\n]\nkeep = []\n', text)
        self.assertNotIn("requires", text)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "template.toml"
            path.write_text(text, encoding="utf-8")
            loaded = manifest.load_manifest(path)
        self.assertEqual(loaded["shared"].update, ("a", "b"))
        self.assertEqual(loaded["phoenix"].keep, ('odd "name"',))


class CheckManifestTest(unittest.TestCase):
    """Verify that the file list matches the files on disk."""

    def _build(self, root: Path, text: str) -> None:
        (root / "stacks" / "go").mkdir(parents=True)
        (root / "stacks" / "go" / "a.txt").write_text("a\n", encoding="utf-8")
        (root / "stacks" / "README.md").write_text("# Stacks\n", encoding="utf-8")
        (root / "AGENTS.md").write_text("# Rules\n", encoding="utf-8")
        (root / "stacks" / "template.toml").write_text(text, encoding="utf-8")
        git_fixture.init_repo(root)

    def test_tool_repository_is_consistent(self) -> None:
        self.assertEqual(manifest.check_manifest(git_fixture.TOOL_ROOT), [])

    def test_reports_each_problem_with_its_path(self) -> None:
        shared = '[shared]\nupdate = ["AGENTS.md"]\nkeep = []\n'
        go = '[go]\nupdate = ["a.txt"]\nkeep = []\n'
        cases = {
            "valid": (shared + go, None),
            "folder without section": (shared, "stacks/go"),
            "section without folder": (shared + go + "[rust]\nupdate = []\nkeep = []\n", "[rust]"),
            "unlisted stack file": (shared + "[go]\nupdate = []\nkeep = []\n", "stacks/go/a.txt"),
            "missing stack file": (shared + '[go]\nupdate = ["a.txt", "b.txt"]\nkeep = []\n', "stacks/go/b.txt"),
            "missing shared file": ('[shared]\nupdate = ["CLAUDE.md"]\nkeep = []\n' + go, "CLAUDE.md"),
            "no shared section": (go, "[shared]"),
            "unknown requirement": (
                shared + '[go]\nrequires = ["elixir"]\nupdate = ["a.txt"]\nkeep = []\n', "elixir",
            ),
            "invalid list": ("[shared]\n", "update"),
        }
        for name, (text, expected) in cases.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self._build(root, text)
                errors = manifest.check_manifest(root)
                if expected is None:
                    self.assertEqual(errors, [])
                else:
                    self.assertEqual(len(errors), 1, errors)
                    self.assertIn(expected, errors[0])

    def test_reports_listed_file_hidden_by_gitignore(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._build(
                root,
                '[shared]\nupdate = ["AGENTS.md"]\nkeep = []\n'
                '[go]\nupdate = ["a.txt", "bin/tool"]\nkeep = []\n',
            )
            (root / ".gitignore").write_text("bin/\n", encoding="utf-8")
            (root / "stacks" / "go" / "bin").mkdir()
            (root / "stacks" / "go" / "bin" / "tool").write_text("x\n", encoding="utf-8")
            errors = manifest.check_manifest(root)
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("stacks/go/bin/tool", errors[0])
            self.assertIn("ignored", errors[0])


if __name__ == "__main__":
    unittest.main()

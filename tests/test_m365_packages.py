import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import ROOT, build, package_files
from mock_release import simulate


class M365Package(unittest.TestCase):
    def test_packages_contain_exact_tracked_resources_and_no_other_plugins(self):
        wrappers = sorted(path for path in (ROOT / "m365").iterdir() if path.is_dir())
        self.assertEqual({path.name for path in wrappers}, {
            "technical-writing", "de-slop", "github-writer", "git-code-review",
            "visor", "ti-2026-fantasy-advisor",
        })
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            info = build(output=output)
            self.assertEqual(len(info["packages"]), len(wrappers))
            self.assertEqual(len({entry["appId"] for entry in info["packages"]}), len(wrappers))
            for wrapper, entry in zip(wrappers, info["packages"]):
                source = ROOT / "plugins" / wrapper.name
                tracked = subprocess.check_output(
                    ["git", "-C", str(source), "ls-files", "-z", "--", f"skills/{wrapper.name}/"],
                    encoding="utf-8",
                ).split("\0")
                with self.subTest(plugin=wrapper.name), ZipFile(output / entry["file"]) as archive:
                    expected = {"manifest.json", "color.png", "outline.png"}
                    for name in filter(None, tracked):
                        expected.add(name)
                        self.assertEqual(archive.read(name), (source / name).read_bytes())
                    self.assertEqual(set(archive.namelist()), expected)
                    companions = [name for name in tracked if name and not name.endswith("/SKILL.md")]
                    self.assertLessEqual(len(companions), 20)
                    self.assertTrue(all(archive.getinfo(name).file_size <= 5_000_000 for name in companions))
                    self.assertLessEqual(sum(archive.getinfo(name).file_size for name in companions), 10_000_000)
                self.assertEqual(json.loads((wrapper / "manifest.json").read_text())["id"], entry["appId"])
            self.assertFalse(simulate(output)["promotionAuthorized"])
            self.assertEqual(build(output=output), info)
            package = output / info["packages"][0]["file"]
            package.write_bytes(package.read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                simulate(output)

    def test_untracked_and_ignored_resources_are_excluded_but_edits_are_preserved(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, wrapper, skill = self.fixture(temporary)
            (root / ".gitignore").write_text("__pycache__/\n")
            (skill / "__pycache__").mkdir()
            (skill / "__pycache__/helper.pyc").write_bytes(b"cache")
            (skill / "credentials.json").write_text('{"token": "not-a-real-secret"}')
            (skill / "SKILL.md").write_bytes(b"current working tree bytes\n")
            _, files = package_files(root, wrapper)
            self.assertEqual(set(files), {"manifest.json", "color.png", "outline.png", "skills/example/SKILL.md"})
            self.assertEqual(files["skills/example/SKILL.md"], b"current working tree bytes\n")
            subprocess.run(["git", "-C", str(root), "update-index", "--force-remove", "plugins/example/skills/example/SKILL.md"], check=True)
            with self.assertRaisesRegex(ValueError, "Missing tracked SKILL.md"):
                package_files(root, wrapper)

    def test_companion_limits_are_enforced(self):
        cases = (
            (20, 1, None), (21, 1, "maximum 20"),
            (1, 5_000_000, None), (1, 5_000_001, "exceeds 5 MB"),
            (2, 5_000_000, None), (3, 4_000_000, "exceeds 10 MB"),
        )
        for count, size, error in cases:
            with self.subTest(count=count, size=size), tempfile.TemporaryDirectory() as temporary:
                root, wrapper, skill = self.fixture(temporary)
                for index in range(count):
                    (skill / f"reference-{index}.txt").write_bytes(b"x" * size)
                subprocess.run(["git", "-C", str(root), "add", "plugins"], check=True)
                if error:
                    with self.assertRaisesRegex(ValueError, error):
                        package_files(root, wrapper)
                else:
                    package_files(root, wrapper)

    def test_tracked_resource_through_symlinked_directory_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, wrapper, skill = self.fixture(temporary)
            references = skill / "references"
            references.mkdir()
            (references / "guide.md").write_text("tracked reference\n")
            subprocess.run(["git", "-C", str(root), "add", "plugins"], check=True)
            original = skill / "original-references"
            references.rename(original)
            try:
                references.symlink_to(original, target_is_directory=True)
            except OSError as error:
                self.skipTest(f"Directory symlinks unavailable: {error}")
            with self.assertRaisesRegex(ValueError, "Linked package path"):
                package_files(root, wrapper)

    def fixture(self, temporary):
        root = Path(temporary)
        wrapper = root / "m365/example"
        wrapper.mkdir(parents=True)
        wrapper.joinpath("manifest.json").write_text(json.dumps({
            "version": "1.0.0", "agentSkills": [{"folder": "skills/example"}]
        }))
        source = root / "plugins/example"
        skill = source / "skills/example"
        skill.mkdir(parents=True)
        source.joinpath("plugin.json").write_text('{"version": "1.0.0"}')
        skill.joinpath("SKILL.md").write_text("tracked skill\n")
        subprocess.run(["git", "init", "--quiet", str(root)], check=True)
        subprocess.run(["git", "-C", str(root), "add", "plugins"], check=True)
        return root, wrapper, skill

    def test_mock_rejects_artifact_path_escape(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            (output / "build-info.json").write_text(json.dumps({
                "packages": [{"file": "../outside.zip"}]
            }))
            with self.assertRaisesRegex(ValueError, "Unsafe package path"):
                simulate(output)


if __name__ == "__main__":
    unittest.main()

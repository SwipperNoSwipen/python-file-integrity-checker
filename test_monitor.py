"""Tests use a temporary directory, not the user's own files."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from monitor import create_baseline, verify_integrity, hash_file


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.folder = self.root / "target"
        self.folder.mkdir()
        self.baseline = self.root / "baseline.json"
        self.report = self.root / "report.txt"
        for name in ("modify.txt", "delete.txt", "keep.txt"):
            (self.folder / name).write_text("original\n", encoding="utf-8")

    def create(self):
        return create_baseline(self.folder, self.baseline, self.report)

    def check(self):
        return verify_integrity(self.folder, self.baseline, self.report)[0]

    def test_known_hash(self):
        self.assertEqual(hash_file(self.folder / "keep.txt"), hashlib.sha256(b"original\n").hexdigest())

    def test_unchanged(self):
        self.create()
        result = self.check()
        self.assertEqual(result, {"added": [], "modified": [], "deleted": [],
                                  "unchanged": ["delete.txt", "keep.txt", "modify.txt"]})

    def test_added_modified_deleted(self):
        self.create()
        original = self.baseline.read_bytes()
        (self.folder / "new.txt").write_text("new", encoding="utf-8")
        (self.folder / "modify.txt").write_text("modified", encoding="utf-8")
        (self.folder / "delete.txt").unlink()
        result = self.check()
        self.assertEqual(result, {"added": ["new.txt"], "modified": ["modify.txt"],
                                  "deleted": ["delete.txt"], "unchanged": ["keep.txt"]})
        self.assertEqual(self.baseline.read_bytes(), original)
        self.assertIn("Total detected changes: 3", self.report.read_text())

    def test_baseline_overwrite_blocked(self):
        self.create()
        with self.assertRaises(FileExistsError):
            self.create()

    def test_output_inside_target_blocked(self):
        with self.assertRaises(ValueError):
            create_baseline(self.folder, self.folder / "baseline.json", self.report)

    def test_wrong_folder_blocked(self):
        self.create()
        other = self.root / "other"
        other.mkdir()
        with self.assertRaises(ValueError):
            verify_integrity(other, self.baseline, self.report)

    def test_nested_file(self):
        nested = self.folder / "nested"
        nested.mkdir()
        (nested / "notes.txt").write_text("nested", encoding="utf-8")
        self.assertIn("nested/notes.txt", self.create()["files"])


if __name__ == "__main__":
    unittest.main()

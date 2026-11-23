"""Fast offline tests: run with python -m unittest discover -s tests."""
from pathlib import Path
import tempfile
import unittest
from peach_cli import model


class BuildSafety(unittest.TestCase):
    def test_existing_even_empty_directory_is_never_replaced(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with self.assertRaisesRegex(ValueError, "Destination exists"):
                model.build(folder / "not-read", folder)
            self.assertEqual(list(folder.iterdir()), [])

    def test_refuses_missing_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "unknown" / "child"
            with self.assertRaisesRegex(ValueError, "parent"):
                model.build(folder, folder)
            self.assertFalse(folder.parent.exists())

    def test_corruption_is_not_a_verified_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for filename in model.GOLDEN:
                (folder / filename).write_bytes(b"test")
            with self.assertRaisesRegex(ValueError, "digest"):
                model.verify(folder)
            with self.assertRaisesRegex(ValueError, "header"):
                model.verify(folder, modified=True)

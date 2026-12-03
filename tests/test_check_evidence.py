import tempfile
import unittest
from pathlib import Path

from src import check_evidence


class PathsInMatrix(unittest.TestCase):
    def test_extracts_only_file_like_tokens(self):
        text = "`src/a.py` and `notebook 01` and `outputs/figures/x.png` and `docs/*.md` and `python src/b.py`"
        self.assertEqual(check_evidence.paths_in_matrix(text), ["outputs/figures/x.png", "src/a.py"])


class CheckWithSyntheticRepo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "src").mkdir()
        (self.root / "src/there.py").write_text("")
        self.matrix = self.root / "matrix.md"
        self.matrix.write_text(
            "`src/there.py` `src/gone.py` `outputs/figures/f.png` `docs/AI_REFLECTION.md`", encoding="utf-8"
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_pending_and_generated_are_separated(self):
        missing, pending, skipped = check_evidence.check(self.root, self.matrix)
        self.assertEqual(missing, ["src/gone.py"])
        self.assertEqual(pending, ["docs/AI_REFLECTION.md"])
        self.assertEqual(skipped, ["outputs/figures/f.png"])

    def test_generated_flag_requires_generated_files(self):
        missing, _, skipped = check_evidence.check(self.root, self.matrix, generated=True)
        self.assertEqual(missing, ["outputs/figures/f.png", "src/gone.py"])
        self.assertEqual(skipped, [])


class RealMatrix(unittest.TestCase):
    def test_all_tracked_paths_in_the_matrix_exist(self):
        missing, _, _ = check_evidence.check()
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()

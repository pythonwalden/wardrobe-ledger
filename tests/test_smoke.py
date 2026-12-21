from pathlib import Path
import unittest


class ProjectSkeletonTest(unittest.TestCase):
    def test_required_modules_exist(self):
        root = Path(__file__).parents[1]
        for name in ("app.py", "models.py", "db.py", "storage.py", "web.py"):
            self.assertTrue((root / name).exists(), name)


if __name__ == "__main__":
    unittest.main()

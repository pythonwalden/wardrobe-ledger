from pathlib import Path
import unittest


ROOT = Path(__file__).parents[1]


class ScriptTest(unittest.TestCase):
    def test_cmd_wrappers_delegate_to_powershell_implementation(self):
        start = (ROOT / "启动衣物管理.cmd").read_text(encoding="utf-8")
        close = (ROOT / "关闭衣物管理.cmd").read_text(encoding="utf-8")
        self.assertIn("start_manager.ps1", start)
        self.assertIn("stop_manager.ps1", close)

    def test_start_script_uses_desktop_entrypoint(self):
        start = (ROOT / "start_manager.ps1").read_text(encoding="utf-8")
        self.assertIn("desktop_app.py", start)
        self.assertIn("学生衣物管理.exe", start)


if __name__ == "__main__":
    unittest.main()

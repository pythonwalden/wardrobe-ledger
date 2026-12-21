import unittest
from pathlib import Path

import desktop_app


class DesktopEntrypointTest(unittest.TestCase):
    def test_desktop_entrypoint_uses_native_webview_window(self):
        source = Path("desktop_app.py").read_text(encoding="utf-8")
        self.assertIn("webview.create_window", source)
        self.assertIn("webview.start", source)

    def test_build_window_url_uses_ephemeral_local_server_port(self):
        self.assertEqual(
            desktop_app.build_window_url(("127.0.0.1", 43210)),
            "http://127.0.0.1:43210",
        )

    def test_close_callback_shuts_down_server(self):
        class Server:
            def __init__(self):
                self.shutdown_calls = 0

            def shutdown(self):
                self.shutdown_calls += 1

        server = Server()
        callback = desktop_app.make_close_callback(server)
        callback()
        self.assertEqual(server.shutdown_calls, 1)


if __name__ == "__main__":
    unittest.main()

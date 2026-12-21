import sys
import threading
import traceback
from pathlib import Path

import webview

from app import create_app
from web import make_server


def project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def build_window_url(address) -> str:
    host, port = address
    return f"http://{host}:{port}"


def make_close_callback(server):
    def close_server(*_args):
        server.shutdown()

    return close_server


def launch_window(url: str, server) -> None:
    window = webview.create_window(
        "学生衣物管理",
        url,
        width=1280,
        height=820,
        min_size=(960, 640),
        text_select=True,
    )
    window.events.closed += make_close_callback(server)
    webview.start(gui="edgechromium", debug=False)


def main():
    root = project_root()
    log_dir = root / "work"
    log_dir.mkdir(parents=True, exist_ok=True)
    error_log = log_dir / "desktop-error.log"
    repo = server = thread = None
    try:
        data_dir = root / "data"
        repo, photo_root = create_app(data_dir)
        server = make_server("127.0.0.1", 0, repo, photo_root / "photos")
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        launch_window(build_window_url(server.server_address), server)
    except Exception:
        error_log.write_text(traceback.format_exc(), encoding="utf-8")
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, f"程序启动失败，请查看：{error_log}", "学生衣物管理", 0x10)
        except Exception:
            pass
    finally:
        if server is not None:
            make_close_callback(server)()
        if thread is not None:
            thread.join(timeout=3)
        if repo is not None:
            repo.close()
        if server is not None:
            server.server_close()


if __name__ == "__main__":
    main()

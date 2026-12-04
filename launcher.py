import socket
import threading
import time
import webbrowser

from waitress import serve
from app import create_app


def _find_available_port(start_port: int = 5000) -> int:
    for port in range(start_port, start_port + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return start_port


def _open_browser_when_ready(url: str):
    time.sleep(1.2)
    try:
        webbrowser.open(url)
    except Exception:
        pass


def main():
    port = _find_available_port(5000)
    url = f"http://127.0.0.1:{port}"
    app = create_app()

    print("============================================================")
    print("  Intelligent Resume Builder (Offline Local Server)")
    print(f"  Running at: {url}")
    print(f"  Data directory: {app.config['DATA_DIR']}")
    print("  To stop: Press Ctrl+C or click 'Shut Down' in Settings.")
    print("============================================================")

    threading.Thread(target=_open_browser_when_ready, args=(url,), daemon=True).start()
    try:
        serve(app, host="127.0.0.1", port=port, threads=6)
    except KeyboardInterrupt:
        print("\nShutting down Intelligent Resume Builder...")


if __name__ == "__main__":
    main()

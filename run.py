"""Run FactoryIQ with one Python command, without a JavaScript build step."""
from pathlib import Path
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
ENV = BACKEND / ".venv"
PY = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
URL = "http://127.0.0.1:8000"

def execute(*args):
    print(">", *args, flush=True)
    subprocess.run(args, cwd=BACKEND, check=True)

def setup():
    if sys.version_info < (3, 10):
        sys.exit("Please run with Python 3.12.")
    if not (BACKEND / ".env").exists():
        shutil.copyfile(BACKEND / ".env.example", BACKEND / ".env")
    if not PY.exists():
        execute(sys.executable, "-m", "venv", ENV)
    req = BACKEND / "requirements.txt"
    marker = ENV / ".installed"
    if not marker.exists() or marker.read_bytes() != req.read_bytes():
        execute(PY, "-m", "pip", "install", "-r", req)
        marker.write_bytes(req.read_bytes())

def open_browser():
    for _ in range(100):
        try:
            with urllib.request.urlopen(URL, timeout=1) as response:
                if b"FactoryIQ" in response.read():
                    webbrowser.open(URL)
                    return
        except OSError:
            pass
        time.sleep(0.5)

def main():
    setup()
    if "--check" in sys.argv:
        execute(PY, "check.py")
        return
    with socket.socket() as s:
        if s.connect_ex(("127.0.0.1", 8000)) == 0:
            sys.exit("Port 8000 is busy. Stop the old server with Ctrl+C and try again.")
    execute(PY, "init_db.py")
    execute(PY, "seed.py")
    print("Open", URL, "in your browser. Press Ctrl+C to stop.", flush=True)
    threading.Thread(target=open_browser, daemon=True).start()
    execute(PY, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Stopped.")
    except subprocess.CalledProcessError as exc:
        sys.exit(f"Step failed ({exc.returncode}). Check the first error above.")

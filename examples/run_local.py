#!/usr/bin/env python3
"""One command, nothing to sign up for: start a private vault server on this machine, run the
two-session demo against it, stop the server.

    pip install sgit-ai sgraph-ai-app-send "mcp<2"
    python examples/run_local.py

The server keeps its data in a temporary folder, listens on 127.0.0.1 only, and needs an access
token that this script makes, passes on in the environment and never prints.
"""
import os, secrets, socket, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close(); return port


def wait_healthy(url, token, seconds=60):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))   # never through a proxy
    req = urllib.request.Request(f"{url}/api/info/health", headers={"x-sgraph-access-token": token})
    for _ in range(seconds * 2):
        try:
            if opener.open(req, timeout=2).status == 200:
                return True
        except Exception:
            time.sleep(0.5)
    return False


def main():
    work = Path(tempfile.mkdtemp(prefix="shared-vault-"))
    port, token = free_port(), secrets.token_hex(32)
    url = f"http://127.0.0.1:{port}"
    env = dict(os.environ, SEND__STORAGE_MODE="disk", SEND__DISK_PATH=str(work / "server-data"),
               SGRAPH_SEND__ACCESS_TOKEN=token, PORT=str(port))
    log = open(work / "server.log", "w")
    server = subprocess.Popen([sys.executable, "-c",
        "import os, uvicorn\n"
        "from sgraph_ai_app_send__docker.app import create_app\n"
        "uvicorn.run(create_app(), host='127.0.0.1', port=int(os.environ['PORT']), log_level='warning')"],
        env=env, stdout=log, stderr=subprocess.STDOUT)
    try:
        print(f"Local vault server on {url} (data in {work / 'server-data'})")
        if not wait_healthy(url, token):
            print(f"The server did not start; its log is {work / 'server.log'}"); return 1
        demo_env = dict(os.environ, SG_BASE_URL=url, SG_ACCESS_TOKEN=token, DEMO_DIR=str(work / "demo"))
        return subprocess.call([sys.executable, str(HERE / "two_sessions.py")], env=demo_env)
    finally:
        server.terminate(); server.wait(timeout=10); log.close()


if __name__ == "__main__":
    sys.exit(main())

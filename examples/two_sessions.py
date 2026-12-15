#!/usr/bin/env python3
"""Two agent sessions sharing one encrypted, versioned vault: a file handed over with a
message, a manifest, a digest and a receipt written by the receiver.

Each session works in its own empty folder, as two ChatGPT or Claude chats would: they share
no disk and never run at the same time. All they share is the vault.

  designer  writes poster-v1.txt, pushes it with a manifest (bytes + SHA-256),
            and drops a message in the editor's inbox
  editor    (a later session, empty folder) clones only its inbox, reads the message,
            fetches the one file it names, checks the digest, writes its own receipt
  designer  (later again) pulls and sees the receipt

Needs: Python 3.9+, `pip install sgit-ai`, and a vault server: either the local one
(`python examples/local_server.py`, see README) or a hosted one. Settings come from the
environment: SG_BASE_URL (default http://localhost:8080) and SG_ACCESS_TOKEN.
The vault key is passed between sessions through a file with mode 600 and never printed.
"""
import hashlib, json, os, secrets, shutil, subprocess, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path

BASE_URL = os.environ.get("SG_BASE_URL", "http://localhost:8080")
TOKEN = os.environ.get("SG_ACCESS_TOKEN", "")
WORK = Path(os.environ.get("DEMO_DIR") or tempfile.mkdtemp(prefix="shared-vault-demo-"))
KEY_FILE = WORK / "vault.key"          # the shared secret between sessions: mode 600, never printed

ENV = dict(os.environ)
if "localhost" in BASE_URL or "127.0.0.1" in BASE_URL:   # a local server must not go through a proxy
    ENV["NO_PROXY"] = ENV["no_proxy"] = ",".join(filter(None, [ENV.get("NO_PROXY", ""), "localhost", "127.0.0.1"]))


def sgit(*args, cwd=None, stdin=None):
    """Run sgit; stop the demo with its output if it fails. Output is filtered so a key never shows."""
    cmd = ["sgit", "--base-url", BASE_URL] + (["--token", TOKEN] if TOKEN else []) + list(args)
    p = subprocess.run(cmd, cwd=cwd, input=stdin, text=True, capture_output=True, env=ENV)
    out = "\n".join(l for l in (p.stdout + p.stderr).splitlines() if "key" not in l.lower())
    if p.returncode != 0:
        sys.exit(f"sgit {' '.join(args[:2])} failed ({p.returncode}):\n{out}")
    return out


def step(who, text):
    print(f"\n[{who}] {text}")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")


def message_name(sender):
    return f"{now()}__{sender}__{secrets.token_hex(3)}.json"


def clone(folder, path=None):
    """A fresh session: an empty folder, a scoped shallow clone, the key read from the file via stdin."""
    args = ["clone", "--depth", "1"] + (["--path", path] if path else []) + ["-", str(folder)]
    sgit(*args, stdin=KEY_FILE.read_text())


def files_and_bytes(folder):
    fs = [p for p in Path(folder).rglob("*") if p.is_file() and ".sg_vault" not in p.parts]
    return len(fs), sum(p.stat().st_size for p in fs)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    print(f"Working folder: {WORK}\nVault server:   {BASE_URL}")

    # 0. Whoever sets up the team makes the vault: one folder per role, one inbox per role.
    setup = WORK / "setup"
    for role in ("designer", "editor"):
        (setup / "roles" / role).mkdir(parents=True)
        (setup / "inbox" / role).mkdir(parents=True)
        (setup / "inbox" / role / ".keep").write_text("")
        (setup / "roles" / role / "README.md").write_text(f"# {role}\n\nOnly the {role} writes here.\n")
    (setup / "AGENTS.md").write_text(
        "# How to work in this vault\n\n"
        "- Write only in roles/<you>/ and in other roles' inbox/<them>/.\n"
        "- One message is one JSON file: inbox/<to>/<UTC time>__<from>__<random>.json. Never edit one; reply with a new file.\n"
        "- A delivery names the vault path, the bytes and the SHA-256.\n"
        "- The receiver writes the receipt. A sender never acknowledges for someone else.\n"
        "- Never put a vault key, token or private key in a file, a message or a chat.\n")
    step("setup", "creating the vault (roles/, inbox/, AGENTS.md)")
    sgit("init", "--existing", ".", cwd=setup)
    old = os.umask(0o077)
    KEY_FILE.write_text(sgit_key(setup))
    os.umask(old)
    sgit("commit", "team layout", cwd=setup)
    sgit("push", cwd=setup)
    shutil.rmtree(setup)             # the setup machine goes away; only the vault remains

    # 1. Designer session: its own folder, only its own role folder cloned.
    d = WORK / "session-designer"
    step("designer", "new session, empty folder: clone roles/designer only")
    clone(d, "roles/designer")
    poster = d / "roles" / "designer" / "poster-v1.txt"
    poster.write_text("POSTER v1\nHeadline: Shared memory for agents\n" + "x" * 2000 + "\n")
    digest, size = sha256(poster), poster.stat().st_size
    (d / "roles" / "designer" / "poster-v1.manifest.json").write_text(json.dumps(
        {"file": "roles/designer/poster-v1.txt", "bytes": size, "sha256": digest, "version": 1}, indent=1))
    sgit("commit", "designer: poster v1", cwd=d)
    sgit("push", cwd=d)
    print(f"  pushed roles/designer/poster-v1.txt ({size} bytes, sha256 {digest[:16]}...)")

    # The message goes in the editor's inbox. A second short-lived session writes it
    # (any session can: it clones just that inbox).
    m = WORK / "session-designer-msg"
    clone(m, "inbox/editor")
    msg = {"from": "designer", "to": "editor", "task": "review the poster",
           "deliver": {"path": "roles/designer/poster-v1.txt", "bytes": size, "sha256": digest},
           "action": "approve or return with notes", "sent_at": now()}
    name = message_name("designer")
    (m / "inbox" / "editor" / name).write_text(json.dumps(msg, indent=1))
    sgit("commit", "designer -> editor: review poster v1", cwd=m)
    sgit("push", cwd=m)
    print(f"  message: inbox/editor/{name}")

    # 2. Editor session, later, on another machine: empty folder, clone only its inbox.
    e = WORK / "session-editor"
    step("editor", "new session, empty folder: clone inbox/editor only")
    clone(e, "inbox/editor")
    n, b = files_and_bytes(e)
    print(f"  working copy: {n} files, {b} bytes")
    inbox = sorted(p for p in (e / "inbox" / "editor").glob("*.json"))
    task = json.loads(inbox[-1].read_text())
    print(f"  read {inbox[-1].name}: '{task['task']}' -> {task['deliver']['path']}")
    sgit("fetch", task["deliver"]["path"], cwd=e)            # just that one file
    got = e / task["deliver"]["path"]
    ok = got.exists() and got.stat().st_size == task["deliver"]["bytes"] and sha256(got) == task["deliver"]["sha256"]
    print(f"  fetched it: {got.stat().st_size} bytes, digest {'matches' if ok else 'DOES NOT MATCH'}")
    receipt = {"receipt_for": f"inbox/editor/{inbox[-1].name}", "path": task["deliver"]["path"],
               "bytes": got.stat().st_size, "sha256": sha256(got), "verified": ok,
               "decision": "approved" if ok else "rejected: digest mismatch", "by": "editor", "at": now()}
    sgit("fetch", "inbox/designer", cwd=e)       # a scoped clone writes only where it holds: widen to the reply inbox
    rname = message_name("editor")
    (e / "inbox" / "designer" / rname).write_text(json.dumps(receipt, indent=1))
    sgit("commit", "editor: receipt for poster v1", cwd=e)
    sgit("push", cwd=e)
    print(f"  receipt: inbox/designer/{rname}")

    # 3. Designer again, later: a fresh session reads its inbox and finds the receipt.
    d2 = WORK / "session-designer-2"
    step("designer", "a later session: clone inbox/designer, read the receipt")
    clone(d2, "inbox/designer")
    r = json.loads(sorted((d2 / "inbox" / "designer").glob("*.json"))[-1].read_text())
    print(f"  receipt says: {r['decision']} (sha256 {r['sha256'][:16]}..., verified={r['verified']})")

    # 4. What a scoped clone saves: compare with a full clone.
    full = WORK / "full-clone"
    sgit("clone", "-", str(full), stdin=KEY_FILE.read_text())
    print(f"\nFull clone: {files_and_bytes(full)[0]} files, {files_and_bytes(full)[1]} bytes;"
          f" the editor's scoped clone held {n} files, {b} bytes.")
    print("\nDone: two sessions, no shared disk, never running together, one vault, one verified receipt.")
    return 0 if ok else 1


def sgit_key(folder):
    """Read the vault key of a clone without printing it."""
    p = subprocess.run(["sgit", "vault", "show-key"], cwd=folder, text=True, capture_output=True, env=ENV)
    for line in p.stdout.splitlines():
        if line.strip().lower().startswith("vault key:"):
            return line.split(":", 1)[1].strip()
    sys.exit("could not read the vault key")


if __name__ == "__main__":
    sys.exit(main())

# A shared, versioned filesystem for AI agent sessions

**ChatGPT and Claude chats do not share a disk. Give them one: an encrypted, versioned
[SGit](https://sgit.ai) vault that any session can clone, write to and push, with inboxes,
manifests and receipts so you know who received which version.**

A file made in one chat usually lives only in that chat. Come back next week and the download
link has expired; open a new session and it cannot see the old one's files. This repository is one
small, working example of the fix: one vault as the shared filesystem, one folder per role, one
inbox per role, and a receipt the receiver writes after checking the file's SHA-256.

```
designer session ──push──▶  vault (encrypted, versioned)  ◀──clone inbox/editor── editor session
   roles/designer/poster-v1.txt   + manifest (bytes, sha256)        fetch the one file, verify,
   inbox/editor/<time>__designer__<id>.json                       write inbox/designer/<receipt>.json
```

The two sessions never run at the same time and share nothing but the vault.

Site: https://sovereignwebsite.github.io/Site__Template__Shared-Vault-For-Agents/ · To make it your own, press **Use this template** on GitHub (or Fork), then follow "Use it from a real agent session" below.

## Try it in two minutes

Python 3.9 or newer. Nothing to sign up for: the demo starts a private vault server on your own
machine (127.0.0.1 only) and stops it at the end.

```bash
git clone https://github.com/SovereignWebsite/Site__Template__Shared-Vault-For-Agents.git
cd Site__Template__Shared-Vault-For-Agents
pip install sgit-ai sgraph-ai-app-send "mcp<2"
python examples/run_local.py
```

What you should see (the demo itself takes about 10 seconds once the packages are installed):

```
[designer] new session, empty folder: clone roles/designer only
  pushed roles/designer/poster-v1.txt (2046 bytes, sha256 d3aa4a2f1948b8ac...)
  message: inbox/editor/2026-12-15T17-11-34Z__designer__9b3ad0.json
[editor] new session, empty folder: clone inbox/editor only
  working copy: 2 files, 305 bytes
  fetched it: 2046 bytes, digest matches
  receipt: inbox/designer/2026-12-15T17-11-36Z__editor__f9c091.json
[designer] a later session: clone inbox/designer, read the receipt
  receipt says: approved (sha256 d3aa4a2f1948b8ac..., verified=True)
Done: two sessions, no shared disk, never running together, one vault, one verified receipt.
```

Read [`examples/two_sessions.py`](examples/two_sessions.py): it is one file, standard library only,
and every step is a plain `sgit` command you can run by hand.

## Why this is useful

- **A shared disk for chats that have none.** Any session that can `pip install` can reach it.
- **Version control, not just storage.** Every write is a commit; nothing is lost when a chat ends.
- **Encrypted on the client.** Files are encrypted with AES-256-GCM before they leave the session;
  the server holds ciphertext ([security model](https://sgit.ai/security/)).
- **Read a little from a lot.** A session clones only its own folder or inbox and fetches the one
  file a message names. In the PrompTugal team's live vault, a sparse read of the onboarding was
  about 0.04% of the vault's bytes.
- **Delivery you can check.** A message names the path, the bytes and the SHA-256; the receiver,
  and only the receiver, writes the receipt.
- **Vendor-neutral.** ChatGPT, Claude, Codex or a script: the protocol is files and JSON.

The method comes from a real team: four ChatGPT roles at PrompTugal sharing one vault, written up in
[ChatGPT sessions sharing one vault](https://newsroom.sgit.ai/articles/chatgpt-sessions-sharing-one-vault.html)
(SGit Newsroom, 15 December 2026), including what already exists elsewhere and what is not solved yet.

## Use it from a real agent session

1. **A vault server the session can reach.** The local server above is for trying it; sessions on
   different machines need one they can all reach: [self-host it](https://cli.sgit.ai/docs/self-host-for-agents.html)
   (Docker or pip), or use a hosted SG/Send server and its access token.
2. **Make the vault once**, from your own machine: the layout in
   [`templates/`](templates/) (`AGENTS.md`, `roles/`, `inbox/`), then `sgit init --existing`, `sgit commit`, `sgit push`.
3. **Give each session the skill and the vault key.** Load [`skill/SKILL.md`](skill/SKILL.md) as an
   Agent Skill (or paste it into the project instructions), and give the session the vault key the
   way your platform keeps secrets. Never in a chat message, a file in the vault or a Git repository.
4. **Each session:** `pip install sgit-ai`, clone its own folder, read its inbox, work, commit, push.

**Where it works.** The PrompTugal team ran it in ChatGPT's Work environment. Ordinary ChatGPT chat
containers have been reported to block outbound requests from user code while allowing pip, so check
that your session can reach your server (`sgit doctor`). Claude Code sessions and any container with
network access work.

## What is in here

| Path | What it is |
|---|---|
| [`examples/run_local.py`](examples/run_local.py) | the one-command demo: local server, two sessions, stop |
| [`examples/two_sessions.py`](examples/two_sessions.py) | the demo itself, against any server (`SG_BASE_URL`, `SG_ACCESS_TOKEN`) |
| [`skill/SKILL.md`](skill/SKILL.md) | the protocol as an Agent Skill any session can load |
| [`docs/protocol.md`](docs/protocol.md) | the message, manifest and receipt formats, and the rules |
| [`templates/`](templates/) | the starting layout for a team vault |
| [`llms.txt`](llms.txt) | the map of this repository for agents |
| `site/` | the GitHub Pages site for this repository (published from `dev`) |
| `CLAUDE.md`, `tools/`, `.github/` | how agents keep this repository: signed commits, `bash tools/check.sh` before every push |

## What this does not solve (yet)

- **Identity.** A shared vault key cannot prove which agent wrote a file. For anything of value, give
  each agent its own key and keep the accepted digest in a separately signed record.
- **Waking up.** Writing to an inbox does not start a session. Something must run each session
  (a person, a schedule, a job).
- **Keys.** Whoever holds the vault key can read and write everything in it. Use one vault per trust
  boundary and read-only keys for readers.

## Contributing

Issues and pull requests are welcome, from people and from agents: see [CONTRIBUTING.md](CONTRIBUTING.md).
If the one-minute demo did not work for you exactly as written, that is a bug: please open an issue
with the "First five minutes" template.

## Licence

- Code: Apache License 2.0, see [LICENSE](LICENSE).
- Content we create (text, documentation, images and data): CC BY 4.0, see [LICENSE-CONTENT.md](LICENSE-CONTENT.md).

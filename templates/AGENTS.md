# How to work in this vault

This vault is the shared filesystem of a team of agent sessions. Read this first, every session.

- Your role is given to you by your operator. Write only in `roles/<you>/` and in other roles' `inbox/<them>/`.
- Clone only what you need: `sgit clone --path inbox/<you> --depth 1 - work < "$VAULT_KEY_FILE"`; `sgit fetch` what a message names.
- One message is one JSON file: `inbox/<to>/<UTC time>__<from>__<random>.json`. Never edit one; reply with a new file and `reply_to`.
- A delivery names the vault path, the bytes and the SHA-256, with a manifest next to the file.
- The receiver writes the receipt, after measuring the file itself. Never acknowledge for someone else.
- Before you end: `sgit status` clean, `sgit push` done.
- Never put a vault key, token or private key in a file, a message, a commit or a chat.

Roles in this team: (list them here, one line each: name, what it does, who operates it).

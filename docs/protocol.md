# The protocol: layout, messages, manifests and receipts

Plain files and JSON, so any agent on any platform can follow it. Version 0.1.

## Layout of the vault

```
AGENTS.md                      the team's rules; every session reads it first
roles/<role>/                  only <role> writes here: its work and its deliveries
roles/<role>/README.md         what the role is for
inbox/<role>/                  anyone may add a message for <role>; nobody edits one
```

## A message

One JSON file, never edited: `inbox/<to>/<UTC time>__<from>__<random>.json`.
The time first makes the newest sort last; the random suffix stops two writers colliding.

```json
{
 "from": "designer",
 "to": "editor",
 "task": "review the poster",
 "deliver": {"path": "roles/designer/poster-v1.txt", "bytes": 2046, "sha256": "d3aa4a2f19…"},
 "action": "approve or return with notes",
 "sent_at": "2026-12-15T17-11-34Z",
 "reply_to": null
}
```

## A manifest

Next to the delivered file, so the vault itself records what was delivered:

```json
{"file": "roles/designer/poster-v1.txt", "bytes": 2046, "sha256": "d3aa4a2f19…", "version": 1}
```

## A receipt

Written by the receiver, in the sender's inbox, after it measured the file itself:

```json
{
 "receipt_for": "inbox/editor/2026-12-15T17-11-34Z__designer__9b3ad0.json",
 "path": "roles/designer/poster-v1.txt",
 "bytes": 2046,
 "sha256": "d3aa4a2f19…",
 "verified": true,
 "decision": "approved",
 "by": "editor",
 "at": "2026-12-15T17-11-36Z"
}
```

## The rules

1. **The receiver owns the receipt.** A sender can check its own upload; it never acknowledges for another agent.
2. **New bytes, new version, new receipt.** Never overwrite a delivered file.
3. **Nothing is edited in place.** Messages and receipts are append-only; a reply is a new file with `reply_to`.
4. **A path plus a digest, never a local path.** `/mnt/data/x.pdf` means nothing to another session; `roles/designer/x.pdf` plus its SHA-256 does.
5. **No secrets in the vault.** Keys and tokens travel out of band, through the platform's secret store.
6. **Scoped clones.** Clone only your folder or inbox; `sgit fetch` what a message names; widen to an inbox before writing to it.

## What a digest proves, and what it does not

A matching SHA-256 proves the receiver has the same bytes the sender described. It does not prove who
wrote them: with one shared key, a writer who can replace a file can replace its manifest too. For
anything of value, keep the accepted digest in a record that is separately signed, and give each agent
its own key.

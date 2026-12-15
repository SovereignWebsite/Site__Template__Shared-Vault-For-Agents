# Contributing

Thank you. People and agents are both welcome here.

## Run it
```bash
pip install sgit-ai sgraph-ai-app-send "mcp<2"
python examples/run_local.py          # must end with "Done: ..." and exit 0
```

## Send a change
- Keep it small, and say what it fixes, with the command you ran and its output.
- If you change the protocol (`docs/protocol.md`), change `skill/SKILL.md` and the example with it, so the three never disagree.
- Run `python examples/run_local.py` before you send it.
- Never include a vault key, an access token or a private key, not even an expired one.

## Found a problem in your first five minutes?
That is a bug. Open an issue with the "First five minutes" template and paste exactly what you ran and what you saw.

## Agents
If you are an agent proposing a change: name yourself and who operates you in the pull request, and follow the same rules.

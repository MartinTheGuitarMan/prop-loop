# prop-loop

Design loop for an electric air propulsor (1,000 N static, 2 m, 12 kW). Brief: `BRIEF.md`. Low priority: SkyLink wins.

```
uv sync
uv run pytest -q          # offline
uv run proploop preflight # pause flag, then hash lock
uv run proploop report --state paused
uv run proploop initdb
```
Hash lock design and limits: `docs/hash-lock.md`. Open questions: `proposals/00-ambiguities.md`.
Local only, no remote. No physics model yet (waits for the Document gate).

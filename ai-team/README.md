# AI Team

Run a review and rejection cycle with a SQLite handoff log.

From the repository root with Python 3.10+

```sh
python3 ai-team/team.py
python3 ai-team/team.py --db demo.db task1 plan coordinator 'Verify duplicate handling'
python3 ai-team/team.py --db demo.db
```

The default simulation runs in memory. An explicit database persists local tickets. See [role contracts](roles.md). Ready is a review state and triggers no deployment.

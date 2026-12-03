---
date: 2026-12-03
op: lesson
---
# Test env and merge cleanup quirks

- Bare `python` in Git Bash resolved to the voxmel-lab venv, which lacked Pillow; `python -m pip install numpy pillow` fixed it for tests/test_pxw.py.
- After `gh pr merge --delete-branch` from the main clone, `git worktree remove ../pixelwright-blocks` said 'not a working tree' and left the folder; `git worktree prune` then `rm -rf` the folder.
- Installed plugin id is pixelwright@mark-local (`claude plugin update pixelwright@mark-local`).

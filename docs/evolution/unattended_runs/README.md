# Two unattended real-AI runs (evidence for the PDF's "unattended runs" line)

Both runs used `recipe run --brief inputs/gymbeam-hr/brief.yaml --auto-approve` with the real model (claude-opus-5-5 via `claude -p`). Nobody edited them: Gate A and Gate B were passed automatically (recorded as `auto`). Gate B can pass automatically only when no QA blocker failed.

| Run | Code at | AI calls | Cost (API equivalent) | AI reviewer's rubric mean, P1 / P2 / P3 | Blockers |
|---|---|---|---|---|---|
| `20261128-2038_gymbeam-hr` | `bc5e84a` (D42) | 23 | $4.51 | 4.0 / 3.3 / 3.7 | 0 |
| `20261128-2105_gymbeam-hr` | `83dbcf6` (D42 follow-ups, D43) | 21 | $4.09 | 4.0 / 3.7 / 4.0 | 0 |

- **Files here:** the QA report of each run, copied unchanged.
- **Not here:** the full run folders (pages, images, renders, about 20 MB each). They stay on the author's machine; the delivered run `runs/20261128-2123_gymbeam-hr` is in the repository.
- **About the scores:** the rubric is the AI reviewer's own (the same model family that writes the posts), not calibrated against people (D49).
- **Code since then:** it changed after these runs (D44–D53). The offline end-to-end test replays the delivered run with the current code (D51).

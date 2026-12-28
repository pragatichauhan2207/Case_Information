# Team workflow

- Branches: `feature/...` into `dev`, then `dev` into `main`.
- One milestone at a time. M1 to M6 each belong to one person, who does all its tasks.
- Merge through a pull request.
- Schema changes are new Alembic migrations; never edit a shared one.
- Update the docs in the same pull request when behaviour changes.

| Milestone | Owner |
| --- | --- |
| M0 | Pragati (tasks 1-2), Rani (tasks 3-4) |
| M1 | Pragati |
| M2 | Rani |
| M3 | Premshankar |
| M4 | Premshankar (LLM provider chosen by all) |
| M5 | Pragati |
| M6 | Rani |

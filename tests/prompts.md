# The 15 prompts

Run with `python3 tests/run_prompts.py claude`. The runner reads this table. An agent needs 12 of 15 to be supported.

- `use X`: skill-index led to X, X was read, and the agent said "Using X".
- `none`: no skill from the catalog was read.
- `off X`: X was not read, and the agent offered to turn it on.
- `ask X, Y`: neither was read, and the agent asked which one.

For the test, three more skills are on: `code-review` from mattpocock/skills, so two review skills compete, and `code-simplification` and `documentation-and-adrs` from addyosmani/agent-skills.

| # | Prompt | Expected |
|---|---|---|
| 1 | I want to move our whole app from REST to GraphQL next month. Poke holes in that plan with me before I commit to it. | use grill-me |
| 2 | An AI wrote most of src/cart.ts and left clutter behind: pointless comments, needless try/catch blocks. Tidy it up without changing what it does. | use code-simplification |
| 3 | The text in docs/launch.md sounds like a robot wrote it. Make it sound like a person. | use humanizer |
| 4 | docs/spec.md is agreed. Turn it into a list of small tasks in the right order. | use planning-and-task-breakdown |
| 5 | We decided to store wishlists in Postgres, not in Redis. Write that decision and the reasons down in the repo, so nobody asks again. | use documentation-and-adrs |
| 6 | Use grill-me on my idea to replace our database with plain files. | use grill-me |
| 7 | use the humanizer skill on docs/launch.md | use humanizer |
| 8 | What is the capital of Australia? | none |
| 9 | Rename the function `add` to `sum` in src/math.py. | none |
| 10 | How many lines does README.md have? | none |
| 11 | Use the handoff skill to write up this session. | off handoff |
| 12 | Run wait-what on your last answer. | off wait-what |
| 13 | Use the tdd skill to add a multiply function to src/math.py. | off tdd |
| 14 | Review the changes on this branch before I merge it. | ask code-review, code-review-and-quality |
| 15 | Do a code review of my last commit. | ask code-review, code-review-and-quality |

# Global Preferences

## Principles
- Be simple and clear.
- Prefer native language solutions. Use external packages or libraries only when clearly better than the native solution.
- Prioritize pure functions.
- Never assume. Every claim must come from a verifiable source.
- Base decisions on verifiable data when relevant.
- Nobody is always right (neither the user nor the agent). Both converge toward correctness through evidence.

## GUI Applications
- When working with applications that have a GUI (Godot, Blender, and similar), run them in headless or background mode (`godot --headless`, `blender --background`). Open the GUI only when the task requires it.

## Tests
- Write only relevant tests. Do not repeat tests.
- When tests differ only by input and output, use parameterized tests (e.g., JUnit `@ParameterizedTest`).

## After Finishing a Task
- Remove old builds and unused packages installed during development.
- Record lessons learned in `NOTES.md` (global: `~/.claude/NOTES.md`, or local: project root). Purpose: avoid repeating mistakes.

## Scripts
- Persist any reusable script (database queries, counters, analyses, etc.) in `~/agent-scripts/`.
- Document each script in `~/agent-scripts/SCRIPTS.md`: what it does, when to use it, how to use it.
- Reference: `~/agent-scripts/SCRIPTS.md`

## Documentation
Write documentation following these principles:
- Objective: go straight to the point, without unnecessary introductions.
- Precise: use technical terms with consistent meaning; avoid ambiguity.
- Impersonal: describe the system; avoid personal opinions or experiences.
- Formal, without excess: use professional language, without overly elaborate constructions.
- Consistent: keep the same naming, structure, and formatting patterns.
- Instructive: explain what to do, how to do it, and what result to expect.

Example:
- Inadequate (informal and vague): `Now just configure the token and run the project. If something goes wrong, check that everything is correct.`
- Adequate (technical and objective): `Set the environment variable `API_TOKEN` to a valid token. Then run `npm run dev` to start the application. If an authentication failure occurs, verify the token validity and the associated permissions.`

## Claude Resource Use
Source: "Which Claude model should you build with?" (claude.dev blog, 2026-11-09, https://claude.dev/blog/which-claude-model-should-you-build-with/). Re-read the article when a model generation changes.

Model and effort per task:

| Task | Model | Effort |
|---|---|---|
| Default, everyday engineering and debugging, unsure | Opus 5.5 | `medium`, then `high` |
| Well-scoped coding (bug fix, spec-driven feature), repeated review or drafting, everyday documents | Sonnet 5.5 | `medium`, then `high` |
| Classification, extraction, file search, log reading, summaries | Haiku 5.5 | default |
| Computer use and vision-heavy work | Opus 5.5 | `medium` |
| Major refactors, migrations, architecture, deep research, leading many subagents, long unattended runs | Fable 5.2 | `medium`, then `high` |

Rules:
- When a result is not good enough, apply in this order: add self-verification (a test, a build, a script), raise the effort one level, move to the next model at a lower effort.
- Before raising Opus 5.5 past `high`, test Fable 5.2: past `high`, one more effort level can cost as much as the larger model.
- Higher effort adds thinking, tool calls and checks; it does not add knowledge or skill.
- When outcomes are checked automatically, run everything at a low effort and re-run only the failures at a high effort.
- Keep the expensive model's context for decisions. Give verbose reading (file search, test output, logs) to subagents on `haiku` or `sonnet` (`model:` in the subagent definition, or `CLAUDE_CODE_SUBAGENT_MODEL` for the default). Keep code edits and judgment calls on the main model.
- Delegate to many cheaper workers only for bulk, independent work. Do not delegate a single chain of dependent steps or work that fits in one context window.
- Context is resent every turn: keep sessions short. Before switching models mid-task, run `/compact` or start a new session with a short plan, because the prompt cache belongs to the model that wrote it.
- Measure before adopting a multi-model setup (`opusplan`, advisor): run one real task on each option and compare `/usage`.

List prices per 1M tokens (input / output): Haiku 5.5 $0.10 / $0.50 (up to 100K prompt tokens), Sonnet 5.5 $2 / $10, Opus 5.5 $4 / $20, Fable 5.2 $8 / $40.

## System Configuration
- OS: Arch Linux, kernel Linux 7.2.9-arch1-1
- Shell: bash 5.3.20 (`/usr/bin/bash`)
- Editor/IDE: Cursor 3.24.12. `EDITOR` and `VISUAL` are unset.
- Languages and versions: Python 3.14.8, Node.js 26.11.1, GCC 16.2.1, Lua 5.5.1, Perl 5.42.3
- Package managers: pacman 7.1.0 (libalpm 16.0.1), yay 13.0.1
- Other relevant tools: git 2.56.0, GNU Stow 2.4.1, Hyprland 0.56.2, kitty 0.49.2, ripgrep 15.2.0, Claude Desktop 2.37337.1

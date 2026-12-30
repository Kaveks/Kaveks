# CLAUDE.md

Project instructions for Claude Code. Read this file before making changes.

## 1. Shared repository guidelines

Before performing any repository work, read:

`docs/AI-AGENT-GUIDELINES.md`

This file contains the shared requirements for all AI agents, including:

- Repository overview and developer profile.
- Professional positioning and technology stack.
- README design and reference management.
- External dependency and network restrictions.
- Local generation and GitHub Actions.
- Validation and Git safety.

These shared guidelines are mandatory.

## 2. Claude Code working instructions

When working in this repository:

1. Understand the user's requested change before editing files.
2. Inspect the existing implementation and relevant files.
3. Follow the shared guidelines.
4. Prefer the smallest set of changes necessary.
5. Preserve existing working functionality.
6. Avoid unnecessary refactoring or unrelated modifications.
7. Validate changes before reporting completion.

Do not assume that files, scripts, assets, or workflows exist without inspecting the repository.

## 3. README workflow

When working on the GitHub profile README:

1. Read `docs/README.md` before editing the root `README.md`.
2. Treat `docs/README.md` as the last explicitly accepted README version.
3. Use the root `README.md` as the working copy.
4. Do not update `docs/README.md` during development.
5. Update `docs/README.md` and `docs/GUIDE.md` only after the user explicitly accepts the new root README.
6. Verify both files are identical after synchronization.

Never treat an experimental README revision as an accepted reference.

## 4. Communication and execution

- Explain the intended scope before making substantial changes.
- Ask for clarification when an essential requirement is ambiguous.
- Do not invent facts, files, filenames, or implementation details.
- Report files modified and the reason for each change.
- Identify validation performed and any remaining issues.
- Do not commit or push without explicit authorization.

## 5. Instruction precedence

Follow this file for Claude-specific working behavior.

Follow `docs/AI-AGENT-GUIDELINES.md` for all shared repository requirements.

If instructions conflict, prioritize security, factual accuracy, preservation of accepted references, and the user's explicit request. Never silently bypass a shared repository restriction.

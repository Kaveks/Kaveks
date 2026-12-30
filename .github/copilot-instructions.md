# GitHub Copilot Instructions

These instructions apply to all GitHub Copilot interactions in this repository.

## 1. Shared repository guidelines

Before making repository changes, read:

`docs/AI-AGENT-GUIDELINES.md`

This file contains the shared repository context and mandatory rules for all AI agents.

It covers:

- Repository overview and developer profile.
- Professional positioning and technology stack.
- README design and reference management.
- External dependency and network restrictions.
- Local generation and GitHub Actions.
- Validation and Git safety.

These shared guidelines are mandatory.

## 2. Copilot working instructions

When modifying this repository:

1. Understand the requested task.
2. Inspect the relevant files before editing.
3. Follow `docs/AI-AGENT-GUIDELINES.md`.
4. Make the smallest reasonable set of changes.
5. Preserve existing functionality and design.
6. Avoid unrelated refactoring.
7. Validate the changes before reporting completion.

Do not assume filenames, image paths, workflow behavior, or API implementation details without inspecting the actual repository.

## 3. README workflow

When editing the GitHub profile README:

1. Read `docs/README.md` before editing the root `README.md`.
2. Treat `docs/README.md` as the last explicitly accepted README version.
3. Use the root `README.md` as the working copy.
4. Do not modify `docs/README.md` during development.
5. Update `docs/README.md` and `docs/GUIDE.md` only after the user explicitly accepts the new root README.
6. After acceptance, copy the complete root README into `docs/README.md`.
7. Verify that both files are identical.

Never replace the accepted reference with an unapproved revision.

## 4. Editing and review behavior

- Preserve original README design and visual identity unless the user requests a redesign.
- Do not replace graphical badges with plain text when the original design uses graphical badges.
- Do not introduce prohibited external dependencies.
- Do not invent developer experience, contributions, or technical expertise.
- Do not modify unrelated scripts, workflows, or generated assets.
- Do not commit or push unless explicitly instructed.

## 5. Reporting

When completing a task, provide:

- A concise summary of the changes.
- The files modified or created.
- Validation performed.
- Any unresolved issues or assumptions.

Leave changes available for user review.

## 6. Instruction precedence

Follow this file for Copilot-specific working behavior.

Follow `docs/AI-AGENT-GUIDELINES.md` for all shared repository requirements.

If instructions conflict, prioritize security, factual accuracy, preservation of accepted references, and the user's explicit request. Never silently bypass a shared repository restriction.

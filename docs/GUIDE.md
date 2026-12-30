# Project Guide

## Overview

This repository is the GitHub profile for [@kaveks](https://github.com/kaveks) (Patrick Mbugua), a Software Engineer in Kenya. The root `README.md` is displayed on the public profile. It introduces Patrick's 4+ years of engineering experience and Mifos Initiative contributions, groups technology badges by category, and presents locally generated GitHub statistics and contribution history.

## Repository layout

```text
kaveks/
├── README.md                         # Active GitHub profile README
├── generate_contributions.py         # Contribution chart generator
├── generate_stats.py                 # Stats and language-card generator
├── Makefile                          # Local generation and sync targets
├── requirements.txt                  # Pinned Python dependencies
├── contributions_*.png               # Generated contribution chart assets
├── stats-*_*.png                     # Generated dark/light stats cards
├── languages-*_*.png                 # Generated dark/light language cards
├── .github/
│   ├── actions/python-env/action.yml # Python and dependency setup
│   ├── copilot-instructions.md      # Copilot-specific requirements
│   └── workflows/contributions.yml  # Scheduled/manual asset updates
├── docs/
│   ├── AI-AGENT-GUIDELINES.md       # Shared agent requirements
│   ├── README.md                    # Accepted README reference
│   └── GUIDE.md                     # This guide
├── .gitignore
└── CLAUDE.md                        # Claude-specific requirements
```

Generated image names include a short commit hash so updates can retain versioned assets. A local `.venv/` may be used for development and is gitignored.

## Profile README

The active README is organized into the introduction, About me, Connect, Tech stack, GitHub stats, Contribution history, and closing quote. Connect badges and technology badges retain the existing Shields.io appearance; the profile-view counter uses Komarev. These are the external image services currently referenced by the README.

The GitHub stats, language, and contribution graphics are generated locally and committed to the repository. The README uses actual versioned PNG filenames and switches stats/language images according to the viewer's light or dark theme. Preserve this layout and use the files present in the repository when updating image references.

`docs/README.md` is the accepted reference copy. After the user accepts a root README revision, synchronize the complete root README to that reference and verify that the files are identical. During an unaccepted revision, keep the reference unchanged. Shared agent-specific requirements are documented in `docs/AI-AGENT-GUIDELINES.md`.

## Local setup

The composite GitHub Actions setup uses Python 3.11. For local generation, use an isolated environment (Ubuntu may protect system Python under PEP 668):

```bash
python3 -m venv .venv
source .venv/bin/activate
make install
```

`make install` installs the pinned dependencies in `requirements.txt`. Do not commit the virtual environment, tokens, or temporary preview files; the workflow commits generated image assets only when their content changes.

## Generating profile images

The Makefile defaults `GITHUB_USERNAME` to `kaveks` and accepts `GH_TOKEN` from the environment. Keep credentials out of tracked files and logs. A token is needed for the complete authenticated GraphQL data used by generation.

| Target                | Result                                                                                                                                                                                                                                                    |
| --------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `make generate-graph` | Runs `generate_contributions.py`; writes `contributions.png`. With a token, it requests contribution-calendar data from account creation onward. Without a token, it falls back to public events, which cover only approximately the most recent 90 days. |
| `make generate-stats` | Runs `generate_stats.py`; writes `stats-dark.png`, `stats-light.png`, `languages-dark.png`, and `languages-light.png`.                                                                                                                                    |
| `make generate`       | Runs both image-generation targets.                                                                                                                                                                                                                       |

The stats generator queries the official GitHub GraphQL API for the account creation date, owned non-fork repository languages, and contribution calendars. It renders contribution totals and streaks alongside a top-languages card. Both scripts use official `api.github.com` endpoints; the workflow passes GitHub Actions secrets as environment variables.

Generated base filenames are temporary outputs. The workflow compares them with committed assets, assigns a commit-hash suffix when content changes, updates the corresponding root README references, and commits only changed images.

## GitHub Actions

The workflow at `.github/workflows/contributions.yml` runs daily at 00:00 UTC or by manual dispatch; it is not configured to run on every push. The local composite action at `.github/actions/python-env/action.yml` sets up Python 3.11 and installs requirements.

The workflow runs the contribution-image job first, then the stats-image job. It uses `GITHUB_TOKEN` for contribution data and `STATS_TOKEN` when available for stats, falling back to `GITHUB_TOKEN`. Its `contents: write` permission is required to commit changed generated assets and README filename updates. If outputs are unchanged, the workflow removes temporary generated files and makes no commit.

## Useful Make targets

| Target                | Purpose                                               |
| --------------------- | ----------------------------------------------------- |
| `make install`        | Install pinned Python dependencies.                   |
| `make generate-graph` | Generate the contribution chart.                      |
| `make generate-stats` | Generate dark/light stats and language cards.         |
| `make generate`       | Generate all profile images.                          |
| `make push`           | Rebase from the configured remote branch, then push.  |
| `make sync`           | Generate all images, then run the remote push target. |

`make push` and `make sync` interact with the remote repository. Use them only when a remote update is intended; they are not required to review local image generation or README changes.

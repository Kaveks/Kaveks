# Shared AI Agent Guidelines

These guidelines apply to all AI coding agents working in this repository, including Claude Code and GitHub Copilot.

Both agents must follow these rules when inspecting, modifying, or generating repository files.

## 1. Repository overview

This is the GitHub profile repository for **kaveks** (Patrick Mbugua).

The repository's root `README.md` is displayed on the public GitHub profile:

https://github.com/kaveks

This is a personal GitHub profile repository, not a conventional application.

Always inspect the actual repository structure before assuming that a file, workflow, image, or script exists.

## 2. Developer profile and professional positioning

- **Name:** Patrick Mbugua
- **GitHub:** kaveks
- **Role:** Software Engineer
- **Location:** Kenya
- **LinkedIn:** https://www.linkedin.com/in/254pmk
- **Twitter:** https://twitter.com/patokaveks
- **Email:** pkaveks2@gmail.com
- **Portfolio:** https://know-patrick.vercel.app/

### Professional experience

The developer has 4+ years of software engineering experience, with a focus on:

- Backend engineering and distributed systems.
- Fintech, payments, and financial infrastructure.
- Core banking systems and Apache Fineract.
- Payment orchestration, reconciliation, and asynchronous processing.
- Frontend and full-stack application development.
- Cloud infrastructure, DevOps, and CI/CD.
- Applied AI infrastructure and agent-based tooling.

### Open-source involvement

The developer contributes to the **Mifos Initiative** ecosystem, with involvement across:

- **Apache Fineract:** Backend/core banking platform.
- **Mifos web application:** Frontend application.

Represent this involvement accurately.

Do not exaggerate responsibilities, imply project ownership or maintainer status without evidence, or invent contributions.

The profile About section should communicate professional identity and engineering interests. It should not become a CV or a list of individual pull requests.

## 3. Technology stack

Only include technologies that accurately represent the developer's experience.

### Languages

- TypeScript
- JavaScript
- Python
- Java
- Kotlin
- Bash

### Frontend

- React
- Next.js
- Vue
- Tailwind CSS
- shadcn/ui
- Redux

### Backend

- Django
- Django REST Framework
- Django Ninja
- FastAPI
- Spring Boot
- Node.js
- PostgreSQL
- MySQL
- MongoDB
- Redis
- RabbitMQ
- Celery

### DevOps and Cloud

- Docker
- Kubernetes
- Argo CD
- AWS
- GCP
- GitHub Actions
- Jenkins
- Linux
- Nginx
- Grafana

### Tools

- Git
- Figma
- Postman

Do not add technologies simply because a badge generator or template offers them.

## 4. README design and content principles

The README should communicate a professional engineering identity, not look like a generic generated template.

Maintain these principles:

- Keep the introduction concise and professional.
- Make Mifos Initiative involvement visible.
- Describe the developer as a Software Engineer with 4+ years of experience.
- Mention Apache Fineract backend and Mifos web application frontend involvement.
- Preserve relevant engineering interests and technologies.
- Keep portfolio and contact links accurate.
- Do not reintroduce outdated learning statements about Kotlin Multiplatform, Mifos Mobile, or Mifos Wallet.
- Do not list individual pull requests unless explicitly requested.
- Do not invent professional experience, responsibilities, projects, or contributions.

### README section organization

Prefer this structure:

1. Introduction
2. About me
3. Connect
4. Tech stack
5. GitHub statistics
6. Contribution history
7. Closing quote

### README reference management

The repository maintains two README files:

- `README.md`: The active public GitHub profile README and working copy.
- `docs/README.md`: The permanent reference copy of the most recently accepted README.

The following workflow is mandatory:

**Before making changes:**

1. Read `docs/README.md`.
2. Inspect the active root `README.md`.
3. Compare them to understand existing differences.
4. Use `docs/README.md` as the baseline for the last accepted design and content.

**During development:**

- Modify the root `README.md` as the working copy.
- Do not modify `docs/README.md` while developing an unapproved revision.
- Do not overwrite the accepted reference with experimental changes.

**After explicit user acceptance:**

1. Copy the complete accepted root `README.md` into `docs/README.md`.
2. Verify that both files are identical.
3. Confirm that the reference now represents the latest accepted README.

**For every subsequent update:**

Always start from the latest accepted `docs/README.md`.

Never assume that an unapproved root README revision is the authoritative reference.

Only the user's explicit acceptance authorizes updating the reference copy.

## 5. External dependencies and network policy

Third-party services, APIs, libraries, and hosted assets are permitted when they provide genuine value and are justified by the requirements of the repository.

The objective is not to eliminate all external dependencies. It is to avoid unnecessary dependencies while preserving functionality, visual quality, maintainability, and reliability.

### 5.1 Third-party service policy

A third-party service may be used when:

- It provides functionality that would otherwise require unnecessary implementation effort.
- Its availability and accessibility have been established.
- Its API, integration method, or hosted resources are documented and usable.
- Its licensing and usage conditions are acceptable.
- It is sufficiently maintained and reliable for the intended purpose.
- Its usage does not introduce unnecessary security, privacy, or operational risks.

Prefer established, maintained, and open-source solutions where practical.

Do not reject a useful third-party service simply because it is externally hosted.

Do not introduce a third-party dependency merely because it is available.

### 5.2 Images, badges, and profile widgets

The following are permitted when appropriate:

- Shields.io badges.
- Komarev profile-view counters.
- Simple Icons.
- GitHub statistics and contribution widgets.
- Other established image and badge generation services.

When using these services:

- Preserve the existing visual design unless the user requests a redesign.
- Use the correct official service endpoints.
- Verify that the required image or API endpoint is accessible.
- Confirm that the service still returns the expected resource.
- Check applicable licensing and usage requirements.
- Avoid unnecessary external image requests.
- Do not introduce redundant services providing the same functionality.

Locally stored assets are also acceptable when they offer practical advantages, but local recreation is not mandatory when an existing hosted solution works reliably.

### 5.3 API and connectivity verification

Before introducing or modifying an integration with an external service:

1. Identify the official API or resource endpoint.
2. Check that the endpoint is reachable.
3. Verify that the expected response is returned.
4. Confirm that authentication requirements, if any, are satisfied.
5. Check rate limits, access restrictions, and relevant usage policies.
6. Confirm that the integration remains compatible with the existing implementation.

When updating an existing integration, verify that its API connection or resource endpoint is still working.

Do not assume an API is operational merely because its URL exists in the source code.

For image services, verify that the image URL returns a valid image response rather than an error page or unavailable resource.

If connectivity cannot be verified, report the limitation rather than claiming the integration works.

### 5.4 GitHub API

For GitHub statistics and contribution generation, prefer the official GitHub API:

https://api.github.com

Requirements:

- Use official endpoints where they provide the required data.
- Minimize API requests.
- Avoid unnecessary polling and repeated requests.
- Use appropriate GitHub authentication where required.
- Respect rate limits.
- Never hardcode tokens or credentials.
- Never expose secrets in README files, scripts, generated images, logs, or workflow output.

Third-party GitHub statistics services are not prohibited, but their use must be justified against the official API and existing local generation approach.

### 5.5 Dependency selection

Before introducing a new third-party dependency, assess:

- Necessity and practical value.
- Availability and reliability.
- Open-source availability where applicable.
- Maintenance and project activity.
- Documentation and integration complexity.
- Licensing and usage restrictions.
- Security and privacy implications.

Prefer the simplest reliable implementation.

Avoid replacing an existing working integration with a more complicated implementation without a clear benefit.

## 6. Local generation and Python environment

The repository uses Python scripts to generate local visualizations.

Before modifying generation scripts:

1. Inspect `requirements.txt`.
2. Inspect `Makefile`.
3. Inspect the relevant Python scripts.
4. Inspect GitHub Actions workflows.
5. Understand existing inputs, outputs, authentication, and API usage.

Do not assume the existing implementation works in a particular way without inspecting it.

### Python environment

Ubuntu system Python may be protected by PEP 668. Use a virtual environment for local development:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Never commit `.venv/`.

### Generated files

- Keep generated images in the repository when the README references them.
- Ensure image paths match actual filenames.
- Do not rename generated images without updating every reference.
- Avoid committing temporary previews, caches, or credentials.
- Preserve existing generation behavior unless a requested change requires modification.

## 7. GitHub Actions

Inspect existing workflow files before modifying them.

Where a workflow updates generated images:

- Use official GitHub API endpoints only.
- Use the automatically provided `GITHUB_TOKEN` when sufficient.
- Grant only the permissions required.
- Use `permissions: contents: write` only when the workflow needs to commit generated files.
- Never expose tokens in logs or generated artifacts.
- Avoid unnecessary workflow triggers and repeated API calls.
- Preserve existing scheduling and manual execution behavior unless explicitly asked to change it.
- Commit generated changes only when output has actually changed.

Do not create new workflows unless necessary.

## 8. Validation

Before completing a README change:

1. Inspect the active README and relevant repository files.
2. Check every local image and SVG reference.
3. Verify referenced files exist.
4. Inspect externally loaded images and resources.
5. Ensure no unnecessary third-party service endpoints have been introduced.
6. Verify network-dependent generation uses only necessary GitHub API calls.
7. Check Markdown and HTML formatting.
8. Check links and contact information.
9. Review the About section for factual accuracy and readability.
10. Verify that the accepted README reference has not been changed prematurely.

Use available local tooling for validation.

## 9. Git and change management

- Make focused, maintainable changes.
- Preserve existing functionality.
- Avoid modifying unrelated files.
- Do not delete existing assets without justification.
- Do not commit or push unless explicitly instructed.
- Report modified files and summarize changes.
- Leave changes available for review.

Use concise, meaningful commit messages when commits are explicitly requested.

## 10. General working approach

Before making changes:

1. Understand the existing implementation.
2. Read these shared guidelines.
3. Inspect relevant files.
4. Identify the smallest set of files that need modification.
5. Preserve working functionality.
6. Make focused changes.
7. Validate the result.
8. Report modified files and explain what changed.

When a request concerns only README content, avoid unnecessary changes to Python scripts, dependencies, or GitHub Actions workflows.

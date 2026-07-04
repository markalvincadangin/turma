# Contributing Guidelines

## Branching Strategy
- `main`: Always deployable, protected.
- `develop`: Integration branch, merge target for features.

**Naming convention:**
- `feature/<short-description>`
- `fix/<short-description>`
- `docs/<short-description>`
- `chore/<short-description>`

**Rules:**
- Never commit directly to `main` or `develop`
- One branch = one logical change
- Delete branch after merge

## Commit Message Convention (Conventional Commits)
- `feat:` new features
- `fix:` bug fixes
- `docs:` documentation
- `refactor:` code restructuring without changing behavior
- `chore:` tooling, config updates

## Pull Request Workflow
1. Branch off `develop`.
2. Commit work in small, logical chunks.
3. Open PR into `develop`.
4. Ensure at least 1 approval before squashing & merging.

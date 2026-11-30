# Contributing to KindleMode

Thanks for helping. KindleMode is small on purpose: a calmer screen, no accounts, no network, no permissions.

## Ground rules

- Open an issue before large changes so we can agree on the approach.
- `main` must always build and pass tests. Work on a branch (`feature/…`, `fix/…`) and open a pull request.
- Keep pull requests focused; one change per PR.
- Never commit secrets, certificates, `.env` files, build output or `node_modules`. CI scans every push for secrets.
- Security problems go through [SECURITY.md](SECURITY.md), not public issues.

## Setup

See [docs/developing.md](docs/developing.md). Short version:

```bash
# Desktop app (macOS / Windows / Linux)
cd desktop && python3 -m venv .venv
.venv/bin/pip install --require-hashes -r requirements-dev.lock && .venv/bin/pip install --no-deps -e .
QT_QPA_PLATFORM=offscreen .venv/bin/pytest

# iPhone app
cd iphone && npm ci && npm test && npm run typecheck
```

## Changing dependencies

- **Python:** edit `desktop/pyproject.toml`, then regenerate both lockfiles (commands in [docs/developing.md](docs/developing.md)). Lockfiles pin exact versions with hashes.
- **iPhone:** use `npx expo install <package>` so versions match the Expo SDK, and commit `package-lock.json`.
- Prefer no new dependency over a new dependency. Explain in the PR why it's needed.

## Filters and presets

`shared/screen-filters.json` defines the whole-screen filters. Every filter must stay warm (red ≥ green ≥ blue) and keep text contrast at or above 4.5:1. `tests/desktop/test_filters.py` enforces this. See [docs/eye-comfort.md](docs/eye-comfort.md).

## Screen-changing code

Backends in `desktop/src/kindlemode/backends/` change the real display. Rules:

- Anything that can outlive the process must be recorded with `PersistentEffects.mark()` **before** it's enabled, and undone by `reset()` and `recover()`.
- Unit tests must never touch the real screen. Use the fakes in `tests/desktop/conftest.py`. Real-screen tests go in `test_platform_integration.py` behind `KINDLEMODE_SCREEN_TESTS=1`.

## Commit messages

Use the imperative mood and say why: `Add Night preset for low-light reading`.

## Licence

By contributing you agree your work is released under the [MIT licence](LICENSE).

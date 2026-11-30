# Shared

Design data used across the apps. Edit it here only.

- `screen-filters.json`: the desktop app's whole-screen filters (white point and grayscale). Validated against `screen-filters.schema.json`; eye-comfort rules are tested in `tests/desktop/test_filters.py`.
- `reading-presets.json`: the iPhone in-app reader's themes. Validated against `reading-presets.schema.json` and checked for WCAG AA contrast.
- `design-tokens.json`: base colours, fonts and spacing.

# django-allauth-tabler Constitution

## Core Principles

### I. The Library's Own Markup

Pages have the markup and the rules of Tabler, taken from its npm package by the build. Nobody copies values by hand or draws
something that only looks alike.

### II. The Pages Stay Those of allauth

The theme overrides elements and layouts, not pages. Every control, address, script and text of allauth is still there, and
templates of a project win over those of the theme.

### III. Nothing to Run

No JavaScript, no inline styles, no requests to other servers, and no Node.js for users. The theme works with a strict Content
Security Policy.

### IV. Usable by Everyone

Text has the contrast of WCAG 2.2 AA in light and dark, focus can be seen, fields have names, and pages fit a phone. Where
Tabler falls short of that, the theme departs from it as little as needed, and `docs/limits.md` says so.

### V. Proven, Not Claimed

A browser, a version of Python, Django or allauth is called supported only while a test runs against it.

## Technology Constraints

- Python 3.10 or later, Django 5.2 or later, django-allauth 65.8.1 or later, without upper limits.
- uv, Ruff, pytest and nox; Playwright with axe in Chromium, Firefox and WebKit.
- Lightning CSS and PostCSS for the build. Built files are committed, and CI compares them with a fresh build.

## Development Workflow

- Specifications live in `specs/` (Spec Kit): specification, plan, research, tasks. GitHub Flow with small pull requests, one
  topic each, merged after CI has passed.
- Code and comments say what something is. Reasons, alternatives and history stand in the pull request and in `specs/`.
- Gates before a change is done: `uv run ruff check .`, `uv run pytest`, and for changes to a stylesheet
  `npm --prefix frontend run check`.
- Every pull request that users notice adds its entry under `## Unreleased` in `CHANGELOG.md`.

## Governance

This constitution takes precedence over other conventions in the repository. Amendments are made in this file with a version
bump (major: a principle is removed or redefined; minor: one is added; patch: wording).

**Version**: 1.0.0 | **Ratified**: 2027-01-01 | **Last Amended**: 2027-01-01

# Development

You need [uv](https://docs.astral.sh/uv/), and Node.js for the stylesheets. The Dev Container has both.

```bash
uv sync
uv run python example/manage.py demo        # fills the example with accounts
uv run python example/manage.py runserver   # http://localhost:8000
```

## Tests

```bash
uv run pytest --ignore=tests/e2e                 # without a browser
uv run playwright install chromium
npm --prefix frontend ci                         # for the comparison with Tabler
uv run pytest tests/e2e                          # E2E_BROWSER=firefox or webkit for the others
uv run nox                                       # all versions of Python and Django, and the built package
uv run nox -s releases                           # older releases of allauth
```

| Tests | |
|---|---|
| `tests/unit` | Options, checks and template tags |
| `tests/integration` | Every page against allauth's own look, and what has to change when allauth changes |
| `tests/e2e/test_states.py` | Every page in light and dark, on a computer and a phone: [axe](https://github.com/dequelabs/axe-core) finds nothing, every text can be seen, and no window is too narrow |
| `tests/e2e/test_looks.py` | The focus, links and buttons under the mouse, the options for the look |
| `tests/e2e/test_fidelity.py` | Each part against the stylesheet of Tabler (`frontend/samples.json`) |
| `tests/e2e/test_use.py` | Signing up and in with codes, an authenticator app and a passkey |

`example/states.py` has the pages: one function for each state, such as `login-error`. Tests, pictures and the preview
all use it.

The jobs of CI run in the Dev Container with [act](https://github.com/nektos/act). Run them before a pull request:

```bash
bash scripts/act.sh                                 # all jobs
bash scripts/act.sh -j tests --matrix django:5.2    # one of them
```

## Stylesheets

Sources are in `frontend/src`. After a change:

```bash
npm --prefix frontend ci
npm --prefix frontend run build
```

Commit the built files. CI compares them with a fresh build.

## Pictures

```bash
uv run python scripts/screenshot.py artifacts/light
uv run python scripts/screenshot.py artifacts/phone --only login,email --scheme dark --width 375
uv run python scripts/build_preview.py build/preview     # all pages as static files
```

CI publishes the preview of `main` on [GitHub Pages](https://uno-takashi.github.io/django-allauth-tabler/).

## Architecture

```text
src/allauth_tabler/
  kit.py            what is particular to Tabler: options, classes of fields, the stylesheet
  conf.py           the setting ALLAUTH_TABLER
  checks.py         mistakes that `manage.py check` finds
  templatetags/     what the templates need besides the tags of allauth
  templates/        see "How it works"
  static/           built by frontend/build.mjs
  _icons.py         built, too
```

## Changes

Specifications are in `specs/`, written with [Spec Kit](https://github.com/github/spec-kit). Every change is a small pull
request with its reasons in the description and an entry under `## Unreleased` in `CHANGELOG.md`. A new option needs a
test and a line in these documents.

## A release

`.github/workflows/release.yml` publishes to PyPI with [trusted
publishing](https://docs.pypi.org/trusted-publishers/), so there is no token to keep. PyPI has to know the workflow
once: under [*Publishing*](https://pypi.org/manage/account/publishing/), add a pending publisher with the project and
repository `django-allauth-tabler`, the owner `Uno-Takashi`, the workflow `release.yml` and the environment `pypi`.

1. Every pull request adds what users notice to `CHANGELOG.md`, under `## Unreleased`. This becomes the notes of the
   release.
2. When CI on `main` has passed, open *Actions*, *Release*, *Run workflow* on GitHub and choose `patch`, `minor` or
   `major`. From a terminal: `gh workflow run release.yml -f bump=minor -f target=PyPI`. With the target `nowhere` it
   only builds and checks.

The workflow writes the version, dates the changelog, builds the package and tries it in an empty project. Then it
commits and tags the version on `main`, uploads the files and publishes the release on GitHub. Up to the commit nothing
has changed, so a run that stops there can be started again. After it, use *Re-run failed jobs*.

## A new version of allauth or Tabler

1. `uv lock --upgrade && uv sync`, or a new version in `frontend/package.json` and `npm run build`.
2. Run all tests. They fail for a new element, a new block of a layout and a change of the consent page.
3. Take pictures before and after, and look at them.

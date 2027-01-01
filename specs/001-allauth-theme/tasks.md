# Tasks: Tabler theme for django-allauth

**Input**: spec.md, plan.md, contracts/public-api.md

## Phase 1: Setup

- [x] T001 Package metadata, Dev Container and CI
- [x] T002 Build of the stylesheets, logos and licence notices in frontend/

## Phase 2: A project to look at

- [x] T003 Example with every page in example/states.py
- [x] T004 Pictures in scripts/screenshot.py

## Phase 3: User Story 1 - Installing the theme (P1)

- [x] T005 [US1] Layouts and elements in templates/
- [x] T006 [US1] Check of the order in checks.py
- [x] T007 [US1] Every page against allauth's own look in tests/integration/

## Phase 4: User Story 2 - Signing in anywhere (P1)

- [x] T008 [US2] Light and dark, phones, contrast and labels in tests/e2e/test_states.py
- [x] T009 [US2] Codes, an authenticator app and a passkey in tests/e2e/test_use.py

## Phase 5: User Story 3 - The look of the project (P2)

- [x] T010 [US3] Options and their checks in conf.py and kit.py

## Phase 6: Release

- [x] T011 README, docs/ and pictures
- [x] T012 Package check, preview and release workflow
- [x] T013 Older releases of allauth in noxfile.py and CI

## Phase 7: Review of the tests

- [x] T014 [US2] What a visitor can see and read in tests/e2e/reading.py and tests/e2e/reading.js
- [x] T015 [US2] The parts against the stylesheet of Tabler in tests/e2e/test_fidelity.py and frontend/samples.json
- [x] T016 [US1] The checks as `manage.py check` runs them in tests/unit/test_options.py
- [x] T017 The jobs of CI with act in .devcontainer/, .actrc and scripts/act.sh

# Feature Specification: Tabler theme for django-allauth

**Feature Branch**: `001-allauth-theme`

**Created**: 2026-12-31

**Status**: Accepted

**Input**: The pages of django-allauth in the design of Tabler, installed from PyPI. It is one of several designs, so
it is installed and configured like the others.

## User Scenarios & Testing

### User Story 1 - Installing the theme (P1)

A developer installs the package and adds one line to `INSTALLED_APPS`. Every page of allauth has the new look.

**Acceptance Scenarios**:

1. **Given** a project with allauth, **When** the app stands before `allauth`, **Then** all pages of accounts, social
   accounts, two-factor authentication, sessions and the identity provider have the new look and keep working.
2. **Given** a project with only some apps of allauth, **When** a page is opened, **Then** it has no link to a page
   that does not exist.
3. **Given** a project with templates of its own, **When** the theme is installed, **Then** they still win.
4. **Given** the app after `allauth`, **When** `manage.py check` runs, **Then** it says what to change.

### User Story 2 - Signing in anywhere (P1)

A visitor signs in or up on a computer or a phone, with the colours of their system, by mouse, keyboard or screen
reader.

**Acceptance Scenarios**:

1. **Given** a dark system, **When** a page loads, **Then** it is dark from the first paint.
2. **Given** a window of 360 pixels, **When** any page loads, **Then** it is not wider than the window.
3. **Given** a form with errors, **When** it comes back, **Then** each error stands at its field.
4. **Given** a passkey, a code by mail or an authenticator app, **When** it is used, **Then** the scripts of allauth
   work as before.

### User Story 3 - The look of the project (P2)

A developer sets the name, a logo, one colour scheme or own colours.

**Acceptance Scenarios**:

1. **Given** an own stylesheet, **When** a page loads, **Then** it wins over the theme.
2. **Given** a wrong value, **When** `manage.py check` runs, **Then** it names the option and the possible values.

### Edge Cases

- A brand without a logo in Simple Icons is shown with its name.
- A widget of another package keeps its own markup.
- A language from right to left mirrors the pages.
- Forced colours of the system keep the borders of buttons and fields.

## Requirements

- **FR-001**: The theme overrides the elements and layouts of allauth, not its pages. The one page that writes its
  form without an element is extended.
- **FR-002**: No JavaScript, no inline styles and no requests to other servers.
- **FR-003**: The rules of Tabler come from its npm package and are not copied by hand.
- **FR-004**: Texts are those of allauth, so its translations apply. Languages from right to left work.
- **FR-005**: The markup is that of Tabler.

## Success Criteria

- **SC-001**: Installing needs one line in the settings.
- **SC-002**: Every page has the same controls, texts and scripts as without the theme.
- **SC-003**: axe finds nothing on any page, light or dark, wide or narrow. Every text can be seen, in windows from 320
  pixels, and has a contrast of 4.5, hints in empty fields included.
- **SC-006**: Buttons, fields and tables have the computed styles of Tabler.
- **SC-004**: The wheel works in an empty project with hashed static files, without Node.js.
- **SC-005**: The tests pass on every supported Python and Django, and on allauth from 65.8.1 to the newest release.

## Out of Scope

- E-mails, and pages of the headless mode.
- A switch between light and dark on the page.

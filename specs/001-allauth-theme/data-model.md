# Data model

The theme has no tables in the database.

## Option (`conf.py`, `kit.py`)

| Field | Meaning |
|---|---|
| name | A key of the setting `ALLAUTH_TABLER` |
| default | Used when the setting does not have the key |
| choices | The values that it can have, for options with a list |

## Class of a field (`WIDGETS` in `kit.py`)

From the kind of a form field (`text`, `select`, `checkbox`, `textarea`, `file`, and `invalid` for errors) to its class in Tabler.

## Icon (`_icons.py`, built)

From the id of a provider in allauth to one SVG path of Simple Icons.

## State (`example/states.py`)

A name, such as `login-error`, and a function that prepares accounts and returns the address and the HTML of a page. Tests, pictures
and the preview read the same states.

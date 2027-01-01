# Contract: what projects can rely on

A change of these needs a new major version.

| | |
|---|---|
| App | `"allauth_tabler"` in `INSTALLED_APPS`, before `"allauth"` |
| Setting | `ALLAUTH_TABLER` with the options of [options.md](../../../docs/options.md) |
| Checks | `allauth_tabler.E001` order, `E002` wrong value, `E003` a string for a list, `W001` unknown option |
| Templates | The names, blocks and slots of the layouts and elements of allauth |
| Attribute | `data-scheme` on `<html>`, `light` or `dark`; missing when the system decides |

Not part of it: the templates in `allauth_tabler/`, the classes and variables with `aa-`, the names of the built files and the
exact markup.

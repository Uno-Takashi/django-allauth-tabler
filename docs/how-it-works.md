# How it works

## Templates

The pages of allauth do not write HTML themselves. They call *elements*, such as `{% element button %}`, inside of
*layouts*. Both are templates that a project can replace, and this theme replaces all of them:

| Templates | |
|---|---|
| `allauth/layouts/` | `entrance` for visitors: one card in the middle. `manage` for the account: header, menu and page. `base` for the rest |
| `allauth/elements/` | Buttons, fields, forms, panels, tables, badges, messages and so on, with the markup of Tabler |
| `idp/oidc/authorization_form.html` | The consent page of allauth, whose fields get the element that the other pages use |
| `allauth_tabler/` | The parts that several of these share |

A test compares every page with allauth's own look: the same fields, buttons, links and scripts have to be there.
Another one fails when a new version of allauth has an element that is missing here.

## Stylesheets

A page loads one stylesheet. `frontend/build.mjs` makes it from the npm package of Tabler:

1. It takes the finished stylesheet of Tabler, which contains Bootstrap.
2. Rules for components that no page of allauth uses are dropped, so that the file stays small.
3. The two ways to a dark page, the system and the option `COLOR_SCHEME`, are written into the selectors. That is why
   the theme needs no script.
4. `layout.css` places the parts of a page, and `theme.css` connects it with the colours of Tabler. Their classes and
   variables begin with `aa-`.

The built files are in the repository and in the package. Projects that use the theme need no Node.js.

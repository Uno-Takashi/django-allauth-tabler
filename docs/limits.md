# Limits

- **No switch between light and dark on the page.** The theme has no script. `COLOR_SCHEME` sets one look for all
  visitors.
- **E-mails** are those of allauth.
- **The pages of allauth's headless mode** are your own, so the theme has nothing to do there.
- **Logos of providers** come from [Simple Icons](https://simpleicons.org). Brands that do not allow it, such as
  Microsoft and LinkedIn, have their name only.
- **Forms with widgets of other packages**: text fields, selects, checkboxes and files have the look of Tabler. A
  widget with markup of its own needs its own stylesheet, for example in `STYLESHEETS`.
- **The font of Tabler**, Inter, is not included. Pages have it where it is installed, and the font of the system
  otherwise. Set `--tblr-font-sans-serif` and `@font-face` in your own stylesheet.

Some colours differ from Tabler, because text needs a contrast of 4.5 to be read easily:

- Quiet and red words are a little darker, and lighter in dark mode.
- The line around an empty checkbox is a little darker.
- The gloss of filled buttons ends above their text.

Tested are the engines of Chrome, Firefox and Safari in their current versions on Linux. The stylesheets use
`light-dark()`, `color-mix()` and `:has()`, which browsers have since May 2024.

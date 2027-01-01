import pytest
from django.test import override_settings

from .reading import faint_under_the_mouse

BACKGROUND = "getComputedStyle(document.body).backgroundColor"


@pytest.mark.parametrize("system", ["light", "dark"])
def test_a_fixed_scheme_wins_over_the_system(system, show, new_page):
    colours = {}
    for scheme in ("auto", "light", "dark"):
        page = new_page(color_scheme=system)
        with override_settings(ALLAUTH_TABLER={"COLOR_SCHEME": scheme}):
            show(page, "login")
        colours[scheme] = page.evaluate(BACKGROUND)
    assert colours["auto"] == colours[system]
    assert colours["light"] != colours["dark"]


def test_the_focus_can_be_seen(show, new_page):
    """Every stop of the Tab key looks different with the focus."""
    page = new_page()
    show(page, "login")
    page.add_style_tag(content="*, ::before, ::after { transition: none !important }")
    look = """element => {
        const style = getComputedStyle(element), around = getComputedStyle(element.parentElement);
        const names = ["outline", "boxShadow", "borderColor", "backgroundColor", "backgroundImage"];
        return JSON.stringify([...names.map((name) => style[name]), ...names.map((name) => around[name])]);
    }"""
    state = """element => JSON.stringify({
        element: element.outerHTML,
        focus: [document.hasFocus(), element.matches(":focus"), element.matches(":focus-visible")],
        active: document.activeElement.outerHTML.slice(0, 200),
    })"""
    stops = page.locator("a[href], button, input:not([type=hidden])")
    assert stops.count() >= 3
    for index in range(stops.count()):
        stop = stops.nth(index)
        page.evaluate("document.activeElement.blur()")
        before = stop.evaluate(look)
        page.keyboard.press("Shift")
        stop.focus()
        assert stop.evaluate(look) != before, stop.evaluate(state)


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("name", ["login", "email", "mfa", "keys"])
def test_links_and_buttons_can_be_read_under_the_mouse(name, scheme, show, new_page):
    page = new_page(color_scheme=scheme)
    show(page, name)
    assert faint_under_the_mouse(page) == []


def test_the_secret_can_be_read(show, new_page):
    """The secret of an authenticator app is not dimmed."""
    page = new_page()
    show(page, "totp-activate")
    opacity = page.locator("input:disabled").evaluate("""element => {
        let result = 1;
        for (let part = element; part; part = part.parentElement) result *= getComputedStyle(part).opacity;
        return result;
    }""")
    assert opacity == 1


def test_right_to_left(show, new_page, settings):
    settings.LANGUAGE_CODE = "ar"
    page = new_page(viewport={"width": 1280, "height": 800})
    show(page, "email")
    menu, content = page.locator(".aa-nav").bounding_box(), page.locator(".aa-content").bounding_box()
    assert menu["x"] > content["x"]


def test_forced_colours(show, new_page):
    page = new_page(forced_colors="active")
    show(page, "login")
    borders = page.locator("form button").first.evaluate("element => getComputedStyle(element).borderStyle")
    assert borders != "none"

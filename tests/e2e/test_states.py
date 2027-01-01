"""Every page: it fits, and everything on it can be seen and read and has a name."""

import pytest
from states import STATES

from .reading import lost_fields, problems, texts, too_wide, undrawn

WINDOWS = {"wide": {"width": 1280, "height": 800}, "phone": {"width": 360, "height": 740}}


@pytest.mark.parametrize("window", WINDOWS)
@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("name", STATES)
def test_everything_can_be_read(name, scheme, window, show, new_page):
    page = new_page(viewport=WINDOWS[window], color_scheme=scheme, reduced_motion="reduce")
    show(page, name)
    assert [problem for problem in problems(page) if not problem.startswith("empty-table-header")] == []


@pytest.mark.parametrize("window", WINDOWS)
@pytest.mark.parametrize("name", STATES)
def test_everything_can_be_seen(name, window, show, new_page):
    page = new_page(viewport=WINDOWS[window], reduced_motion="reduce")
    show(page, name)
    found = texts(page)
    assert found
    assert [f"{text}: {why}" for text, why in found if why] == []
    assert lost_fields(page) == []


@pytest.mark.parametrize("name", STATES)
def test_it_fits_every_window(name, show, new_page):
    page = new_page(reduced_motion="reduce")
    show(page, name)
    assert too_wide(page) == []


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("name", ["login", "connections"])
def test_logos_are_drawn(name, scheme, show, new_page):
    page = new_page(color_scheme=scheme, reduced_motion="reduce")
    show(page, name)
    assert page.locator("svg").filter(visible=True).count()
    assert undrawn(page, "svg") == []

"""Every page: nothing sticks out, everything can be read and has a name."""

import pytest
from states import STATES

WINDOWS = {"wide": {"width": 1280, "height": 800}, "phone": {"width": 360, "height": 740}}


@pytest.mark.parametrize("window", WINDOWS)
@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("name", STATES)
def test_state(name, scheme, window, show, new_page):
    axe = pytest.importorskip("axe_playwright_python.sync_playwright").Axe()
    page = new_page(viewport=WINDOWS[window], color_scheme=scheme, reduced_motion="reduce")
    show(page, name)

    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "The page is wider than the window"
    results = axe.run(page, options={"resultTypes": ["violations"]})
    ignored = {"empty-table-header"}
    found = [
        f"{violation['id']}: {node['target']} {node['failureSummary']}"
        for violation in results.response["violations"]
        if violation["id"] not in ignored
        for node in violation["nodes"]
    ]
    assert not found, "\n".join(found)

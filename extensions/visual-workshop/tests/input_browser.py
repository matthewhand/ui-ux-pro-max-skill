"""Optional offline Chromium check. Pass a directory to capture implementation screenshots."""
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright


def exercise(browser, name, width, touch, hybrid=False):
    page = browser.new_page(viewport={"width": width, "height": 760},
                            has_touch=touch, is_mobile=touch, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda req: errors.append(req.url) if not req.url.startswith("file:") else None)
    page.goto((Path(__file__).resolve().parents[1] / "references/input.html").as_uri())
    media = page.evaluate("""() => Object.fromEntries([
        'hover: hover', 'pointer: fine', 'pointer: coarse',
        'any-hover: hover', 'any-pointer: fine', 'any-pointer: coarse'
    ].map(q => [q, matchMedia('(' + q + ')').matches]))""")
    print(name, "browser reports", media)
    assert media["pointer: coarse"] == media["any-pointer: coarse"] == touch
    assert media["hover: hover"] == media["pointer: fine"] == (not touch)
    assert media["any-hover: hover"] == media["any-pointer: fine"] == (not touch)
    if hybrid:
        # Activate the missing CSS rule for a simulated second pointer.
        # This leaves matchMedia unchanged and exercises both rules together.
        page.evaluate("""query => {
          const rule = [...document.styleSheets[0].cssRules].find(r => r.conditionText === query);
          if (!rule) throw new Error('Missing input media rule ' + query);
          rule.media.mediaText = 'all';
        }""", "(any-hover: hover)" if touch else "(any-pointer: coarse)")

    def button(label):
        return page.get_by_role("button", name=label, exact=True)

    save, more, help_button = map(button, ["Save trail", "More", "About trail ratings"])
    change, close = button("Use shorter loop"), button("Close")
    help_text = page.get_by_text("Moderate trails", exact=False)
    status = page.get_by_role("status")
    sizes = []

    def measure():
        assert page.evaluate("""() => document.documentElement.scrollWidth <= innerWidth &&
          [...document.querySelectorAll(':popover-open')].every(p => p.scrollWidth <= p.clientWidth)""")
        sizes.extend(page.locator("button:visible").evaluate_all(
            "buttons => buttons.map(b => Math.min(b.offsetWidth, b.offsetHeight))"))
        assert min(sizes) >= (48 if touch or hybrid else 44)

    def activate(control):
        control.tap() if touch else control.click()

    def capture(state):
        if len(sys.argv) > 1:
            page.screenshot(path=Path(sys.argv[1]) / f"{name}-{state}.png", full_page=True)

    assert page.evaluate("innerWidth") == width
    measure()
    capture("start")
    more.hover()
    assert (more.evaluate("b => getComputedStyle(b).boxShadow") != "none") == (not touch or hybrid)
    expect(change).to_be_hidden()
    activate(save)
    expect(save).to_have_attribute("aria-pressed", "true")
    activate(more)
    expect(change).to_be_visible()
    measure()
    activate(change)
    expect(more).to_be_focused()
    expect(status).to_have_text("Trail saved.")
    expect(page.locator("#route")).to_have_text("Short loop · 3 km · Moderate")
    activate(help_button)
    expect(help_text).to_be_visible()
    measure()
    capture("help")
    activate(close)
    expect(help_text).to_be_hidden()
    expect(help_button).to_be_focused()
    if hybrid and touch:
        more.click()
        button("Use full loop").tap()
        expect(page.locator("#route")).to_have_text("Loop · 6 km · Moderate")
        more.tap()
        change.click()
        expect(more).to_be_focused()
        page.keyboard.press("Tab")
        expect(help_button).to_be_focused()
    page.keyboard.press("Shift+Tab")
    expect(more).to_be_focused()
    expect(more).to_have_css("outline-style", "solid")
    page.keyboard.press("Enter")
    expect(button("Use full loop")).to_be_focused()
    page.set_viewport_size({"width": 740, "height": 320})
    measure()
    expect(button("Use full loop")).to_be_focused()
    page.keyboard.press("Escape")
    expect(more).to_be_focused()
    for distance in ("6 km", "3 km"):
        page.keyboard.press("Space")
        page.keyboard.press("Enter")
        expect(page.locator("#route")).to_contain_text(distance)
        expect(more).to_be_focused()
    page.keyboard.press("Tab")
    page.keyboard.press("Space")
    expect(close).to_be_focused()
    page.keyboard.press("Escape")
    expect(help_button).to_be_focused()
    expect(help_text).to_be_hidden()
    page.set_viewport_size({"width": 320, "height": 640})
    measure()
    expect(status).to_have_text("Trail saved.")
    expect(page.locator("#route")).to_have_text("Short loop · 3 km · Moderate")
    expect(save).to_have_attribute("aria-pressed", "true")
    capture("narrow-focus")
    page.keyboard.press("Shift+Tab")
    page.keyboard.press("Shift+Tab")
    page.keyboard.press("Space")
    expect(status).to_have_text("Trail not saved.")
    expect(page.locator("#route")).to_contain_text("3 km")
    assert not errors, errors
    print(name, "passed, minimum target side", min(sizes), "CSS px")
    page.close()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        exercise(browser, "phone", 320, True)
        exercise(browser, "tablet", 768, True)
        exercise(browser, "desktop", 1280, False)
        exercise(browser, "hybrid-simulated", 768, True, hybrid=True)
        exercise(browser, "hybrid-fine-simulated", 768, False, hybrid=True)
        browser.close()

"""Optional browser check of the offline synthetic registry. Run directly."""
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright


def exercise(page, width):
    page.set_viewport_size({"width": width, "height": 800})
    rows = page.get_by_role("listitem")
    add = page.get_by_role("button", name="Add resource")
    status = page.get_by_role("status")

    def key(button):
        button.focus()
        page.keyboard.press("Enter")

    def check(count):
        expect(rows).to_have_count(count)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert page.locator("button").evaluate_all(
            "buttons => buttons.every(b => b.offsetWidth >= 44 && b.offsetHeight >= 44)"
        )

    key(page.get_by_text("Empty", exact=True))
    check(0)
    expect(status).to_contain_text("No resources")
    key(add)
    check(1)
    expect(rows.first.get_by_text("Up")).to_be_disabled()
    expect(rows.first.get_by_text("Down")).to_be_disabled()
    key(rows.first.get_by_text("Remove"))
    check(0)
    expect(add).to_be_focused()
    key(page.get_by_text("One", exact=True))
    check(1)
    key(page.get_by_text("Many", exact=True))
    check(12)
    key(add)
    check(13)
    first = page.get_by_role("button", name="Preview Sample · #1", exact=True)
    second = page.get_by_role("button", name="Preview Sample · #2", exact=True)
    expect(first).to_be_enabled()
    expect(second).to_be_disabled()
    expect(second).to_have_accessible_description("Preview unavailable for this resource")
    key(first)
    expect(status).to_contain_text("Sample · #1")
    second.evaluate("button => button.click()")
    expect(status).to_contain_text("Sample · #1")
    key(rows.nth(1).get_by_text("Up"))
    expect(rows.first).to_have_attribute("data-id", "2")
    expect(rows.first.locator("strong")).to_be_focused()
    expect(second).to_be_disabled()
    expect(first).to_be_enabled()
    key(rows.first.get_by_text("Down"))
    expect(rows.nth(1)).to_have_attribute("data-id", "2")
    key(rows.first.get_by_text("Remove"))
    expect(rows.first).to_have_attribute("data-id", "2")
    expect(rows.first.locator("strong")).to_be_focused()
    expect(first).to_have_count(0)
    expect(second).to_be_disabled()
    key(rows.nth(1).get_by_text("Preview", exact=True))
    expect(status).to_contain_text("LongName" * 12)
    check(12)
    print(f"{width}px passed")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        executable = str(Path(sys.argv[1]).resolve()) if len(sys.argv) > 1 else None
        browser = playwright.chromium.launch(executable_path=executable)
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda req: errors.append(req.url) if not req.url.startswith("file:") else None)
        page.goto((Path(__file__).resolve().parents[1] / "references/registry.html").as_uri())
        for viewport in (320, 768, 1280):
            exercise(page, viewport)
        assert not errors, errors
        browser.close()

"""Probe a fictional two-source comparison. Pass an optional image directory."""
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright


def exercise(browser, width, height, fixture=None):
    page = browser.new_page(viewport={"width": width, "height": height})
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.on("request", lambda req: errors.append(req.url) if not req.url.startswith("file:") else None)
    example = fixture or Path(__file__).resolve().parents[1] / "references/comparison.html"
    page.goto(example.as_uri())
    picker = page.get_by_role("combobox", name="Event")
    prev = page.get_by_role("button", name="Previous")
    nxt = page.get_by_role("button", name="Next")
    verdict = page.locator("#verdict")
    assert picker.locator("option").all_text_contents() == [
        "1 · Receive", "2 · Inspect", "3 · Repack", "4 · Seal", "9 · Load", "10 · Depart"]

    def check(key, result, last):
        expect(picker).to_have_value(key)
        expect(verdict).to_have_text(result)
        expect(page.locator("#last")).to_have_text(f"Latest match through here · {last}")
        assert page.evaluate("""() => {
            const root = document.documentElement;
            return root.scrollWidth <= innerWidth &&
              [...document.querySelectorAll('select,button,#current,#verdict')].every(el => {
                const r = el.getBoundingClientRect();
                return r.top >= 0 && r.bottom <= innerHeight &&
                  el.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2));
              })
        }"""), "Current context or action clipped or obstructed"
        if fixture is None and len(sys.argv) > 1:
            page.screenshot(path=Path(sys.argv[1]) / f"compare-{width}-{key}.png")

    check("bd", "Match", 1)
    expect(nxt).to_be_enabled()
    expect(prev).to_be_disabled()
    page.keyboard.press("Tab")
    expect(picker).to_be_focused()
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    expect(prev).to_be_focused()
    check("bd", "Match", 1)
    expect(nxt).to_be_enabled()
    expect(prev).to_be_disabled()
    page.keyboard.press("Tab")
    for key, result in [("cx","Different event"), ("hm","Missing scan"),
                        ("fp","Stale revision"), ("ts","Conflicting action"), ("az","Match")]:
        page.keyboard.press("Enter")
        check(key, result, 10 if key == "az" else 1)
        expect(nxt).to_be_focused()
        if key == "cx":
            expect(page.locator("#manifest")).to_contain_text("cx / 3 / Inspect")
            expect(page.locator("#scan")).to_contain_text("bd / 3 / Inspect")
        if key == "hm":
            expect(page.locator("#note")).to_contain_text("DistributionWarehouse")
    expect(prev).to_be_enabled()
    expect(nxt).to_have_attribute("aria-disabled", "true")
    page.keyboard.press("Space")
    check("az", "Match", 10)
    expect(nxt).to_be_focused()
    page.reload()
    check("az", "Match", 10)
    page.go_back()
    check("ts", "Conflicting action", 1)
    page.go_forward()
    check("az", "Match", 10)
    if width == 320:
        # Make the header taller than one screen, then navigate from a deep scroll.
        page.add_style_tag(content="html {font-size:200%}")
        page.evaluate("scrollTo(0, document.documentElement.scrollHeight)")
        expect(picker).to_have_value("az")
        picker.select_option("cx")
        expect(verdict).to_have_text("Different event")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if fixture is None and len(sys.argv) > 1:
            page.screenshot(path=Path(sys.argv[1]) / "compare-text.png")
        assert page.evaluate("""() => ['next','current','verdict'].every(id => {
            const r = document.getElementById(id).getBoundingClientRect();
            return r.top >= 0 && r.bottom <= innerHeight;
        })""")
        assert page.locator('button').evaluate_all("nodes => nodes.every(n => n.scrollWidth <= n.clientWidth)")
        picker.focus()
        page.keyboard.press("Tab")
        expect(prev).to_be_focused()
        page.keyboard.press("Tab")
        expect(nxt).to_be_focused()
        page.keyboard.press("Space")
        expect(page.locator("#current")).to_have_text("3 · Repack")
        expect(nxt).to_be_focused()
        expect(nxt).to_be_in_viewport(ratio=1)
        expect(verdict).to_be_in_viewport(ratio=1)
        page.reload()
        check("hm", "Missing scan", 1)
    page.evaluate("location.hash = 'absent'")
    expect(verdict).to_have_text("Unknown event")
    expect(page.locator("#manifest")).to_be_empty()
    expect(page.locator("#scan")).to_be_empty()
    picker.select_option("fp")
    check("fp", "Stale revision", 1)
    assert page.evaluate("typeof window.compare === 'function'"), "Missing comparison fixture function"
    assert page.evaluate("""() => [[], ['fp', 3], ['fp', null, 'Seal']].every(scan =>
        window.compare({id:'fp', title:'Seal', scan}) === 'Missing scan')""")
    assert not errors, errors
    print(width, height, "passed")
    page.close()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for size in [(320,568), (390,844), (740,320), (768,900), (1280,800)]:
            exercise(browser, *size)
        browser.close()

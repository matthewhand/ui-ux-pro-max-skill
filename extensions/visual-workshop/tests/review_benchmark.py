"""Optional browser regression benchmark for the offline comparison exercise."""
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from comparison_browser import exercise


# Each mutation must fail the intended assertion after a clean baseline passes.
DEFECTS = [
    ("identity", "if (id !== e.id)", "if (false)", "Different event"),
    ("freshness", "if (rev < revision)", "if (false)", "Stale revision"),
    ("lost focus", "window.onhashchange = render;",
     "window.onhashchange = () => { render(); document.activeElement.blur(); };",
     "focused"),
    ("lost selection", "window.onpageshow = render;",
     "window.onpageshow = () => { history.replaceState(null,'',location.pathname); render(); };",
     "az"),
    ("obstructed action", "</style>",
     "body::after {content:'';position:fixed;inset:0;z-index:5}</style>",
     "clipped or obstructed"),
]


def probe(browser, fixture=None):
    existing = set(browser.contexts)
    try:
        exercise(browser, 320, 568, fixture=fixture)
    finally:
        for context in set(browser.contexts) - existing:
            context.close()


def benchmark(browser):
    original = Path(__file__).resolve().parents[1] / "references/comparison.html"
    source = original.read_text(encoding="utf-8")
    try:
        probe(browser)
    except AssertionError as error:
        raise AssertionError("Clean baseline failed before injecting defects") from error
    with TemporaryDirectory() as folder:
        copy = Path(folder) / "comparison.html"
        for label, old, replacement, diagnostic in DEFECTS:
            if source.count(old) != 1:
                raise ValueError(f"Update the {label} fixture for the current example")
            copy.write_text(source.replace(old, replacement), encoding="utf-8")
            try:
                probe(browser, copy)
            except AssertionError as error:
                if diagnostic not in str(error):
                    raise
                print(f"Detected {label}")
            else:
                raise AssertionError(f"Missed {label}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization so assertions are active")
    with sync_playwright() as playwright:
        chromium = playwright.chromium.launch()
        benchmark(chromium)
        chromium.close()

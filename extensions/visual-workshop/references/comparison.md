# Do both sources describe the same event?

Use this check for replay, audit and comparison views. Skip it for static illustrations.
Open [the fictional dispatch log](comparison.html) locally and step through the events.
The manifest and gate scan must agree on identity, revision and action for a match.

| Event | Expected result |
| --- | --- |
| 1 | Both sources agree. |
| 2 | Both say Inspect, but their IDs differ. Show both IDs and flag the mismatch. |
| 3 | The scan is missing. Keep the long note readable outside the picker. |
| 4 | The scan is stale. A matching action alone cannot establish agreement. |
| 9 | The actions conflict. The latest matching event is still 1. |
| 10 | Both sources agree again. Earlier discrepancies remain visible when revisited. |

Tab to Next and use Enter through the last event. Focus should stay on Next even
when it stops advancing. Reload, go Back and then Forward. Expect events 10, 9 and
10. Append `#absent` to the file URL to check unknown identity and recovery.

With existing Playwright and Chromium, run the optional check from
`extensions/visual-workshop`. Append a fresh private directory to save captures.

```sh
python3 tests/comparison_browser.py
```

Expect five passing sizes, including 740×320 landscape and a 320×568 check with
doubled root text size. If automation is unavailable, use the steps above and
record what remains unverified. These tests cover the example only.

To check the test itself, run `python3 tests/review_benchmark.py` from the same
directory. It verifies a clean baseline, then injects five defects into temporary
copies. Expect detection of wrong identity, stale evidence, lost focus, lost
selection and an obstructed control. The original example stays unchanged.

## Repeat on the actual product

Use approved fixtures. Record the build, source IDs, viewport, expected result and
observation for each applicable case. Keep identifiers and captures private.

- **Alignment** — Expand a warning on one side. Pair by stable identity even if rows shift. Give each Retry a source-specific accessible name. Fail twice and check focus stays with the correct source.
- **Freshness** — Try a rejected request and one that never settles. Expire old data independently of completion. Distinguish missing values from zero and disclose the actual retained time range.
- **Navigation** — Step after deep scrolling, rotate and enlarge text. Check that fixed bars leave the action and current context visible and hittable. Check Back changes the visible destination without mutating hidden work. Restore drafts or warn before loss.
- **Collections** — For paged sources, put the only match beyond three pages. An empty filtered page should still offer continuation. Try duplicate labels with different producers and flag ambiguous matches.
- **Disclosures** — With adjacent controls, try Enter, Tab, activate, return, Escape, outside click and touch. Check focus after failure. Use persistent navigation for frequent switching and a modal for a bounded decision.
- **Visual evidence** — Compare the original concept and actual before/after captures at matching sizes with the same fixture. If only a prompt survives, mark visual parity unknown. Report behavioral results separately.

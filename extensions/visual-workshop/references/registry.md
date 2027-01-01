# Can another installation use this screen unchanged?

Review the application with two or more synthetic configurations. Treat an existing deployment
as one test case. Keep layout, interaction patterns, neutral empty-state copy and accessible
component defaults in the product. Read names, stable resource IDs, ordering and capabilities
from the instance registry. Keep private identifiers, endpoints, hardware assumptions and
credentials out of defaults, examples, screenshots and reports.

Open [the offline example](registry.html) to rehearse the checks. Then repeat them on the
application under review using approved test data. Vary device count independently of viewport
width. At 320, 768 and 1280 CSS pixels, try each case.

| Registry | Evidence to collect |
| --- | --- |
| Empty | An actionable empty state. Add the first resource without editing source. |
| One | No phantom rows. Boundary controls are disabled. Remove the last item and retain keyboard focus. |
| Many | Try 12 resources, then add another. Wrap long names, distinguish duplicates visibly and by accessible name, and preserve identity, focus and capability state after reordering or removal. |

Use the keyboard to move and remove rows. Check that unsupported actions cannot run and
have a visible reason associated with the control for assistive technology. Look for
clipping, horizontal overflow and inaccessible actions at each size.

Report pass, fail or unverified per case, with count, viewport, observed behavior and a
specific fix. Static screenshots cannot prove keyboard behavior or dynamic changes.
The example tests the review method only. It provides no evidence about a deployed app.

For a repeatable example check, run `python3 tests/registry_browser.py` from the skill
directory in a test environment with Playwright and Chromium already available. Optionally
pass a trusted Chromium executable path as the sole argument. No installation is performed.

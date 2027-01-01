# Visual Workshop

A local companion to [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill).
The [public routing guide](../../AGENTS.md) already lists brand, banner and design skills.
This independent workflow turns a structured brief into deterministic editable proofs and
a local review board. It uses no private implementation, model credentials, remote fonts or
paid services. The companion runs independently of the core installer.

![Tide Atlas, a cream and navy banner with a red sun over three waves](tide-atlas.svg)

## Try a reviewed revision

Use Git and Python 3.10 or newer. Obtain the full 40-character commit ID from the
reviewed fork commit. Run the following in an empty working area with
`WORKSHOP_SHA` set to that exact ID. Inspect the files before executing them.
The checkout only needs the companion and the license.

```sh
set -eu
: "${WORKSHOP_SHA:?Set WORKSHOP_SHA to the reviewed full Git commit ID}"
test "${#WORKSHOP_SHA}" -eq 40
git clone --no-checkout https://github.com/matthewhand/ui-ux-pro-max-skill.git workshop-source
cd workshop-source
test "$(git rev-parse --verify "$WORKSHOP_SHA^{commit}")" = "$WORKSHOP_SHA"
git restore --source="$WORKSHOP_SHA" --staged --worktree -- extensions/visual-workshop LICENSE
git diff --exit-code "$WORKSHOP_SHA" -- extensions/visual-workshop LICENSE
cd extensions/visual-workshop
```

Read [SKILL.md](../../extensions/visual-workshop/SKILL.md) and
[the brief guide](../../extensions/visual-workshop/references/brief.md).
After review, run the local regression tests and example in the companion directory.

```sh
python3 -I -m unittest discover -s tests -v
python3 -I scripts/workshop.py templates/banner.json --out ../../../proof
```

Open the printed HTML path in a browser. The proof contains eight SVG files, the
board, a report and an optional text-only art direction. Test at 320, 390, 680, 820
and 1280 CSS pixels. Expect stacked comparisons on phones, paired comparisons on
larger screens, no horizontal scrolling and no network requests. Read the live
text in each export and verify colors and crop at final size. Compare supplied PNGs
only with permission. Generated baselines are fictional.

## Review the whole workflow

Run `python3 -I scripts/workshop.py templates/journey.json --journey --out ../../../journey-proof`
from the companion directory. The [journey guide](../../extensions/visual-workshop/references/journey.md)
covers evidence, multi-screen storyboards, desktop and mobile paths, recovery, product
tradeoffs and a revised implementation plan. This mode produces a board and a JSON report.

For desktop apps, use the [Windows menu checklist and fictional review](../../extensions/visual-workshop/references/windows-menu.md)
to question tray and context-menu commands, focus, capability states and failure recovery.

## Review a reusable UI

[Check touch, mouse and keyboard](../../extensions/visual-workshop/references/input.md) with the offline trail example. The optional catalog search requires the full fork.

Use the [review criterion](../../extensions/visual-workshop/references/registry.md)
with an application or a screenshot comparison. The offline interactive example
at `references/registry.html` uses synthetic data only. Generated boards remain script-free.
The optional browser test is separate from the standard-library CLI tests.

## Agent setup

For explicit use, point the agent at the reviewed companion directory and have it
read SKILL.md. For a host with project skill discovery, copy only the complete
`extensions/visual-workshop` directory to a **new** project skill directory named
`visual-workshop` after approval for that project. Keep the license with redistributed
copies. Do not replace the core UI/UX skill. No global configuration is needed.

Record the repository URL, approved commit ID, relative path and Python version in
the project's private agent manifest. Review diffs and rerun tests before changing
the pin. Keep the previous pin for rollback. Never point a deployment at a moving
branch or automatically roll the candidate out to other hosts.

## Scope and review

The runtime uses only Python standard-library modules. The tests invoke the local
interpreter and bundled script in isolated mode. Template text is escaped, colors and
font choices are constrained, SVG elements and attributes are checked, and the board
uses embedded images and a restrictive content security policy. No shell commands
are derived from input. Keep the source trusted, and work under a private parent
directory. A board can reveal everything visible in its screenshots.
Ancillary metadata is removed from supplied PNGs by retaining pixel,
palette and transparency chunks. This does not sanitize arbitrary image files.
Use a reviewed image editor to redact and export trusted sRGB screenshots.
Contrast checks follow the [W3C relative luminance definition](https://www.w3.org/TR/WCAG22/#dfn-relative-luminance).
Clearance, typography, legibility, perceived similarity and accessibility still require human review.

![Fold Press in reverse with a radial mark](fold-press.svg)

![Peak Hour cycling club with a blue mountain motif](peak-hour.svg)

## Attribution

The upstream [MIT notice](../../LICENSE) remains intact, copyright © 2024 Next Level Builder.
The original companion code and fictional examples here use the same MIT terms.
No third-party fonts or media are bundled with this extension.

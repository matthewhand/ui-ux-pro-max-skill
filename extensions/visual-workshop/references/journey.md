# Review the journey, then the product

Start with one user, a goal and a visible completion condition. Record the exact build or
commit, starting data and scope. Use the same goal on desktop and phone. A page can
look correct while Back loses a selection, so follow the task through the return trip.

For [Windows tray and context menus](windows-menu.md), compare mouse and keyboard
paths instead of desktop and phone. Continue through product impact and the revised plan.

## 1. Trace the work

Copy [the fictional example](../templates/journey.json) into a private workspace.
Run from the skill directory with a fresh destination.

```sh
python3 -I scripts/workshop.py templates/journey.json --journey --out ../../../journey-proof
```

- Use `synthetic` for an invented baseline. For a real review set `source` to `review`
  and `baseline` to the exact revision and capture conditions. Never publish private data.
- Record the same entry and exit on both paths. List one deliberate action per step,
  including navigation, confirmation and return. Count a submitted text entry once.
  Track wait time, errors and recovery separately from the happy path.
- Pair 2–10 screens in order. Each needs a screen name, before description, conceptual
  after, proposed action and state carried into the next screen. Include the decision,
  action, feedback and return. Follow stable IDs through changing names, sort and focus.
- Attach existing authorized, redacted PNGs by one-based frame number. Use the before
  description as alt text. The [PNG limits](brief.md) apply. The JSON cannot load files.
  Run a separate evidence set per viewport if the paths diverge.

```sh
python3 -I scripts/workshop.py /private/path/review.json --journey --out /private/path/proof \
  --capture 1 /private/path/entry.png --capture 3 /private/path/decision.png
```

The self-contained board distinguishes supplied captures, missing evidence and concepts.
A still image cannot prove interaction. Test keyboard, touch, responsive changes during
a task, empty results, stale revisions, retry, interruption, Back, cancellation and undo.
Record observed values and evidence for each acceptance row. If a change is irreversible,
specify confirmation and the recovery path instead of promising an undo.

## 2. Analyze product impact

Map users and goals to current pages, app boundaries, owners of drafts and committed
state. Compare keep, split, add, merge, remove and restructure in that order of inquiry.
Give each a short tradeoff and seven integer scores in this order.

| Dimension | 1 | 5 |
| --- | --- | --- |
| User benefit | Goal remains blocked | Main friction resolved |
| Navigation and context | More hops or lost state | Direct return with context |
| State ownership | Duplicated truth | One authoritative owner |
| Build and upkeep | Several new surfaces | Existing components suffice |
| Migration and rollback | Irreversible conversion | Reversible presentation change |
| Accessibility | New barriers | Equivalent input paths |
| Compatibility | Breaks existing routes or clients | Preserves contracts |

Treat scores as design judgments. Explain the choice with evidence and uncertainty.
Prefer the smallest change that solves the observed problem. A split needs a distinct
goal or ownership boundary that pays for the new transitions. Never trade away an
accessibility or approval requirement for a higher total.

## 3. Revise the plan before implementation

Name the decision, rationale, revised flow and ownership, implementation order, rollback
and measurable acceptance. Show how an existing route or workflow continues to work.
Use the existing private issue for the baseline, storyboard, impact, decision, targets,
observations and gaps. Do not create a duplicate. Keep architecture, migration, access,
hardware, live systems, dependency and publication approvals in force.

The CLI produces `board.html` and `report.json`. Counts are derived from the supplied
lists. The report includes evidence indices, proposed targets, scores, decision and board
hash. Its checks start unverified. Record actual results only after measuring the app.

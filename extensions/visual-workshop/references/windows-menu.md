# Windows tray and context menus

Ask why each entry deserves a place. Walk from invocation through the command,
feedback, dismissal and next open. Compare mouse and keyboard starting from
the same target. Treat frequency rankings as hypotheses until supported by evidence.

| Review | Acceptance |
| --- | --- |
| Priority and grouping | Put the two most frequent safe actions first. Use short verbs with objects. Keep order stable while open. Separate distinct groups only. No orphan separators after filtering. |
| Scope | Tray commands identify the app or queue. A row menu acts on the invoked ID or named selection count. Never silently retarget a command after a list refresh. |
| State | Separate informational status from commands. Check a toggle only after confirmation. Explain unavailable actions visibly and accessibly. Unsupported, busy and unknown are different states. |
| Consequences | Escape and outside click dismiss only. Stop names its job. Exit names the app and explains what happens to ongoing work. Keep it last, away from routine actions. |
| Settings | Use one Settings… entry that focuses the existing window. Keep detailed preferences there. No duplicate windows after three invocations. |
| Input and scale | Compare right-click with keyboard invocation, arrows, Enter and Escape. Check accessible names, checked/disabled states and focus return. At 100%, 150% and 200% display scaling, test enlarged text, high contrast and screen edges. No clipped labels or unreachable commands. |
| Recovery | Reopen three times after a rejection with unchanged data. Expect identical order, checks, reasons and enabled actions. Pending blocks repeats. Unknown outcome requires refresh before retry. Ignore stale responses. |

## Fictional Paper Queue

Assume Pause and Open are most frequent. The tray controls the whole queue.
The context menu belongs to a single job. This proposal adds no window.

| Surface | Fictional before | Conceptual after, top to bottom |
| --- | --- | --- |
| Tray | About, Theme, Font, Notifications, Controls → Pause, Running, Preferences, Close | Pause queue · Open queue / ✓ Show alerts · Settings… / Exit Paper Queue |
| Job #17 | Pause all, Stop, Options, Quit | Open job · Stop job #17 |
| Pausing | Resume immediately | Pausing… status · Pause queue disabled until acknowledgement |
| Rejected | Resume still shown | Pause failed · Running status, then Pause queue enabled |
| Timed out | Retry automatically | State unknown · Refresh state, with mutations disabled until confirmed |

Slashes mark group breaks. Show alerts reflects a confirmed preference.
In this example Exit closes the UI while queued jobs continue. Say so explicitly.
The job menu never exits the app. Dismissing either menu restores the invocation point.

Run the [fictional journey](../templates/windows-menu.json) from the skill folder.

```sh
python3 -I scripts/workshop.py templates/windows-menu.json --journey --out ../../../menu-proof
```

Use `"surface": "windows-menu"` with `mouse` and `keyboard` paths. Count deliberate
actions, including reopening and dismissal. The rejection frame is an alternate
path outside the success count. Use the [journey guide](journey.md) for approved
captures, product tradeoffs and the revised plan. A generated board cannot verify
native behavior. Leave unsupported claims unverified.

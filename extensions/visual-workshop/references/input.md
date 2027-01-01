# Can the same person switch inputs mid-task?

Size layouts by available viewport or container width. Let content reflow with zoom.
Never infer input from a phone, tablet or desktop breakpoint or a user agent.

- `hover` and `pointer` describe the primary pointer. Neither detects a keyboard.
- `(any-hover: hover)` allows extra feedback such as a border. It cannot tell which pointer is in use. A tap can leave `:hover` active.
- `(any-pointer: coarse)` and `(any-pointer: fine)` can both match. Keep generous hit areas when a mouse is connected. Aim for at least 44×44 CSS px for touch here.

See [W3C Media Queries §7.3](https://www.w3.org/TR/mediaqueries-5/#any-input).
In the core skill, search `"any-hover any-pointer" --domain ux`.

Open [the offline trail example](input.html) in a browser supporting HTML popovers.
Try Save, More and the rating help. Then repeat the checks on the actual product.

| Try | Check |
| --- | --- |
| Phone and tablet touch, then landscape | Tap every action once. Open and dismiss help and secondary actions without a sticky hover trap. Measure targets and check for horizontal overflow. |
| Desktop mouse, then keyboard alone | Hover changes only decoration. Tab to each named control. Enter or Space activates it. Escape closes the popover and restores visible focus. Provide a disclosure for information otherwise available only in a tooltip. |
| Same width, mixed pointers | Use a mouse, switch to touch mid-task and back. Keep hit areas, the selected route and saved state. Repeat after attaching or removing a pointer. |
| Resize, zoom to 200% and request reduced motion | Keep actions and current context visible, preserve focus and selection, and avoid relying on animation. |

Run `python3 tests/input_browser.py` from the companion directory with existing Playwright
and Chromium. An optional output directory saves screenshots of this running example.
The test reads actual media queries in emulated touch and mouse profiles. At 768px it
also activates the missing CSS rule for each **simulated hybrid**. It checks both
styles together and mixes mouse and touch events in the touch profile. It does not
change browser capability reporting. Verify physical switching and browser zoom separately.

Record viewport, inputs, observed behavior and failures. Keep example captures separate
from product captures and concepts. Mark untested combinations unverified.

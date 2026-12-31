# Preparing a visual brief

All three JSON templates are executable fictional examples. Each generates the same
family of proofs so a logo can be judged in context. Use a short working name
and a representative headline even when only the mark will be delivered.

| Field | Meaning and constraint |
| --- | --- |
| brand | Display name, up to 20 characters |
| audience, purpose | The reader (100) and intended action or outcome (200) |
| avoid, review | Explicit exclusions (200) and a single decision to test (180) |
| rights | `fictional` for invented studies, `approved` only with permission for the supplied material |
| motif | `tide`, `bloom` or `ridge`. Check similarity to existing marks before use |
| type | `serif` or `sans` display stack. Labels use a local sans serif |
| paper, ink, accent | Six-digit sRGB hex with #. Ink needs 4.5:1 against paper. Accent needs 3:1 |
| headline, edition, action | Main copy (48), context (34), call to action (32) |

Use a flat UTF-8 object up to 16 KiB. Every field is required. Use printable text with single spaces.
Long words can fail the size test even inside those limits. Favor short Latin-script copy.
The generator estimates widths and enforces minimum source sizes of 52px for headlines,
25px for banner names, 18px for edition labels and 21px for actions. Shorten copy if
it cannot fit. Check actual shaping, language direction and fallback faces at target sizes.
The copy, exclusions and rights declaration need human review. No registry or legal check is performed.

## Output contract

- `logo.svg` and `reverse.svg` are 1200 × 300 editable lockups. `mark.svg` and `mono.svg`
  are 512 × 512 symbols. Backgrounds are separate rectangles.
- `banner.svg` (1200 × 630), `square.svg` (1080 × 1080) and `portrait.svg` (1080 × 1350)
  reflow the same headline and illustration. `baseline.svg` is a generated plain study.
  Text remains text. Edit groups and shapes in a vector editor. Recheck exports after changes.
- `board.html` is a standalone offline proof with embedded images, review question and
  color checks. It does not track subsequent edits to the SVG files. Rebuild after changing the brief.
- `report.json` records dimensions, chosen type sizes, lines, sRGB contrast ratios,
  review reminders and SHA-256 hashes of the other ten files. The ratios apply to
  generated ink or accent on paper, independent of any screenshot content.
- `direction.txt` is optional provider-neutral background guidance using only the selected motif
  and colors. Verify permission, terms, provenance, training/retention settings and any cost
  before an external handoff. No generation provider is configured or called.

## Compare real designs

From this skill directory, use two authorized, redacted, local sRGB PNG exports.
Match viewport, zoom and state. Write specific alternative text for each.

```sh
python3 -I scripts/workshop.py /private/path/brief.json --out /private/path/review-02 \
  --compare /private/path/before.png /private/path/after.png \
  "Search below the fold" "Search in the header"
```

The first pair now shows supplied evidence. The identity examples remain generated concepts.
Use trusted static PNGs only, each at most 5 MiB, 8192px per side and 16 megapixels.
The tool checks chunk structure and checksums, discards metadata and profiles, and embeds
pixels without decoding or redacting them. Check both images in the browser. Do not put
sensitive information in command arguments. Never commit a client board, brief or proof.
If the program exits with status 2, correct the input or choose a fresh destination under
an existing trusted parent. Discard any incomplete folder after an I/O error.

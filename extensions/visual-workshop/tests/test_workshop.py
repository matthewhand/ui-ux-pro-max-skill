"""Exercise the public CLI in a fresh working directory with no project imports."""
import base64
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zlib

SKILL = Path(__file__).resolve().parents[1]
ENTRY = SKILL / "scripts/workshop.py"
TEMPLATES = SKILL / "templates"


class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            self.images.append(dict(attrs))
        if tag in ("script", "iframe", "object", "embed", "link"):
            raise AssertionError(f"unexpected {tag}")


def tiny_png():
    def chunk(name, data):
        return (struct.pack(">I", len(data)) + name + data +
                struct.pack(">I", zlib.crc32(name + data)))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"tEXt", b"Comment\x00private metadata")
            + chunk(b"IDAT", zlib.compress(b"\x00\x12\x34\x56")) + chunk(b"IEND", b""))


class Workshop(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.template = TEMPLATES / "banner.json"
        self.data = json.loads(self.template.read_bytes())

    def invoke(self, *extra, source=None, name="proof", success=True):
        if not source:
            source = self.base / "brief.json"
            source.write_text(json.dumps(self.data), encoding="utf-8")
        target = self.base / name
        result = subprocess.run([sys.executable, "-I", ENTRY, source, "--out", target, *extra],
                                cwd=self.base, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0 if success else 2, result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        if success:
            self.assertEqual(Path(result.stdout.decode().strip()), target / "board.html")
            return {p.name: p.read_bytes() for p in target.iterdir()}
        self.assertFalse(target.exists())
        return result.stderr

    def test_journey_is_deterministic_and_does_not_claim_acceptance(self):
        path = TEMPLATES / "journey.json"
        files = self.invoke("--journey", source=path)
        self.assertEqual(files, self.invoke("--journey", source=path, name="repeat"))
        self.assertEqual(set(files), {"board.html", "report.json"})
        report = json.loads(files["report.json"])
        self.assertEqual(report["declared_actions"],
                         {"desktop": {"before": 7, "after": 5}, "mobile": {"before": 9, "after": 6}})
        self.assertEqual(report["supplied_before_frames"], [])
        self.assertEqual(report["sha256"]["board.html"], hashlib.sha256(files["board.html"]).hexdigest())
        self.assertEqual(len(report["acceptance"]), 11)
        self.assertTrue(all(row["result"] == "unverified" for row in report["acceptance"].values()))
        board = files["board.html"].decode()
        self.assertEqual(board.count("Synthetic before"), 5)
        self.assertEqual(board.count("<b>Conceptual after</b>"), 5)
        self.assertLess(board.index("Acceptance matrix"), board.index("Product impact"))
        self.assertLess(board.index("Product impact"), board.index("Revised plan"))
        self.assertEqual(report["impact"]["choice"], "restructure")
        self.assertEqual(len(report["impact"]["options"]), 6)
        self.assertEqual(len(report["score_order"]), 7)

    def test_windows_menu_review_is_opt_in_and_reproducible(self):
        src = TEMPLATES / "windows-menu.json"
        files = self.invoke("--journey", source=src)
        self.assertEqual(files, self.invoke("--journey", source=src, name="again"))
        report = json.loads(files["report.json"])
        self.assertEqual(report["declared_actions"],
                         {"mouse": {"before": 5, "after": 4}, "keyboard": {"before": 6, "after": 4}})
        self.assertEqual(report["impact"]["choice"], "restructure")
        board = files["board.html"].decode()
        Images().feed(board)
        self.assertIn("Windows menu", board)
        self.assertEqual(board.count("Synthetic before"), 4)
        self.assertEqual(board.count("<b>Conceptual after</b>"), 4)
        checks = report["acceptance"]
        self.assertTrue({"Priority", "Scope", "Status", "Dismissal", "Settings", "Mouse / keyboard",
                         "Scaling", "Recovery", "Error / retry", "Stale"} <= set(checks))
        self.assertTrue({"Touch", "Reflow"}.isdisjoint(checks))
        for item in checks.values():
            self.assertIn(item["target"], board)
            self.assertEqual(item["result"], "unverified")

    def test_windows_menu_requires_both_input_paths(self):
        self.data = json.loads((TEMPLATES / "windows-menu.json").read_bytes())
        self.data["mobile"] = self.data.pop("keyboard")
        self.invoke("--journey", success=False)
        self.data["keyboard"] = self.data.pop("mobile")
        self.data["surface"] = "unknown"
        self.invoke("--journey", success=False)
        self.data.pop("surface")
        self.invoke("--journey", success=False)

    def test_journey_partial_evidence_and_escaping(self):
        self.data = json.loads((TEMPLATES / "journey.json").read_bytes())
        image = self.base / "local.png"
        image.write_bytes(tiny_png())
        self.invoke("--journey", "--capture", "1", image, success=False)
        self.data.update(source="review", baseline="Build 17")
        self.data["frames"][0]["before"] = 'Item "A" <tag>'
        self.data["impact"]["plan"] = "<script>demo</script>"
        files = self.invoke("--journey", "--capture", "1", image, "--capture", "3", image, name="partial")
        board = files["board.html"].decode()
        parsed = Images()
        parsed.feed(board)
        self.assertEqual(len(parsed.images), 2)
        self.assertEqual(parsed.images[0]["alt"], self.data["frames"][0]["before"])
        self.assertEqual(board.count("Before · no capture"), 3)
        self.assertEqual(board.count("Before · supplied capture"), 2)
        self.assertNotIn(str(self.base), board)
        self.assertEqual(json.loads(files["report.json"])["supplied_before_frames"], [1, 3])
        self.invoke("--journey", "--capture", "1", image, "--capture", "1", image, success=False)
        self.invoke("--journey", "--capture", "6", image, success=False)
        self.invoke("--journey", "--compare", image, image, "Old", "New", success=False)
        self.invoke("--capture", "1", image, success=False)

    def test_journey_requires_workflow_and_revised_plan(self):
        invalid = [
            lambda d: d.update(frames=d["frames"][:1]),
            lambda d: d["desktop"].update(before=[]),
            lambda d: d["mobile"].pop("after"),
            lambda d: d["exceptions"].pop("resume"),
            lambda d: d["frames"][1].pop("state"),
            lambda d: d["impact"]["options"].pop("keep"),
            lambda d: d["impact"]["options"]["split"][0].pop(),
            lambda d: d["impact"]["options"]["add"][0].__setitem__(0, True),
            lambda d: d["impact"]["options"]["merge"][0].__setitem__(3, 6),
            lambda d: d["impact"].update(choice="automatic"),
            lambda d: d["impact"].update(reason=""),
            lambda d: d["impact"].pop("rollback"),
            lambda d: d["impact"].pop("acceptance"),
        ]
        for change in invalid:
            self.data = json.loads((TEMPLATES / "journey.json").read_bytes())
            change(self.data)
            self.invoke("--journey", success=False)

    def test_all_templates_reproducible(self):
        for name in ("banner", "logo", "campaign"):
            path = TEMPLATES / (name + ".json")
            files = self.invoke(source=path, name=name)
            self.assertEqual(files, self.invoke(source=path, name=name+"-again"))
            report = json.loads(files.pop("report.json"))
            self.assertEqual({k: hashlib.sha256(v).hexdigest() for k, v in files.items()},
                             report["sha256"])
            self.assertEqual(len(files), 10)
            self.assertEqual(report["comparison"], "generated baseline")
            self.assertEqual(len(report["layouts"]), 3)
            self.assertNotIn(b"Reusable interface check", files["board.html"])
            parser = Images()
            parser.feed(files["board.html"].decode())
            self.assertEqual(len(parser.images), 9)
            for img in parser.images:
                self.assertTrue(img["src"].startswith("data:image/svg+xml;base64,"))
                self.assertIn("alt", img)
            for key in ("banner", "square", "portrait", "logo", "reverse", "mono", "mark", "baseline"):
                root = ET.fromstring(files[key+".svg"])
                self.assertEqual(root.get("role"), "img")
                self.assertEqual(root.get("viewBox"), f"0 0 {root.get('width')} {root.get('height')}")
                self.assertTrue(root[0].text and root[1].text)
                self.assertEqual(root.get("aria-labelledby"), root[0].get("id")+" "+root[1].get("id"))
                if key in report["layouts"]:
                    layout = report["layouts"][key]
                    self.assertGreaterEqual(layout["headline_px"], 52)
                    self.assertEqual(" ".join(layout["lines"]), root[0].text)

    def test_copy_stays_text_and_provider_note_omits_names(self):
        self.data.update(brand='A & B "House"', headline="<script> hi",
                         audience="<i>private</i>", purpose="Sample $brand")
        files = self.invoke()
        self.assertNotIn(b"<script>", files["board.html"])
        self.assertIn(b"&lt;i&gt;private", files["board.html"])
        self.assertIn(b"Sample $brand", files["board.html"])
        self.assertEqual(ET.fromstring(files["banner.svg"])[0].text, self.data["headline"])
        self.assertNotIn(b"House", files["direction.txt"])
        self.assertNotIn(b"private", files["direction.txt"])

    def test_journey_dollar_fields_remain_literal(self):
        self.data = json.loads((TEMPLATES / "journey.json").read_bytes())
        self.data["impact"]["plan"] = "See $goal before choosing $baseline."
        board = self.invoke("--journey")["board.html"]
        self.assertIn(b"See $goal before choosing $baseline.", board)

    def test_png_size_rejected_before_signature_check(self):
        image = self.base / "oversized.png"
        image.write_bytes(b"x" * 5_242_881)
        error = self.invoke("--compare", image, image, "Old", "New", success=False)
        self.assertIn(b"PNG exceeds 5 MiB", error)
        image.write_bytes(b"not a PNG")
        error = self.invoke("--compare", image, image, "Old", "New", success=False)
        self.assertIn(b"expected a PNG signature and IEND trailer", error)

    def test_invalid_fields(self):
        for change in ({"rights": "unknown"}, {"ink": "#AAAAAA"}, {"accent": "#FFFFFF"},
                       {"paper": "url(file)"}, {"type": "remote"}, {"brand": "A\nB"},
                       {"brand": "A\u202e"}, {"purpose": 2}, {"headline": "W"*45},
                       {"unexpected": "data"}, {"action": ""}, {"motif": "custom"}):
            with self.subTest(change=change):
                self.data = dict(json.loads(self.template.read_bytes()), **change)
                self.invoke(success=False)

    def test_extreme_contrast(self):
        self.data.update(ink="#FFFFFF", accent="#FFFFFF", paper="#000000")
        report = json.loads(self.invoke()["report.json"])
        self.assertEqual(report["contrast_on_paper"], {"text": 21, "graphic": 21})

    def test_bad_json(self):
        for raw in (b'{"key":1,"key":2}', b"[]", b"{}", b"\xff", b" "*16385, b"["*1200):
            path = self.base / "bad.json"
            path.write_bytes(raw)
            self.invoke(source=path, success=False)

    def test_existing_output_preserved(self):
        target = self.base / "exists"
        target.mkdir()
        marker = target / "mark.svg"
        marker.write_bytes(b"original")
        result = subprocess.run([sys.executable, "-I", ENTRY, self.template, "--out", target],
                                cwd=self.base, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(marker.read_bytes(), b"original")
        self.assertEqual(list(target.iterdir()), [marker])

    def test_png_pair_and_metadata(self):
        path = self.base / "image.png"
        path.write_bytes(tiny_png())
        files = self.invoke("--compare", path, path, "Old view", "New view")
        parser = Images()
        parser.feed(files["board.html"].decode())
        self.assertIn(b"Reusable interface check", files["board.html"])
        photos = [i for i in parser.images if i["src"].startswith("data:image/png;")]
        self.assertEqual([i["alt"] for i in photos], ["Old view", "New view"])
        for img in photos:
            raw = base64.b64decode(img["src"].split(",")[1])
            self.assertIn(b"IDAT", raw)
            self.assertNotIn(b"private metadata", raw)
        self.assertEqual(json.loads(files["report.json"])["comparison"], "supplied PNGs")

    def test_reject_bad_png_or_alt(self):
        path = self.base / "bad.png"
        for raw in (b"<svg/>", tiny_png().replace(b"private", b"changed"), tiny_png()[:-1]):
            path.write_bytes(raw)
            self.invoke("--compare", path, path, "Old", "New", success=False)
        path.write_bytes(tiny_png())
        self.invoke("--compare", path, path, "", "New", success=False)


if __name__ == "__main__":
    unittest.main()

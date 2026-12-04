import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from argparse import Namespace
from zipfile import ZipFile

from PIL import Image

SKILL = Path(__file__).resolve().parents[1] / "skills/iqiyi-interactive-app-studio"
spec = importlib.util.spec_from_file_location("release", SKILL / "scripts/release.py")
publisher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publisher)


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.build = self.root / "dist"
        self.build.mkdir()
        (self.build / "index.html").write_text('<link rel="stylesheet" href="app.css">')
        (self.build / "app.css").write_text("body{background:#fff}")
        self.data = {"name": "听雨辨节奏", "description": "听音敲节拍",
                     "categories": ["动作反应"], "orientations": ["竖向"], "primary_cover": "square"}
        self.listing = self.root / "listing.json"
        art = self.root / "master.png"
        Image.new("RGB", (192, 154), "#337755").save(art)
        self.args = Namespace(build=self.build, listing=self.listing, art=art,
                              art_square=None, art_landscape=None, art_portrait=None,
                              out=self.root / "v1")

    def run_release(self):
        self.listing.write_text(json.dumps(self.data), "utf-8")
        publisher.release(self.args)

    def test_delivery_matches_form(self):
        self.run_release()
        with ZipFile(self.args.out / "interactive-app.zip") as z:
            self.assertEqual(set(z.namelist()), {"index.html", "app.css"})
            self.assertIsNone(z.testzip())
        result = (self.args.out / "发布资料.md").read_text("utf-8")
        self.assertIn("听雨辨节奏", result)
        self.assertIn("covers/square.jpg", result)
        for key, size in publisher.FORM["cover_sizes"].items():
            cover = self.args.out / f"covers/{key}.jpg"
            self.assertLessEqual(cover.stat().st_size, 5_000_000)
            with Image.open(cover) as image:
                self.assertEqual(image.size, tuple(size))
                self.assertEqual(image.format, "JPEG")
        with self.assertRaises(ValueError):
            self.run_release()

    def test_invalid_form_rejected_without_partial_delivery(self):
        for name, value in [("name", "😀" * 16), ("description", "字" * 21),
                            ("categories", ["自编分类"]), ("orientations", [])]:
            with self.subTest(name=name):
                original = self.data[name]
                self.data[name] = value
                with self.assertRaises(ValueError):
                    self.run_release()
                self.assertFalse(self.args.out.exists())
                self.data[name] = original

    def test_broken_css_asset_and_unsupported_file(self):
        css = self.build / "app.css"
        css.write_text("body{background:url(img/no-such.png)}")
        with self.assertRaisesRegex(ValueError, "no-such.png"):
            self.run_release()
        css.write_text("")
        (self.build / "app.ts").write_text("export {}")
        with self.assertRaisesRegex(ValueError, "app.ts"):
            self.run_release()

    def test_zip_over_limit(self):
        from unittest.mock import patch
        with patch.dict(publisher.FORM, {"zip_max_bytes": 100}):
            with self.assertRaisesRegex(ValueError, "ZIP"):
                self.run_release()
        self.assertFalse(self.args.out.exists())

    def test_missing_index_and_bad_art(self):
        (self.build / "index.html").rename(self.build / "Index.html")
        # Case-insensitive hosts can still locate Index.html by its lowercase alias.
        with self.assertRaisesRegex(ValueError, "index.html"):
            self.run_release()
        (self.build / "Index.html").rename(self.build / "index.html")
        self.args.art.write_bytes(b"bad")
        with self.assertRaises(OSError):
            self.run_release()
        self.assertFalse(self.args.out.exists())

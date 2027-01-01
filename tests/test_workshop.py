import argparse
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from konosuba import workshop


class WorkshopTest(unittest.TestCase):
    def setUp(self):
        output = patch("sys.stdout", new_callable=io.StringIO)
        self.output = output.start()
        self.addCleanup(output.stop)
        parser = argparse.ArgumentParser()
        workshop.configure(parser)
        self.args = parser.parse_args
        env = patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("CIV6_WORKSHOP_ID", None)
        bridge = patch.object(workshop, "steam")
        self.steam = bridge.start()
        self.addCleanup(bridge.stop)

    def test_offline_is_default(self):
        workshop.publish(self.args(["--item-id", "123", "--titles-only"]))
        self.steam.assert_not_called()
        self.assertTrue(self.output.getvalue().isascii())
        self.assertIn("schinese title:", self.output.getvalue())

    def test_read_only_check(self):
        workshop.publish(self.args(["--check-steam", "--titles-only"]))
        plan = self.steam.call_args.args[0]
        self.assertFalse(plan["submit"])
        self.assertIsNone(plan["item"])

    def test_titles_only(self):
        os.environ["CIV6_WORKSHOP_ID"] = "123"
        workshop.publish(self.args(["--titles-only", "--submit"]))
        plan = self.steam.call_args.args[0]
        self.assertEqual(plan["item"], "123")
        self.assertTrue(plan["submit"])
        self.assertIsNone(plan["tags"])
        self.assertIsNone(plan["content"])
        self.assertIsNone(plan["preview"])
        self.assertTrue(all(u["description"] is None for u in plan["updates"]))
        self.assertEqual([u["language"] for u in plan["updates"]], list(workshop.LANGUAGES))

    def test_metadata_only(self):
        workshop.publish(self.args(["--item-id", "123", "--metadata-only", "--submit"]))
        plan = self.steam.call_args.args[0]
        self.assertEqual(plan["tags"], ["Civilizations", "Leaders"])
        self.assertIsNone(plan["content"])
        self.assertIsNone(plan["preview"])
        self.assertTrue(all(u["description"] for u in plan["updates"]))

    def test_create_includes_content_and_shared_body(self):
        cover = Path("assets/images/icons/ICON_BUILDING_EXPLOSION_CIRCLE.png")

        def inspect(plan, tmp):
            self.assertTrue(plan["create"])
            self.assertEqual(plan["tags"], ["Civilizations", "Leaders"])
            self.assertEqual(plan["preview"], str(cover.resolve()))
            self.assertTrue((Path(plan["content"]) / "konosuba.modinfo").is_file())
            self.assertEqual(
                {u["description"] for u in plan["updates"]},
                {Path("docs/workshop.md").read_text("utf8").strip()},
            )

        self.steam.side_effect = inspect
        workshop.publish(self.args(["--create", "--preview", str(cover), "--submit"]))
        self.steam.assert_called_once()

    def test_invalid_targets(self):
        for flags in (
            [],
            ["--create"],
            ["--item-id", "0"],
            ["--item-id", "-1"],
            ["--create", "--titles-only"],
            ["--create", "--metadata-only"],
            ["--item-id", "123", "--metadata-only", "--preview", "art.png"],
            ["--item-id", "123", "--titles-only", "--preview", "art.png"],
        ):
            with self.subTest(flags=flags), self.assertRaises(ValueError):
                workshop.publish(self.args([*flags, "--submit"]))
        self.steam.assert_not_called()

    def test_utf8_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            docs = Path(tmp)
            titles = dict.fromkeys(workshop.LANGUAGES, "标题")
            (docs / "workshop.md").write_text("中" * 2667, "utf8")
            data = docs / "workshop-titles.json"
            data.write_text(json.dumps(titles), "utf8")
            with self.assertRaises(ValueError):
                workshop.metadata(docs, False)
            titles["japanese"] = "日" * 43
            data.write_text(json.dumps(titles), "utf8")
            with self.assertRaises(ValueError):
                workshop.metadata(docs, True)

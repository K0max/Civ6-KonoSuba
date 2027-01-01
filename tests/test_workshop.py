import argparse
import io
import os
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
        self.assertIn("english title:", self.output.getvalue())

    def test_read_only_check(self):
        workshop.publish(self.args(["--check-steam", "--titles-only"]))
        plan = self.steam.call_args.args[0]
        self.assertFalse(plan["submit"])
        self.assertEqual(plan["item"], workshop.load_config()["item_id"])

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
        self.assertCountEqual(
            [u["language"] for u in plan["updates"]], list(workshop.load_config()["titles"])
        )

    def test_metadata_only(self):
        workshop.publish(self.args(["--item-id", "123", "--metadata-only", "--submit"]))
        plan = self.steam.call_args.args[0]
        self.assertEqual(plan["tags"], workshop.load_config()["tags"])
        self.assertIsNone(plan["content"])
        self.assertIsNone(plan["preview"])
        self.assertTrue(all(u["description"] for u in plan["updates"]))

    def test_create_includes_content_and_shared_body(self):
        cover = Path(workshop.load_config()["preview"])

        def inspect(plan, tmp):
            self.assertTrue(plan["create"])
            self.assertIsNone(plan["item"])
            self.assertEqual(plan["tags"], workshop.load_config()["tags"])
            self.assertEqual(plan["preview"], str(cover.resolve()))
            self.assertTrue((Path(plan["content"]) / "konosuba.modinfo").is_file())
            self.assertEqual(
                {u["description"] for u in plan["updates"]},
                {Path(workshop.load_config()["description"]).read_text("utf8").strip()},
            )

        self.steam.side_effect = inspect
        workshop.publish(self.args(["--create", "--submit"]))
        self.steam.assert_called_once()

    def test_invalid_targets(self):
        for flags in (
            ["--item-id", ""],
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

    def test_configured_metadata(self):
        config = workshop.load_config()
        config.update(tags=["Maps"], item_id="345", titles={"japanese": "JP", "english": "EN"})
        with patch.object(workshop, "load_config", return_value=config):
            workshop.publish(self.args(["--metadata-only", "--submit"]))
            plan = self.steam.call_args.args[0]
            self.assertEqual(plan["item"], "345")
            self.assertEqual(plan["tags"], ["Maps"])
            self.assertEqual([u["title"] for u in plan["updates"]], ["EN", "JP"])
            self.assertEqual(plan["game_app_id"], config["game_app_id"])
            self.assertEqual(plan["sdk_app_id"], config["sdk_app_id"])
            config["item_id"] = None
            with self.assertRaises(ValueError):
                workshop.publish(self.args(["--metadata-only", "--submit"]))

    def test_configured_preview(self):
        with patch.object(workshop, "prepare"):
            workshop.publish(self.args(["--preview", "--submit"]))
            self.assertEqual(
                self.steam.call_args.args[0]["preview"],
                str(Path(workshop.load_config()["preview"]).resolve()),
            )

    def test_utf8_limits(self):
        config = workshop.load_config()
        with (
            patch.object(Path, "read_text", return_value="中" * 2667),
            self.assertRaises(ValueError),
        ):
            workshop.metadata(config, False)
        config["titles"]["japanese"] = "日" * 43
        with self.assertRaises(ValueError):
            workshop.metadata(config, True)

"""Offline tests. Run: python -m unittest -v"""
import json
import os
import unittest
from unittest import mock

import playgenre_processor as p


def fixture(name):
    with open(os.path.join(os.path.dirname(__file__), "fixtures", name), encoding="utf-8") as f:
        return f.read()


class SavedPages(unittest.TestCase):
    def test_app_id_and_tags(self):
        [item] = json.loads(fixture("steam_search.json"))["items"]
        self.assertEqual(p.extract_app_id(item["logo"]), 5862810)
        with mock.patch.object(p, "request_with_retry", return_value=fixture("steam_app.html")):
            self.assertEqual(p.scrape_game_details(413150), ["Farming Sim", "RPG"])


class TagIds(unittest.TestCase):
    def test_ids_come_from_steams_list_by_name(self):
        tracked = {
            "point_and_click": {"name": "Point & Click"},
            "pixel_art": {"name": "Pixel Art"},
            "tycoon": {"name": "Tycoon"},
        }
        official = [{"tagid": 1, "name": "Point & Click"}, {"tagid": 2, "name": "Pixel Graphics"}]
        resolved = p.resolve_tag_ids(tracked, official)
        self.assertEqual({k: v["tag_id"] for k, v in resolved.items()}, {"point_and_click": 1, "pixel_art": 2})

    def test_no_ids_are_hardcoded(self):
        self.assertFalse([k for k, v in p.TAGS_TO_TRACK.items() if "tag_id" in v])


class Supply(unittest.TestCase):
    def test_real_total(self):
        with mock.patch.object(p, "request_with_retry", return_value={"total_count": 124019}):
            self.assertEqual(p.get_steam_total_games_for_tag(19), 124019)

    def test_unknown_is_none_not_a_random_number(self):
        for bad in ({"success": 1}, None):
            with mock.patch.object(p, "request_with_retry", return_value=bad):
                self.assertIsNone(p.get_steam_total_games_for_tag(19))


class Publishable(unittest.TestCase):
    GOOD = {"supply_count": 5, "games": [1]}
    TRENDING = {"released": [1], "anticipated": [1], "demo_available": [1]}

    def test_good_run(self):
        self.assertIsNone(p.check_results({"a": self.GOOD, "b": self.GOOD}, 2, self.TRENDING))

    def test_missing_genres_or_counts_block_publishing(self):
        bad = {"supply_count": None, "games": [1]}
        self.assertIn("1 of 2", p.check_results({"a": self.GOOD, "b": bad}, 2, self.TRENDING))
        self.assertIn("1 of 2", p.check_results({"a": self.GOOD}, 2, self.TRENDING))

    def test_empty_trending_list_blocks_publishing(self):
        trending = {**self.TRENDING, "released": []}
        self.assertIn("released", p.check_results({"a": self.GOOD}, 1, trending))


if __name__ == "__main__":
    unittest.main()

"""Offline tests. Run: python -m unittest -v"""
import unittest
from unittest import mock

import playgenre_processor as p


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


if __name__ == "__main__":
    unittest.main()

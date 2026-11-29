#!/usr/bin/env python3
import os
import sys
import unittest
from datetime import date
from types import SimpleNamespace

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..",
                                    "cinnamon-seasonal-wallpaper@polaris", "5.4", "src"))
sys.path.insert(0, ROOT)

from service.seasons import Seasons
from enums.SeasonEnum import SeasonEnum, SeasonCalendarEnum, HemisphereEnum


class DummyPrefs:
    def __init__(self, **kwargs):
        self.season_calendar = SeasonCalendarEnum.METEOROLOGICAL
        self.season_hemisphere = HemisphereEnum.NORTH
        self.period_source = "custom_location"
        self.latitude_auto = 31.2
        self.longitude_auto = 121.5
        self.latitude_custom = 31.2
        self.longitude_custom = 121.5
        self.spring_start = "03-01"
        self.summer_start = "06-01"
        self.autumn_start = "09-01"
        self.winter_start = "12-01"
        self.__dict__.update(kwargs)


class SeasonTests(unittest.TestCase):
    def setUp(self):
        self.service = Seasons()

    def test_meteorological_north(self):
        prefs = DummyPrefs()
        self.assertEqual(self.service.get_current_season(prefs, date(2026, 3, 21)), SeasonEnum.SPRING)
        self.assertEqual(self.service.get_current_season(prefs, date(2026, 7, 1)), SeasonEnum.SUMMER)
        self.assertEqual(self.service.get_current_season(prefs, date(2026, 10, 22)), SeasonEnum.AUTUMN)
        self.assertEqual(self.service.get_current_season(prefs, date(2026, 1, 10)), SeasonEnum.WINTER)
        self.assertEqual(self.service.get_current_season(prefs, date(2026, 12, 1)), SeasonEnum.WINTER)

    def test_south_inverts(self):
        prefs = DummyPrefs(season_hemisphere=HemisphereEnum.SOUTH)
        self.assertEqual(self.service.get_current_season(prefs, date(2026, 7, 1)), SeasonEnum.WINTER)
        self.assertEqual(self.service.get_current_season(prefs, date(2026, 1, 10)), SeasonEnum.SUMMER)

    def test_auto_hemisphere_from_latitude(self):
        prefs = DummyPrefs(season_hemisphere=HemisphereEnum.AUTO, latitude_custom=-33.8)
        self.assertEqual(self.service.resolve_hemisphere(prefs), HemisphereEnum.SOUTH)
        self.assertEqual(self.service.get_current_season(prefs, date(2026, 7, 1)), SeasonEnum.WINTER)

    def test_astronomical(self):
        prefs = DummyPrefs(season_calendar=SeasonCalendarEnum.ASTRONOMICAL)
        self.assertEqual(self.service.get_current_season(prefs, date(2026, 3, 19)), SeasonEnum.WINTER)
        self.assertEqual(self.service.get_current_season(prefs, date(2026, 3, 20)), SeasonEnum.SPRING)

    def test_custom_dates(self):
        prefs = DummyPrefs(
            season_calendar=SeasonCalendarEnum.CUSTOM,
            spring_start="02-04",
            summer_start="05-06",
            autumn_start="08-08",
            winter_start="11-08",
        )
        self.assertEqual(self.service.get_current_season(prefs, date(2026, 2, 5)), SeasonEnum.SPRING)
        self.assertEqual(self.service.get_current_season(prefs, date(2026, 11, 8)), SeasonEnum.WINTER)

    def test_map_standard_names(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("1.jpg", "2.jpg", "3.jpg", "4.jpg", "5.jpg", "6.jpg", "7.jpg", "8.jpg", "9.jpg"):
                open(os.path.join(tmp, name), "w").close()
            mapped = self.service.map_period_images(tmp)
            self.assertEqual(mapped[0], "9.jpg")
            self.assertEqual(mapped[1], "1.jpg")
            self.assertEqual(mapped[4], "4.jpg")

    def test_map_sorted_fallback(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("a.png", "b.png"):
                open(os.path.join(tmp, name), "w").close()
            mapped = self.service.map_period_images(tmp)
            self.assertEqual(len(mapped), 10)
            self.assertEqual(mapped[0], "a.png")
            self.assertEqual(mapped[1], "b.png")
            self.assertEqual(mapped[2], "a.png")

    def test_custom_picks_keep_existing_files(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("dawn.png", "noon.png", "night.png"):
                open(os.path.join(tmp, name), "w").close()
            stored = ["night.png", "dawn.png"] + [""] * 8
            picked = self.service.period_images_for_folder(tmp, stored, True)
            self.assertEqual(picked[0], "night.png")
            self.assertEqual(picked[1], "dawn.png")
            self.assertEqual(picked[2], "noon.png")

    def test_custom_picks_fall_back_when_missing(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            open(os.path.join(tmp, "a.png"), "w").close()
            stored = ["gone.png"] + [""] * 9
            picked = self.service.period_images_for_folder(tmp, stored, True)
            self.assertEqual(picked[0], "a.png")


if __name__ == "__main__":
    unittest.main()

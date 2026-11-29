from datetime import date, datetime

from enums.SeasonEnum import SeasonEnum, SeasonCalendarEnum, HemisphereEnum


class Seasons:
    """ Resolve the current season and map it to a wallpaper set.

    Calendar modes:
      meteorological  3/1, 6/1, 9/1, 12/1
      astronomical    3/20, 6/21, 9/22, 12/21
      custom          user-defined MM-DD starts
    Southern hemisphere swaps spring/autumn and summer/winter.
    """

    METEOROLOGICAL = {
        SeasonEnum.SPRING: (3, 1),
        SeasonEnum.SUMMER: (6, 1),
        SeasonEnum.AUTUMN: (9, 1),
        SeasonEnum.WINTER: (12, 1),
    }

    ASTRONOMICAL = {
        SeasonEnum.SPRING: (3, 20),
        SeasonEnum.SUMMER: (6, 21),
        SeasonEnum.AUTUMN: (9, 22),
        SeasonEnum.WINTER: (12, 21),
    }

    STANDARD_PERIOD_FILES = [
        "9.jpg", "1.jpg", "2.jpg", "3.jpg", "4.jpg",
        "5.jpg", "6.jpg", "7.jpg", "8.jpg", "9.jpg",
    ]

    IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".svg", ".webp")

    def parse_mmdd(self, raw: str, fallback: tuple) -> tuple:
        try:
            parts = str(raw).strip().replace("/", "-").split("-")
            month, day = int(parts[0]), int(parts[1])
            if 1 <= month <= 12 and 1 <= day <= 31:
                return (month, day)
        except Exception:
            pass
        return fallback

    def starts_for(self, calendar: str, prefs=None) -> dict:
        if calendar == SeasonCalendarEnum.ASTRONOMICAL:
            return dict(self.ASTRONOMICAL)
        if calendar == SeasonCalendarEnum.CUSTOM and prefs is not None:
            return {
                SeasonEnum.SPRING: self.parse_mmdd(getattr(prefs, "spring_start", "03-01"), (3, 1)),
                SeasonEnum.SUMMER: self.parse_mmdd(getattr(prefs, "summer_start", "06-01"), (6, 1)),
                SeasonEnum.AUTUMN: self.parse_mmdd(getattr(prefs, "autumn_start", "09-01"), (9, 1)),
                SeasonEnum.WINTER: self.parse_mmdd(getattr(prefs, "winter_start", "12-01"), (12, 1)),
            }
        return dict(self.METEOROLOGICAL)

    def northern_season(self, today: date, starts: dict) -> str:
        ordered = sorted(
            starts.items(),
            key=lambda item: item[1][0] * 100 + item[1][1],
        )
        current = ordered[-1][0]
        md = today.month * 100 + today.day
        for season, (month, day) in ordered:
            if md >= month * 100 + day:
                current = season
        return current

    def invert_hemisphere(self, season: str) -> str:
        return {
            SeasonEnum.SPRING: SeasonEnum.AUTUMN,
            SeasonEnum.SUMMER: SeasonEnum.WINTER,
            SeasonEnum.AUTUMN: SeasonEnum.SPRING,
            SeasonEnum.WINTER: SeasonEnum.SUMMER,
        }.get(season, season)

    def resolve_hemisphere(self, prefs) -> str:
        value = getattr(prefs, "season_hemisphere", HemisphereEnum.NORTH) or HemisphereEnum.NORTH
        if value != HemisphereEnum.AUTO:
            return value

        latitude = 0.0
        try:
            if getattr(prefs, "period_source", "") == "custom_location":
                latitude = float(prefs.latitude_custom or 0)
            else:
                latitude = float(prefs.latitude_auto or 0)
                if latitude == 0:
                    latitude = float(prefs.latitude_custom or 0)
        except Exception:
            latitude = 0.0
        return HemisphereEnum.SOUTH if latitude < 0 else HemisphereEnum.NORTH

    def get_current_season(self, prefs, today: date = None) -> str:
        today = today or date.today()
        calendar = getattr(prefs, "season_calendar", SeasonCalendarEnum.METEOROLOGICAL)
        starts = self.starts_for(calendar, prefs)
        season = self.northern_season(today, starts)
        if self.resolve_hemisphere(prefs) == HemisphereEnum.SOUTH:
            season = self.invert_hemisphere(season)
        return season

    def season_range_label(self, prefs, season: str) -> str:
        starts = self.starts_for(getattr(prefs, "season_calendar", SeasonCalendarEnum.METEOROLOGICAL), prefs)
        if self.resolve_hemisphere(prefs) == HemisphereEnum.SOUTH:
            lookup = self.invert_hemisphere(season)
        else:
            lookup = season
        month, day = starts.get(lookup, (1, 1))
        return "%02d-%02d" % (month, day)

    def list_images(self, folder: str) -> list:
        import os
        if not folder or not os.path.isdir(folder):
            return []
        items = []
        try:
            for name in os.listdir(folder):
                if name.lower().endswith(self.IMAGE_EXTENSIONS) and not name.startswith("."):
                    items.append(name)
        except OSError:
            return []
        items.sort()
        return items

    def map_period_images(self, folder: str) -> list:
        files = self.list_images(folder)
        if not files:
            return list(self.STANDARD_PERIOD_FILES)

        lower = {name.lower(): name for name in files}
        if all(name in lower for name in ("1.jpg", "2.jpg", "3.jpg", "4.jpg", "9.jpg")):
            return [lower.get(item, item) for item in self.STANDARD_PERIOD_FILES]

        mapped = []
        for index in range(10):
            mapped.append(files[index % len(files)])
        return mapped

    def period_images_for_folder(self, folder: str, stored: list, use_custom_picks: bool) -> list:
        mapped = self.map_period_images(folder)
        if not use_custom_picks:
            return mapped
        files = set(self.list_images(folder))
        stored = list(stored or [])
        if len(stored) < 10:
            stored.extend([""] * (10 - len(stored)))
        if not files:
            return stored[:10] if any(stored) else mapped
        result = []
        for i in range(10):
            name = stored[i] if i < len(stored) else ""
            result.append(name if name in files else mapped[i])
        return result

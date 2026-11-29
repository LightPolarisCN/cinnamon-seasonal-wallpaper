import os
import json
import copy


UUID = "cinnamon-seasonal-wallpaper@polaris"


class Cinnamon_Pref_Handler:
    """Load and store Cinnamon spice preferences, including seasonal wallpaper keys."""

    def __init__(self) -> None:
        self.pref_location = os.path.expanduser("~") + \
            "/.config/cinnamon/spices/%s/%s.json" % (UUID, UUID)
        self.schema_location = os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__)))) + "/settings-schema.json"
        self.load_preferences()

    def extract_json(self, parameter: str, default=""):
        try:
            return self.pref_data[parameter]["value"]
        except Exception:
            return default

    def _schema_defaults(self) -> dict:
        try:
            with open(self.schema_location, "r") as schema_file:
                schema = json.load(schema_file)
            defaults = {}
            for key, spec in schema.items():
                defaults[key] = {
                    "type": spec.get("type", "generic"),
                    "value": copy.deepcopy(spec.get("default", "")),
                }
            return defaults
        except Exception:
            return {}

    def _ensure_pref_file(self):
        directory = os.path.dirname(self.pref_location)
        os.makedirs(directory, exist_ok=True)
        if not os.path.isfile(self.pref_location):
            with open(self.pref_location, "w") as pref_file:
                json.dump(self._schema_defaults(), pref_file, indent=4)

    def _merge_missing_keys(self):
        defaults = self._schema_defaults()
        changed = False
        for key, spec in defaults.items():
            if key not in self.pref_data:
                self.pref_data[key] = spec
                changed = True
        if changed:
            self._write_file()

    def load_preferences(self):
        self._ensure_pref_file()
        try:
            with open(self.pref_location, "r") as pref_file:
                self.pref_data = json.load(pref_file)
        except Exception:
            self.pref_data = self._schema_defaults()
        self._merge_missing_keys()

        self.first_start = self.extract_json("first_start", True)
        self.picture_aspect = self.extract_json("picture_aspect", "zoom")
        self.dynamic_background_color = self.extract_json("dynamic_background_color", True)
        self.image_source = self.extract_json("image_source", "image_set")
        self.selected_image_set = self.extract_json("selected_image_set", "lakeside")
        self.source_folder = self.extract_json("source_folder", "")

        self.period_images = [
            self.extract_json("period_0_image", "9.jpg"),
            self.extract_json("period_1_image", "1.jpg"),
            self.extract_json("period_2_image", "2.jpg"),
            self.extract_json("period_3_image", "3.jpg"),
            self.extract_json("period_4_image", "4.jpg"),
            self.extract_json("period_5_image", "5.jpg"),
            self.extract_json("period_6_image", "6.jpg"),
            self.extract_json("period_7_image", "7.jpg"),
            self.extract_json("period_8_image", "8.jpg"),
            self.extract_json("period_9_image", "9.jpg"),
        ]

        self.period_source = self.extract_json("period_source", "network_location")
        self.location_refresh_intervals = self.extract_json("location_refresh_intervals", 15)
        self.network_location_provider = self.extract_json("network_location_provider", "geojs.io")
        self.latitude_auto = self.extract_json("latitude_auto", 0)
        self.longitude_auto = self.extract_json("longitude_auto", 0)
        self.latitude_custom = self.extract_json("latitude_custom", 0)
        self.longitude_custom = self.extract_json("longitude_custom", 0)

        self.period_custom_start_time = [
            self.extract_json("period_0_custom_start_time", "00:00"),
            self.extract_json("period_1_custom_start_time", "05:00"),
            self.extract_json("period_2_custom_start_time", "07:00"),
            self.extract_json("period_3_custom_start_time", "09:00"),
            self.extract_json("period_4_custom_start_time", "11:00"),
            self.extract_json("period_5_custom_start_time", "13:00"),
            self.extract_json("period_6_custom_start_time", "15:00"),
            self.extract_json("period_7_custom_start_time", "17:00"),
            self.extract_json("period_8_custom_start_time", "19:00"),
            self.extract_json("period_9_custom_start_time", "21:00"),
        ]

        self.login_image = self.extract_json("login_image", False)

        self.season_enabled = self.extract_json("season_enabled", True)
        self.season_calendar = self.extract_json("season_calendar", "meteorological")
        self.season_hemisphere = self.extract_json("season_hemisphere", "auto")
        self.season_notify = self.extract_json("season_notify", True)
        self.last_season = self.extract_json("last_season", "")
        self.spring_start = self.extract_json("spring_start", "03-01")
        self.summer_start = self.extract_json("summer_start", "06-01")
        self.autumn_start = self.extract_json("autumn_start", "09-01")
        self.winter_start = self.extract_json("winter_start", "12-01")
        self.spring_source = self.extract_json("spring_source", "image_set")
        self.spring_image_set = self.extract_json("spring_image_set", "lakeside")
        self.spring_folder = self.extract_json("spring_folder", "")
        self.summer_source = self.extract_json("summer_source", "image_set")
        self.summer_image_set = self.extract_json("summer_image_set", "island")
        self.summer_folder = self.extract_json("summer_folder", "")
        self.autumn_source = self.extract_json("autumn_source", "image_set")
        self.autumn_image_set = self.extract_json("autumn_image_set", "mountains")
        self.autumn_folder = self.extract_json("autumn_folder", "")
        self.winter_source = self.extract_json("winter_source", "image_set")
        self.winter_image_set = self.extract_json("winter_image_set", "aurora")
        self.winter_folder = self.extract_json("winter_folder", "")
        self.spring_period_images = self._period_list("spring_period_images")
        self.summer_period_images = self._period_list("summer_period_images")
        self.autumn_period_images = self._period_list("autumn_period_images")
        self.winter_period_images = self._period_list("winter_period_images")

    def _period_list(self, key: str) -> list:
        value = self.extract_json(key, [])
        if not isinstance(value, list):
            value = []
        value = list(value)
        if len(value) < 10:
            value.extend([""] * (10 - len(value)))
        return value[:10]

    def season_period_images(self, season: str) -> list:
        return getattr(self, "%s_period_images" % season)

    def set_season_period_images(self, season: str, images: list):
        setattr(self, "%s_period_images" % season, self._normalize_period_list(images))

    def _normalize_period_list(self, images) -> list:
        value = list(images or [])
        if len(value) < 10:
            value.extend([""] * (10 - len(value)))
        return value[:10]

    def value_to_json(self, parameter: str, value):
        try:
            self.pref_data[parameter]["value"] = value
        except Exception:
            self.pref_data[parameter] = {
                "type": "generic",
                "value": value,
            }

    def _write_file(self):
        os.makedirs(os.path.dirname(self.pref_location), exist_ok=True)
        with open(self.pref_location, "w") as pref_file:
            json.dump(self.pref_data, pref_file, separators=(",", ":"), indent=4)

    def store_preferences(self):
        self.value_to_json("first_start", self.first_start)
        self.value_to_json("picture_aspect", self.picture_aspect)
        self.value_to_json("dynamic_background_color", self.dynamic_background_color)
        self.value_to_json("image_source", self.image_source)
        self.value_to_json("selected_image_set", self.selected_image_set)
        self.value_to_json("source_folder", self.source_folder)
        self.value_to_json("period_0_image", self.period_images[0])
        self.value_to_json("period_1_image", self.period_images[1])
        self.value_to_json("period_2_image", self.period_images[2])
        self.value_to_json("period_3_image", self.period_images[3])
        self.value_to_json("period_4_image", self.period_images[4])
        self.value_to_json("period_5_image", self.period_images[5])
        self.value_to_json("period_6_image", self.period_images[6])
        self.value_to_json("period_7_image", self.period_images[7])
        self.value_to_json("period_8_image", self.period_images[8])
        self.value_to_json("period_9_image", self.period_images[9])
        self.value_to_json("period_source", self.period_source)
        self.value_to_json("location_refresh_intervals", self.location_refresh_intervals)
        self.value_to_json("network_location_provider", self.network_location_provider)
        self.value_to_json("latitude_auto", self.latitude_auto)
        self.value_to_json("longitude_auto", self.longitude_auto)
        self.value_to_json("latitude_custom", self.latitude_custom)
        self.value_to_json("longitude_custom", self.longitude_custom)
        self.value_to_json("period_0_custom_start_time", self.period_custom_start_time[0])
        self.value_to_json("period_1_custom_start_time", self.period_custom_start_time[1])
        self.value_to_json("period_2_custom_start_time", self.period_custom_start_time[2])
        self.value_to_json("period_3_custom_start_time", self.period_custom_start_time[3])
        self.value_to_json("period_4_custom_start_time", self.period_custom_start_time[4])
        self.value_to_json("period_5_custom_start_time", self.period_custom_start_time[5])
        self.value_to_json("period_6_custom_start_time", self.period_custom_start_time[6])
        self.value_to_json("period_7_custom_start_time", self.period_custom_start_time[7])
        self.value_to_json("period_8_custom_start_time", self.period_custom_start_time[8])
        self.value_to_json("period_9_custom_start_time", self.period_custom_start_time[9])
        self.value_to_json("login_image", self.login_image)
        self.value_to_json("season_enabled", self.season_enabled)
        self.value_to_json("season_calendar", self.season_calendar)
        self.value_to_json("season_hemisphere", self.season_hemisphere)
        self.value_to_json("season_notify", self.season_notify)
        self.value_to_json("last_season", self.last_season)
        self.value_to_json("spring_start", self.spring_start)
        self.value_to_json("summer_start", self.summer_start)
        self.value_to_json("autumn_start", self.autumn_start)
        self.value_to_json("winter_start", self.winter_start)
        self.value_to_json("spring_source", self.spring_source)
        self.value_to_json("spring_image_set", self.spring_image_set)
        self.value_to_json("spring_folder", self.spring_folder)
        self.value_to_json("summer_source", self.summer_source)
        self.value_to_json("summer_image_set", self.summer_image_set)
        self.value_to_json("summer_folder", self.summer_folder)
        self.value_to_json("autumn_source", self.autumn_source)
        self.value_to_json("autumn_image_set", self.autumn_image_set)
        self.value_to_json("autumn_folder", self.autumn_folder)
        self.value_to_json("winter_source", self.winter_source)
        self.value_to_json("winter_image_set", self.winter_image_set)
        self.value_to_json("winter_folder", self.winter_folder)
        self.value_to_json("spring_period_images", self._normalize_period_list(self.spring_period_images))
        self.value_to_json("summer_period_images", self._normalize_period_list(self.summer_period_images))
        self.value_to_json("autumn_period_images", self._normalize_period_list(self.autumn_period_images))
        self.value_to_json("winter_period_images", self._normalize_period_list(self.winter_period_images))
        self._write_file()

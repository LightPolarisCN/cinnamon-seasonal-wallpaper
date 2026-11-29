import gi
gi.require_version("Gdk", "3.0")
from gi.repository import Gio, Gdk, GLib

import os
import shlex
import subprocess
import getpass
from datetime import datetime, time, date

from PIL import Image

from service.cinnamon_pref_handler import *
from service.suntimes import *
from service.time_bar_chart import *
from service.location import *
from service.seasons import Seasons
from enums.PeriodSourceEnum import *
from enums.ImageSourceEnum import ImageSourceEnum
from enums.SeasonEnum import SeasonEnum, SeasonCalendarEnum, HemisphereEnum
from i18n import _


class Main_View_Model:
    """Application view-model: time periods, location, and seasonal wallpaper sets."""

    UUID = "cinnamon-seasonal-wallpaper@polaris"
    KNOWN_IMAGE_SETS = [
        "aurora", "beach", "bitday", "cliffs", "desert", "earth",
        "gradient", "island", "lake", "lakeside", "mountains", "sahara",
    ]
    ORIGINAL_UUID = "cinnamon-dynamic-wallpaper@TobiZog"

    def __init__(self) -> None:
        self.WORKING_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.RES_DIR = self.WORKING_DIR + "/res"
        self.IMAGES_DIR = self.RES_DIR + "/images"
        self.SEASONS_DIR = self.IMAGES_DIR + "/seasons"
        self.GLADE_URI = self.RES_DIR + "/preferences.glade"
        self.TIMEBAR_URI = self.WORKING_DIR + "/src/time_bar.svg"
        self.TIMEBAR_URI_POLYLINES = self.WORKING_DIR + "/src/time_bar_polylines.svg"
        self.PREF_URI = os.path.expanduser("~") + \
            "/.config/cinnamon/spices/%s/%s.json" % (self.UUID, self.UUID)

        self.image_sets = list(self.KNOWN_IMAGE_SETS)
        self.picture_aspects = ["centered", "scaled", "stretched", "zoom", "spanned"]
        self.network_location_provider = ["geojs.io", "ip-api.com", "ipwho.is"]
        self.season_calendars = [
            SeasonCalendarEnum.METEOROLOGICAL,
            SeasonCalendarEnum.ASTRONOMICAL,
            SeasonCalendarEnum.CUSTOM,
        ]
        self.season_hemispheres = [
            HemisphereEnum.AUTO,
            HemisphereEnum.NORTH,
            HemisphereEnum.SOUTH,
        ]

        self.cinnamon_prefs = Cinnamon_Pref_Handler()
        self.time_bar_chart = Time_Bar_Chart()
        self.suntimes = Suntimes()
        self.location = Location()
        self.seasons = Seasons()

        self.background_settings = Gio.Settings.new("org.cinnamon.desktop.background")

        self.display = Gdk.Display.get_default()
        self.screen_height = self.display.get_monitor(0).get_geometry().height
        self.breakpoint_ui = 1000
        self.current_image_uri = ""
        self.current_season = SeasonEnum.SPRING

        self._discover_image_sets()
        self._ensure_default_folders()

    def _discover_image_sets(self):
        found = []
        for name in self.KNOWN_IMAGE_SETS:
            if self.find_image_set_folder(name):
                found.append(name)
        if found:
            self.image_sets = found

    def _ensure_default_folders(self):
        for season in SeasonEnum.ALL:
            path = os.path.join(self.SEASONS_DIR, season)
            os.makedirs(path, exist_ok=True)
            folder_attr = "%s_folder" % season
            if not getattr(self.cinnamon_prefs, folder_attr, ""):
                setattr(self.cinnamon_prefs, folder_attr, path + "/")

        if not self.cinnamon_prefs.source_folder:
            spring = self.resolve_season_folder(SeasonEnum.SPRING)
            self.cinnamon_prefs.source_folder = spring if spring.endswith("/") else spring + "/"

    def find_image_set_folder(self, name: str) -> str:
        candidates = [
            os.path.join(self.IMAGES_DIR, "included_image_sets", name),
            os.path.expanduser("~/.local/share/cinnamon/extensions/%s/5.4/res/images/included_image_sets/%s" % (
                self.ORIGINAL_UUID, name)),
            os.path.expanduser("~/.local/share/cinnamon/extensions/%s/res/images/included_image_sets/%s" % (
                self.ORIGINAL_UUID, name)),
            "/usr/share/cinnamon/extensions/%s/5.4/res/images/included_image_sets/%s" % (
                self.ORIGINAL_UUID, name),
        ]
        for path in candidates:
            if os.path.isdir(path) and self.seasons.list_images(path):
                return path if path.endswith("/") else path + "/"
        return ""

    def heic_extract_folder(self, season: str = None) -> str:
        if season:
            path = os.path.join(self.IMAGES_DIR, "extracted_images", season)
        else:
            path = os.path.join(self.IMAGES_DIR, "extracted_images")
        return path if path.endswith("/") else path + "/"

    def resolve_season_folder(self, season: str = None) -> str:
        season = season or self.seasons.get_current_season(self.cinnamon_prefs)
        source = getattr(self.cinnamon_prefs, "%s_source" % season, "image_set")
        if source in ("source_folder", "heic_file"):
            folder = getattr(self.cinnamon_prefs, "%s_folder" % season, "") or ""
            folder = os.path.expanduser(folder)
            if folder and os.path.isdir(folder):
                return folder if folder.endswith("/") else folder + "/"
            if source == "heic_file":
                heic_folder = self.heic_extract_folder(season)
                if os.path.isdir(heic_folder):
                    return heic_folder

        image_set = getattr(self.cinnamon_prefs, "%s_image_set" % season, "") \
            or SeasonEnum.DEFAULT_IMAGE_SET.get(season, "lakeside")
        found = self.find_image_set_folder(image_set)
        if found:
            return found

        fallback = os.path.join(self.SEASONS_DIR, season)
        if os.path.isdir(fallback):
            return fallback if fallback.endswith("/") else fallback + "/"
        return self.cinnamon_prefs.source_folder or (fallback + "/")

    def stored_period_images(self, season: str = None) -> list:
        if season:
            return list(self.cinnamon_prefs.season_period_images(season))
        return list(self.cinnamon_prefs.period_images or [])

    def resolve_folder_and_images(self, season: str = None):
        if season:
            folder = self.resolve_season_folder(season)
            source = getattr(self.cinnamon_prefs, "%s_source" % season, "image_set")
            custom = source in ("source_folder", "heic_file")
            images = self.seasons.period_images_for_folder(
                folder, self.stored_period_images(season), custom)
            return folder, images, season
        folder = self.cinnamon_prefs.source_folder or ""
        custom = self.cinnamon_prefs.image_source != ImageSourceEnum.IMAGESET
        images = self.seasons.period_images_for_folder(
            folder, self.stored_period_images(), custom)
        return folder, images, ""

    def resolve_active_folder_and_images(self):
        if self.cinnamon_prefs.season_enabled:
            self.current_season = self.seasons.get_current_season(self.cinnamon_prefs)
            return self.resolve_folder_and_images(self.current_season)
        return self.resolve_folder_and_images()

    def notify_season_change(self, season: str):
        if season == self.cinnamon_prefs.last_season:
            return
        if self.cinnamon_prefs.season_notify and self.cinnamon_prefs.last_season:
            label = _(SeasonEnum.LABELS.get(season, season))
            try:
                subprocess.Popen([
                    "notify-send",
                    "-a", _("Cinnamon Seasonal Wallpaper"),
                    "-i", "preferences-desktop-wallpaper",
                    _("Season changed"),
                    _("Now using the %s wallpaper set.") % label,
                ])
            except Exception:
                pass
        self.cinnamon_prefs.last_season = season
        self.cinnamon_prefs.store_preferences()

    def refresh_charts(self):
        time_periods_min = []
        start_times = self.calulate_time_periods()
        for item in start_times:
            time_periods_min.append(item.hour * 60 + item.minute)

        if self.screen_height < self.breakpoint_ui:
            bar_width = 1150
            bar_height = 110
        else:
            bar_width = 1300
            bar_height = 150

        self.time_bar_chart.create_bar_chart_with_polylines(
            self.TIMEBAR_URI_POLYLINES, bar_width, bar_height, time_periods_min)
        self.time_bar_chart.create_bar_chart(
            self.TIMEBAR_URI, bar_width, bar_height, time_periods_min)

    def refresh_location(self) -> bool:
        current_location = self.location.get_location(self.cinnamon_prefs.network_location_provider)
        if current_location["success"]:
            self.cinnamon_prefs.latitude_auto = current_location["latitude"]
            self.cinnamon_prefs.longitude_auto = current_location["longitude"]
        return current_location["success"]

    def string_to_time_converter(self, raw_str: str) -> time:
        hour = raw_str[0:raw_str.find(":")]
        minute = raw_str[raw_str.find(":") + 1:]
        return time(hour=int(hour), minute=int(minute))

    def time_to_string_converter(self, _time: time) -> str:
        return "{:0>2}:{:0>2}".format(_time.hour, _time.minute)

    def _fallback_periods(self):
        result = []
        for i in range(0, 10):
            try:
                result.append(self.string_to_time_converter(self.cinnamon_prefs.period_custom_start_time[i]))
            except Exception:
                result.append(time(hour=i * 2, minute=0))
        return result

    def calulate_time_periods(self):
        if self.cinnamon_prefs.period_source == PeriodSourceEnum.CUSTOMTIMEPERIODS:
            return self._fallback_periods()
        try:
            if self.cinnamon_prefs.period_source == PeriodSourceEnum.NETWORKLOCATION:
                self.suntimes.calc_suntimes(self.cinnamon_prefs.latitude_auto, self.cinnamon_prefs.longitude_auto)
            elif self.cinnamon_prefs.period_source == PeriodSourceEnum.CUSTOMLOCATION:
                self.suntimes.calc_suntimes(self.cinnamon_prefs.latitude_custom, self.cinnamon_prefs.longitude_custom)
            result = getattr(self.suntimes, "day_periods", None)
            if result and len(result) >= 10 and all(item is not None for item in result):
                return result
        except Exception:
            pass
        return self._fallback_periods()

    def refresh_image(self):
        start_times = self.calulate_time_periods()
        time_now = time(datetime.now().hour, datetime.now().minute)
        folder, images, season = self.resolve_active_folder_and_images()

        if not folder.endswith("/"):
            folder = folder + "/"
        fallback_name = images[9] if len(images) > 9 else (images[-1] if images else "9.jpg")
        self.current_image_uri = folder + fallback_name

        try:
            for i in range(0, 9):
                if start_times[i] <= time_now and time_now < start_times[i + 1]:
                    self.current_image_uri = folder + images[i]
                    break
        except Exception:
            pass

        if not os.path.isfile(self.current_image_uri):
            available = self.seasons.list_images(folder)
            if available:
                self.current_image_uri = folder + available[0]

        if os.path.isfile(self.current_image_uri):
            self.background_settings["picture-uri"] = "file://" + self.current_image_uri

        if self.cinnamon_prefs.login_image and os.path.isfile(self.current_image_uri):
            directory = "/usr/share/pixmaps/cinnamon_dynamic_wallpaper"
            if not os.path.isdir(directory):
                subprocess.run(["pkexec", "install", "-o", getpass.getuser(), "-d", directory])
            os.system('cp "%s" "%s/login_image.jpg"' % (self.current_image_uri, directory))

        self.background_settings["picture-options"] = self.cinnamon_prefs.picture_aspect or "zoom"

        if season:
            self.notify_season_change(season)

    def get_images_from_folder(self, URI: str) -> list:
        if not URI or not os.path.isdir(URI):
            return []
        return self.seasons.list_images(URI)

    def extract_heic_file(self, file_uri: str, dest_folder: str = None) -> bool:
        try:
            extract_folder = dest_folder or self.heic_extract_folder()
            if not extract_folder.endswith("/"):
                extract_folder += "/"
            file_name: str = file_uri[file_uri.rfind("/") + 1:]
            file_name = file_name[:file_name.rfind(".")]
            os.makedirs(extract_folder, exist_ok=True)
            for file in self.get_images_from_folder(extract_folder):
                os.remove(extract_folder + file)
            command = "%s %s -quality 100%% %s" % (
                self.get_imagemagick_prompt(),
                shlex.quote(file_uri),
                shlex.quote(extract_folder + file_name + ".jpg"),
            )
            os.system(command)
            return bool(self.get_images_from_folder(extract_folder))
        except Exception:
            return False

    def set_background_gradient(self):
        try:
            im = Image.open(self.current_image_uri)
            pix = im.load()
            width, height = im.size
            top_color = pix[width / 2, 0]
            bottom_color = pix[width / 2, height - 1]
            self.background_settings["color-shading-type"] = "vertical"
            if self.cinnamon_prefs.dynamic_background_color:
                self.background_settings["primary-color"] = "#%x%x%x" % (top_color[0], top_color[1], top_color[2])
                self.background_settings["secondary-color"] = "#%x%x%x" % (bottom_color[0], bottom_color[1], bottom_color[2])
            else:
                self.background_settings["primary-color"] = "#000000"
                self.background_settings["secondary-color"] = "#000000"
        except Exception:
            self.background_settings["primary-color"] = "#000000"
            self.background_settings["secondary-color"] = "#000000"

    def set_login_image(self):
        file_content = ""
        file_location = self.WORKING_DIR + "/slick-greeter.conf"
        if self.cinnamon_prefs.login_image:
            self.refresh_image()
            if os.path.isfile("/etc/lightdm/slick-greeter.conf"):
                with open("/etc/lightdm/slick-greeter.conf", "r") as conf_file:
                    for line in conf_file.readlines():
                        if not line.startswith("background"):
                            file_content += line
                        elif line.endswith("cinnamon_dynamic_wallpaper/login_image.jpg"):
                            return
            else:
                file_content = "[Greeter]\n"
            file_content += "background=/usr/share/pixmaps/cinnamon_dynamic_wallpaper/login_image.jpg"
            with open(file_location, "w") as conf_file:
                conf_file.write(file_content)
            if os.path.isfile("/etc/lightdm/slick-greeter.conf"):
                subprocess.call(["pkexec", "mv", "/etc/lightdm/slick-greeter.conf", "/etc/lightdm/slick-greeter.conf.backup"])
                subprocess.call(["pkexec", "mv", file_location, "/etc/lightdm/"])
            else:
                subprocess.call(["pkexec", "mv", file_location, "/etc/lightdm/"])
        else:
            self.reset_login_image()

    def reset_login_image(self):
        if os.path.isfile("/etc/lightdm/slick-greeter.conf.backup"):
            subprocess.call(["pkexec", "rm", "/etc/lightdm/slick-greeter.conf"])
            subprocess.call(["pkexec", "mv", "/etc/lightdm/slick-greeter.conf.backup", "/etc/lightdm/slick-greeter.conf"])

    def check_for_imagemagick(self) -> bool:
        if GLib.find_program_in_path("convert") is not None:
            return True
        if GLib.find_program_in_path("imagemagick") is not None:
            return True
        return False

    def get_imagemagick_prompt(self) -> str:
        if GLib.find_program_in_path("convert") is not None:
            return "convert"
        if GLib.find_program_in_path("imagemagick") is not None:
            return "imagemagick convert"
        return "convert"

    def current_season_summary(self) -> str:
        season = self.seasons.get_current_season(self.cinnamon_prefs)
        folder = self.resolve_season_folder(season)
        count = len(self.seasons.list_images(folder))
        hemisphere = self.seasons.resolve_hemisphere(self.cinnamon_prefs)
        hemisphere_label = {
            HemisphereEnum.NORTH: _("northern hemisphere"),
            HemisphereEnum.SOUTH: _("southern hemisphere"),
        }.get(hemisphere, hemisphere)
        label = _(SeasonEnum.LABELS.get(season, season))
        today = date.today().strftime("%Y-%m-%d")
        return _("Today %(date)s · %(season)s (%(hemisphere)s) · %(count)d images in %(folder)s") % {
            "date": today,
            "season": label,
            "hemisphere": hemisphere_label,
            "count": count,
            "folder": folder,
        }

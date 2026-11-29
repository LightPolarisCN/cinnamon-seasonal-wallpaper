# Cinnamon Seasonal Wallpaper

English | [简体中文](README_CN.md)

A dynamic wallpaper extension for Linux Mint / Cinnamon. Based on [cinnamon-dynamic-wallpaper](https://github.com/TobiZog/cinnamon-dynamic-wallpaper), it adds four independent wallpaper sets for spring, summer, autumn and winter on top of the original "10 time periods a day" switching.

Within a day it still changes with sunrise/sunset (or custom periods); once a season boundary is crossed, the whole wallpaper set switches to the matching season.

## Features

- A dedicated wallpaper set for each of spring / summer / autumn / winter
- Season calendar: meteorological (Mar 1, Jun 1, Sep 1, Dec 1), astronomical (Mar 20, Jun 21, Sep 22, Dec 21), or custom MM-DD
- Northern / southern hemisphere, or auto-detected from latitude
- Each season can use a built-in image set, a HEIC file, or a custom folder; HEIC / folder sources let you pick the photo for each period
- Keeps the original 10 daytime periods, network location, custom latitude/longitude, HEIC import, login-screen wallpaper and dynamic gradient background
- If the original `cinnamon-dynamic-wallpaper@TobiZog` is installed, its 12 built-in image sets (aurora, island, lakeside, ...) are reused automatically
- Ships 9 placeholder images per season, so it works right away without the original image sets

## Installation

```bash
git clone https://github.com/LightPolarisCN/cinnamon-seasonal-wallpaper.git
cd cinnamon-seasonal-wallpaper
./install.sh
```

Or copy manually:

```bash
cp -r cinnamon-seasonal-wallpaper@polaris ~/.local/share/cinnamon/extensions/
```

Then:

1. Open System Settings → Extensions
2. Enable **Cinnamon Seasonal Wallpaper**
3. Click the gear icon to open the settings window
4. On the **Wallpapers** page, choose a set for each season (built-in image set, HEIC, or custom folder), then click Apply / OK
5. HEIC / custom folder sources show 10 period dropdowns, so you can pick a photo for each period
6. Turn off "Enable seasonal wallpaper" and the same page reverts to the year-round image set / HEIC / source folder

Dependencies: Python 3, GTK 3, PyGObject, Pillow. HEIC import requires ImageMagick. The UI ships with Simplified Chinese translations and follows the system language.

## How seasons are determined

Defaults to meteorological, northern hemisphere:

| Season | Starts |
| --- | --- |
| Spring | March 1 |
| Summer | June 1 |
| Autumn | September 1 |
| Winter | December 1 |

The southern hemisphere swaps spring/autumn and summer/winter. When Hemisphere is `auto`, the latitude from the Location page is used (latitude < 0 means southern hemisphere).

Image source per season:

1. **Image Set**: uses the same-named set from this extension or the original CDW, if available
2. **HEIC file**: imports a HEIC, extracts it into that season's own folder, then lets you pick images for the 10 periods
3. **Source Folder**: uses the jpg/png files in that folder, and likewise lets you pick per period
4. If none is found, it falls back to the placeholder images in `res/images/seasons/<season>/`

If files in the folder are named `1.jpg` … `9.jpg`, the original period mapping is kept (night = 9, dawn = 1, ...). Otherwise files are sorted by name and cycled to fill all 10 periods.

## Debugging

Settings window:

```bash
python3 ~/.local/share/cinnamon/extensions/cinnamon-seasonal-wallpaper@polaris/5.4/src/main.py
```

Refresh the wallpaper once:

```bash
python3 ~/.local/share/cinnamon/extensions/cinnamon-seasonal-wallpaper@polaris/5.4/src/main.py loop
```

Logs: Melange (Super + L).

## Relationship to the original extension

The architecture, daytime period algorithm and Glade settings window follow TobiZog's implementation (GPL-3.0). This extension uses its own UUID and can coexist with the original; do not enable both at once, or they will fight over the desktop wallpaper.

## License

GPL-3.0. The original project's copyright belongs to Tobias / TobiZog.

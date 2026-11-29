#!/usr/bin/env bash
set -euo pipefail

UUID="cinnamon-seasonal-wallpaper@polaris"
ROOT="$(cd "$(dirname "$0")" && pwd)"
SRC="$ROOT/$UUID"
DEST="${XDG_DATA_HOME:-$HOME/.local/share}/cinnamon/extensions/$UUID"

if [[ ! -d "$SRC" ]]; then
  echo "Missing extension folder: $SRC" >&2
  exit 1
fi

mkdir -p "$(dirname "$DEST")"
rm -rf "$DEST"
cp -a "$SRC" "$DEST"

# Drop any machine-local image-set links copied from the working tree.
rm -rf "$DEST/5.4/res/images/included_image_sets"
mkdir -p "$DEST/5.4/res/images/included_image_sets"

ORIG_SETS="$HOME/.local/share/cinnamon/extensions/cinnamon-dynamic-wallpaper@TobiZog/5.4/res/images/included_image_sets"
if [[ -d "$ORIG_SETS" ]]; then
  for name in aurora beach bitday cliffs desert earth gradient island lake lakeside mountains sahara; do
    if [[ -d "$ORIG_SETS/$name" ]]; then
      ln -s "$ORIG_SETS/$name" "$DEST/5.4/res/images/included_image_sets/$name"
    fi
  done
  echo "Linked original Cinnamon Dynamic Wallpaper image sets."
fi

LOCALE_ROOT="${XDG_DATA_HOME:-$HOME/.local/share}/locale"
if command -v msgfmt >/dev/null 2>&1; then
  shopt -s nullglob
  for po in "$SRC/po/"*.po; do
    lang="$(basename "$po" .po)"
    dest_mo="$LOCALE_ROOT/$lang/LC_MESSAGES"
    mkdir -p "$dest_mo"
    msgfmt -o "$dest_mo/$UUID.mo" "$po"
    echo "Installed translation: $lang"
  done
  shopt -u nullglob
else
  echo "msgfmt not found; skip compiling translations (install gettext)."
fi

echo "Installed to $DEST"
echo
echo "Next:"
echo "  1. Open System Settings → Extensions"
echo "  2. Enable “Cinnamon Seasonal Wallpaper”"
echo "  3. Open settings and assign a wallpaper set for each season"
echo
echo "To apply immediately without restarting Cinnamon:"
echo "  python3 \"$DEST/5.4/src/main.py\" loop"

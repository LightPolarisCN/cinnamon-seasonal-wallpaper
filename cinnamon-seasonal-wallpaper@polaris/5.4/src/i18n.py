import gettext
import locale
import os

UUID = "cinnamon-seasonal-wallpaper@polaris"
LOCALE_DIR = os.path.expanduser("~/.local/share/locale")


def setup_i18n(locale_dir: str = LOCALE_DIR):
    """Bind the extension translation domain for GTK, Python and Cinnamon."""
    try:
        locale.setlocale(locale.LC_ALL, "")
    except locale.Error:
        pass

    try:
        locale.bindtextdomain(UUID, locale_dir)
        locale.bind_textdomain_codeset(UUID, "UTF-8")
    except AttributeError:
        pass

    gettext.bindtextdomain(UUID, locale_dir)
    try:
        gettext.bind_textdomain_codeset(UUID, "UTF-8")
    except AttributeError:
        pass
    gettext.textdomain(UUID)

    translation = gettext.translation(UUID, locale_dir, fallback=True)
    return translation.gettext


_ = setup_i18n()

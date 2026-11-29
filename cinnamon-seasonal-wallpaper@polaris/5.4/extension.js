/**
 * @name  Cinnamon-Seasonal-Wallpaper
 * @since 2026-10-22
 *
 * Cinnamon extension: daytime wallpaper switching plus four seasonal sets.
 * Based on cinnamon-dynamic-wallpaper by TobiZog.
 */

const Util = imports.misc.util;
const Settings = imports.ui.settings;
const Mainloop = imports.mainloop;
const Lang = imports.lang;
const { find_program_in_path } = imports.gi.GLib;
const Gio = imports.gi.Gio;
const MessageTray = imports.ui.messageTray;
const St = imports.gi.St;
const Main = imports.ui.main;
const Gettext = imports.gettext;
const GLib = imports.gi.GLib;


const UUID = "cinnamon-seasonal-wallpaper@polaris";
const APPNAME = "Cinnamon Seasonal Wallpaper";
const DIRECTORY = imports.ui.extensionSystem.extensionMeta[UUID];
const PATH = DIRECTORY.path;


let extension;
let looping = true;


function CinnamonSeasonalWallpaperExtension(uuid) {
	this._init(uuid);
}


function _(str) {
	let customTranslation = Gettext.dgettext(UUID, str);
	if (customTranslation !== str) {
		return customTranslation;
	}
	return Gettext.gettext(str);
}


CinnamonSeasonalWallpaperExtension.prototype = {

	_init: function(uuid) {
		this.settings = new Settings.ExtensionSettings(this, uuid);

		Gettext.bindtextdomain(UUID, GLib.get_home_dir() + '/.local/share/locale');

		if (this.settings.getValue("first_start")) {
			this.showNotification(_("Welcome to Cinnamon Seasonal Wallpaper"),
				_("Open the settings to assign a wallpaper set for each season"), true);

			if (!find_program_in_path('convert')) {
				if (GLib.find_program_in_path("apturl")) {
					Util.spawnCommandLine("apturl apt://imagemagick");
				} else {
					this.showNotification(_("imagemagick is not installed"),
						_("Please install the package manually for HEIC import"), true);
				}
			}

			this.settings.setValue("first_start", false);
			this.settings.setValue("source_folder", DIRECTORY["path"] + "/res/images/seasons/spring/");
			this.settings.setValue("spring_folder", DIRECTORY["path"] + "/res/images/seasons/spring/");
			this.settings.setValue("summer_folder", DIRECTORY["path"] + "/res/images/seasons/summer/");
			this.settings.setValue("autumn_folder", DIRECTORY["path"] + "/res/images/seasons/autumn/");
			this.settings.setValue("winter_folder", DIRECTORY["path"] + "/res/images/seasons/winter/");
		}

		this._loop();
	},

	bindSettings: function (ui_name, js_name, func = this.on_settings_changed) {
		this.settings.bindProperty(
			Settings.BindingDirection.IN,
			ui_name,
			js_name,
			func
		);
	},

	_loop: function () {
		if (looping) {
			try {
				Util.spawnCommandLine("/usr/bin/env python3 " + DIRECTORY.path + "/src/main.py loop");
			} catch (e) {
				this.showNotification(_("Error!"),
					_("Cinnamon Seasonal Wallpaper got an error while running the loop script."));
			}

			Mainloop.timeout_add_seconds(60, Lang.bind(this, this._loop));
		}
	},

	showNotification(title, text, showOpenSettings = false) {
		let source = new MessageTray.Source(this.uuid);

		let params = {
			icon: new St.Icon({
				icon_name: "icon",
				icon_type: St.IconType.FULLCOLOR,
				icon_size: source.ICON_SIZE
			})
		};
		let notification = new MessageTray.Notification(source, title, text, params);

		if (showOpenSettings) {
			notification.addButton("open-settings", _("Open settings"));

			notification.connect("action-invoked", () =>
				Util.spawnCommandLine("/usr/bin/env python3 " + DIRECTORY.path + "/src/main.py"));
		}

		Main.messageTray.add(source);
		source.notify(notification);
	}
};


function init(extensionMeta) {
	extension = new CinnamonSeasonalWallpaperExtension(extensionMeta.uuid);
}


function enable() {
	return extension;
}


function disable() {
	looping = false;
}

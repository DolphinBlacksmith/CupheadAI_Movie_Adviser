#!/usr/bin/env python3
"""Borderless centered 1930s Cuphead splash window using GTK3 + WebKit2."""

import os
import signal
import sys
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("WebKit2", "4.1")
from gi.repository import Gtk, Gdk, GLib, WebKit2


def main() -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    splash_html = os.path.join(base_dir, "splash.html")
    icon_path = os.path.join(base_dir, "icon.png")

    win = Gtk.Window(title="Cuphead Movie Adviser")
    win.set_default_size(560, 420)
    win.set_resizable(False)
    win.set_decorated(False)
    win.set_position(Gtk.WindowPosition.CENTER)
    win.set_type_hint(Gdk.WindowTypeHint.SPLASHSCREEN)
    win.set_keep_above(True)

    if os.path.exists(icon_path):
        try:
            win.set_icon_from_file(icon_path)
        except Exception:
            pass

    webview = WebKit2.WebView()
    settings = webview.get_settings()
    settings.set_enable_developer_extras(False)
    settings.set_enable_write_console_messages_to_stdout(False)
    webview.load_uri(f"file://{splash_html}?mode=splash")

    win.add(webview)

    def quit_app(*_args) -> bool:
        try:
            win.hide()
            win.destroy()
        except Exception:
            pass
        Gtk.main_quit()
        return False

    win.connect("destroy", lambda *_: Gtk.main_quit())

    # Handle SIGTERM / SIGINT cleanly inside GLib main loop
    GLib.unix_signal_add(GLib.PRIORITY_HIGH, signal.SIGTERM, quit_app)
    GLib.unix_signal_add(GLib.PRIORITY_HIGH, signal.SIGINT, quit_app)

    # Safety auto-close timeout (60s) so splash can never hang forever
    GLib.timeout_add_seconds(60, quit_app)

    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        sys.stderr.write(f"Splash window skipped: {exc}\n")
        sys.exit(0)

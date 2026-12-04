#!/usr/bin/env python3
import os, shutil, sqlite3, subprocess, webbrowser
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Gtk

HAS_IMG = os.path.exists("/var/lib/waydroid/images/system.img")

def launch_wd():
    subprocess.run(["sudo", "-n", "systemctl", "start", "waydroid-container"], capture_output=True)
    if os.environ.get("WAYLAND_DISPLAY"): subprocess.Popen(["waydroid", "show-full-ui"])
    elif shutil.which("cage"): subprocess.Popen(["cage", "--", "waydroid", "show-full-ui"])
    elif shutil.which("weston"): subprocess.Popen(["weston", "--", "waydroid", "show-full-ui"])
    else: subprocess.Popen(["waydroid", "show-full-ui"])

def find_id():
    for root, _d, files in os.walk("/var/lib/waydroid/data"):
        if "gservices.db" in files:
            try:
                c = sqlite3.connect(os.path.join(root, "gservices.db"))
                r = c.execute("SELECT value FROM main WHERE name='android_id' LIMIT 1").fetchone(); c.close()
                if r: return str(r[0])
            except Exception: pass
    return ""

w = Gtk.Window(title="Waydroid & Google Play (Wayland)"); w.set_default_size(470, 260)
b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
for m in ("top", "bottom", "start", "end"): getattr(b, f"set_margin_{m}")(16)
w.add(b)
b.pack_start(Gtk.Label(label="Waydroid ist auf der ISO vorinstalliert!\nBeim ersten Start über WLAN richtet es Google Play ein (falls noch nicht geladen)." if not HAS_IMG else "Android + Google Play ist bereit!", xalign=0), True, True, 0)
ent = Gtk.Entry(); ent.set_placeholder_text("Google Play Zertifizierungs-ID..."); b.pack_start(ent, False, False, 0)
row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8); b.pack_start(row, False, False, 0)
b1 = Gtk.Button(label="▶ Play Store starten" if HAS_IMG else "⬇ Google Play einrichten & starten")
def on_go(_):
    if HAS_IMG and shutil.which("waydroid"): launch_wd(); Gtk.main_quit(); return
    cmd = "sudo modprobe binder_linux devices=binder,hwbinder,vndbinder 2>/dev/null || true; sudo waydroid init -s GAPPS -f && sudo systemctl enable --now waydroid-container && cage -- waydroid show-full-ui"
    subprocess.Popen(["xfce4-terminal", "-e", f"bash -c \"{cmd}; read\""])
b1.connect("clicked", on_go); row.pack_start(b1, True, True, 0)
b2 = Gtk.Button(label="🔑 Play Store ID & Freischalten")
def on_id(_):
    aid = find_id()
    if aid: ent.set_text(aid); Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(aid, -1)
    else: ent.set_text("Bitte erst Play Store starten, dann nochmal klicken!")
    webbrowser.open("https://www.google.com/android/uncertified/")
b2.connect("clicked", on_id); row.pack_start(b2, True, True, 0)
w.connect("destroy", Gtk.main_quit); w.show_all(); Gtk.main()

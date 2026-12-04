#!/usr/bin/env python3
import shutil, subprocess, gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk
APPS = [("Mustafa Camera (Cheese)", "cheese", "cheese"), ("VLC Player", "vlc", "vlc"), ("Paint (KolourPaint)", "kolourpaint", "kolourpaint"), ("LibreOffice", "libreoffice", "libreoffice"), ("GIMP", "gimp", "gimp"), ("Luanti (Minecraft-Klon)", "minetest", "minetest")]
w = Gtk.Window(title="Mustafa Store"); w.set_default_size(460, 380)
b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
for m in ("top", "bottom", "start", "end"): getattr(b, f"set_margin_{m}")(14)
w.add(b)
for nm, pkg, chk in APPS:
    r = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10); r.pack_start(Gtk.Label(label=nm, xalign=0), True, True, 0)
    inst = shutil.which(chk) is not None; bt = Gtk.Button(label="Installiert" if inst else "Installieren")
    if inst: bt.set_sensitive(False)
    bt.connect("clicked", lambda _w, p=pkg: subprocess.Popen(["xfce4-terminal", "-e", f"bash -c 'sudo apt update && sudo apt install -y {p}; read'"]))
    r.pack_start(bt, False, False, 0); b.pack_start(r, False, False, 0)
w.connect("destroy", Gtk.main_quit); w.show_all(); Gtk.main()

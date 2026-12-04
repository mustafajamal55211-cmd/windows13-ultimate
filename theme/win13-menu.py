#!/usr/bin/env python3
import glob, os, shutil, subprocess, time
import cairo, gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, Gtk

CSS = b"""
window { background-color: transparent; }
.mframe { background-color: rgba(20, 10, 52, 0.94); border: 2px solid rgba(232, 121, 249, 0.85); border-radius: 18px; padding: 14px; color: #f8fafc; }
.srch { background-color: rgba(12, 8, 36, 0.92); border: 1.5px solid rgba(56, 189, 248, 0.75); border-radius: 14px; padding: 8px 14px; color: #ffffff; font-size: 13px; }
.sbtn { background: transparent; border: none; border-radius: 10px; padding: 6px 10px; color: #e2e8f0; font-size: 12px; }
.sbtn:hover { background-color: rgba(232, 121, 249, 0.25); }
.tile { background-color: rgba(34, 16, 78, 0.82); border: 1px solid rgba(192, 132, 252, 0.45); border-radius: 14px; padding: 7px 4px; color: #ffffff; font-size: 11px; }
.tile:hover { background-color: rgba(232, 121, 249, 0.35); border-color: #fde047; }
.ftr { border-top: 1px solid rgba(232, 121, 249, 0.35); padding-top: 8px; }
"""

def open_c(c): subprocess.Popen(c, shell=True, start_new_session=True)
def url(u):
    for b in ("firefox-esr", "firefox", "xdg-open"):
        if shutil.which(b): return f"{b} '{u}'"
    return f"xdg-open '{u}'"

START_TILES = [
    ("Firefox", "firefox-esr", lambda: "python3 /usr/local/bin/win13-waydroid.py"),
    ("Waydroid Play Store", "phone", lambda: "python3 /usr/local/bin/win13-waydroid.py"),
    ("Mustafa AI", "applications-science", lambda: url("https://gemini.google.com")),
    ("Mustafa Store", "system-software-install", lambda: "python3 /usr/local/bin/win13-store.py"),
    ("Mustafa Explorer", "system-file-manager", lambda: "thunar"),
    ("Mustafa Settings", "preferences-system", lambda: "xfce4-settings-manager"),
    ("Mustafa Camera", "camera-photo", lambda: "cheese"),
    ("Mustafa Terminal", "utilities-terminal", lambda: "xfce4-terminal"),
    ("Paint", "applications-graphics", lambda: "kolourpaint || gimp || ristretto"),
    ("Fotos", "emblem-photos", lambda: "ristretto ~/Bilder"),
    ("Karten", "mark-location", lambda: url("https://www.openstreetmap.org")),
    ("Wetter", "weather-few-clouds", lambda: url("https://wttr.in/?lang=de")),
    ("Rechner", "accessories-calculator", lambda: "galculator"),
    ("Kalender", "x-office-calendar", lambda: url("https://calendar.google.com")),
    ("Uhr", "preferences-system-time", lambda: "xfce4-terminal -e 'watch -n1 date'"),
    ("Notepad++", "accessories-text-editor", lambda: "mousepad"),
]

def load_all():
    res, seen = [], set()
    for d in ("/usr/share/applications", os.path.expanduser("~/.local/share/applications")):
        if not os.path.isdir(d): continue
        for p in sorted(glob.glob(os.path.join(d, "*.desktop"))):
            nm, ic, ex, nd = "", "application-x-executable", "", False
            try:
                for ln in open(p, encoding="utf-8", errors="ignore"):
                    ln = ln.strip()
                    if "=" not in ln: continue
                    k, v = ln.split("=", 1)
                    if k == "Name" and not nm: nm = v
                    elif k == "Name[de]": nm = v
                    elif k == "Icon": ic = v
                    elif k == "Exec": ex = v.split("%")[0].strip()
                    elif k == "NoDisplay" and v.lower() == "true": nd = True
                if nm and ex and not nd and nm not in seen: seen.add(nm); res.append((nm, ic, lambda c=ex: c))
            except Exception: pass
    return res

class Win13Menu(Gtk.Window):
    def __init__(self):
        super().__init__(title="Windows 13 Menü")
        self.t0 = time.monotonic(); self.all = load_all(); self.cat = "start"
        prov = Gtk.CssProvider(); prov.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.set_default_size(680, 500); self.set_resizable(False); self.set_decorated(False); self.set_skip_taskbar_hint(True)
        scr = self.get_screen(); vis = scr.get_rgba_visual()
        if vis and scr.is_composited(): self.set_visual(vis); self.set_app_paintable(True); self.connect("draw", lambda w, cr: (cr.set_source_rgba(0,0,0,0), cr.set_operator(cairo.OPERATOR_SOURCE), cr.paint(), False)[-1])
        self.connect("focus-out-event", lambda _w, _e: Gtk.main_quit() if time.monotonic() - self.t0 > 0.7 else None)
        self.connect("key-press-event", lambda _w, e: Gtk.main_quit() if e.keyval == Gdk.KEY_Escape else None)
        self.connect("destroy", Gtk.main_quit)

        fr = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10); fr.get_style_context().add_class("mframe")
        for m in ("top", "bottom", "start", "end"): getattr(fr, f"set_margin_{m}")(6)
        self.add(fr)

        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        if os.path.exists("/usr/share/win13/m-logo-64.png"):
            top.pack_start(Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_size("/usr/share/win13/m-logo-64.png", 38, 38)), False, False, 0)
        self.srch = Gtk.Entry(); self.srch.set_placeholder_text("🔍 Suche in Windows 13..."); self.srch.get_style_context().add_class("srch")
        self.srch.connect("changed", lambda *_: self.fill()); top.pack_start(self.srch, True, True, 0); fr.pack_start(top, False, False, 0)

        body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12); fr.pack_start(body, True, True, 0)
        left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3); left.set_size_request(155, -1); body.pack_start(left, False, False, 0)
        for lbl, act in [
            ("🏠 Startseite", ("cat", "start")), ("⊞ Apps", ("cat", "all")),
            ("📄 Dokumente", ("cmd", "thunar ~/Dokumente || thunar ~")),
            ("🖼 Bilder", ("cmd", "thunar ~/Bilder || thunar ~")),
            ("🎵 Musik", ("cmd", "thunar ~/Musik || thunar ~")),
            ("🎬 Videos", ("cmd", "thunar ~/Videos || thunar ~")),
            ("⬇ Downloads", ("cmd", "thunar ~/Downloads || thunar ~")),
            ("⚙ Einstellungen", ("cmd", "xfce4-settings-manager")),
            ("⏻ Ein/Aus", ("cat", "pwr")),
        ]:
            b = Gtk.Button(label=lbl); b.get_style_context().add_class("sbtn")
            if b.get_child(): b.get_child().set_xalign(0.0)
            if act[0] == "cat": b.connect("clicked", lambda _w, k=act[1]: (setattr(self, "cat", k), self.srch.set_text(""), self.fill()))
            else: b.connect("clicked", lambda _w, c=act[1]: (open_c(c), Gtk.main_quit()))
            left.pack_start(b, False, False, 0)

        sc = Gtk.ScrolledWindow(); sc.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC); body.pack_start(sc, True, True, 0)
        self.flow = Gtk.FlowBox(); self.flow.set_valign(Gtk.Align.START); self.flow.set_max_children_per_line(4); self.flow.set_min_children_per_line(4)
        self.flow.set_column_spacing(8); self.flow.set_row_spacing(8); self.flow.set_selection_mode(Gtk.SelectionMode.NONE); sc.add(self.flow)

        ftr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10); ftr.get_style_context().add_class("ftr"); fr.pack_start(ftr, False, False, 0)
        ftr.pack_start(Gtk.Label(label="👤 Mustafa Jamal", xalign=0), True, True, 0)
        ftr.pack_start(Gtk.Label(label="👑 Windows 13"), True, True, 0)
        pb = Gtk.Button(label="⏻"); pb.get_style_context().add_class("sbtn"); pb.connect("clicked", lambda *_: open_c("xfce4-session-logout"))
        ftr.pack_start(pb, False, False, 0)

        self.fill(); self.show_all()
        mon = Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)
        if mon: g = mon.get_geometry(); _, h = self.get_size(); self.move(g.x + 80, g.y + g.height - h - 62)
        self.present(); self.srch.grab_focus()

    def fill(self):
        for c in self.flow.get_children(): self.flow.remove(c)
        q = self.srch.get_text().strip().lower()
        if q: items = [x for x in START_TILES + self.all if q in x[0].lower()][:24]
        elif self.cat == "pwr":
            for l, c in [("⏻ Herunterfahren", "systemctl poweroff"), ("↻ Neustart", "systemctl reboot"), ("🔒 Abmelden", "xfce4-session-logout --logout")]:
                b = Gtk.Button(label=l); b.get_style_context().add_class("tile"); b.set_size_request(125, 65)
                b.connect("clicked", lambda _w, cc=c: (open_c(cc), Gtk.main_quit())); self.flow.add(b)
            self.flow.show_all(); return
        else: items = START_TILES if self.cat == "start" else self.all
        for nm, ic, fn in items:
            b = Gtk.Button(); b.get_style_context().add_class("tile"); b.set_size_request(106, 82)
            vb = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4); vb.set_halign(Gtk.Align.CENTER); vb.set_valign(Gtk.Align.CENTER)
            im = Gtk.Image.new_from_icon_name(ic, Gtk.IconSize.DIALOG); im.set_pixel_size(32)
            lb = Gtk.Label(label=nm); lb.set_max_width_chars(13); lb.set_ellipsize(3)
            vb.pack_start(im, False, False, 0); vb.pack_start(lb, False, False, 0); b.add(vb)
            b.connect("clicked", lambda _w, f=fn: (open_c(f()), Gtk.main_quit())); self.flow.add(b)
        self.flow.show_all()

if __name__ == "__main__": Win13Menu(); Gtk.main()

#!/usr/bin/env python3
import datetime, json, os, threading, urllib.request
import cairo, gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk

WT = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MO = ["", "Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]

CSS = b"""
window { background-color: transparent; }
.wcard {
    background-color: rgba(24, 12, 58, 0.80);
    border: 1.5px solid rgba(232, 121, 249, 0.78);
    border-radius: 16px;
    padding: 10px 14px;
    color: #f8fafc;
}
.clk { font-size: 27px; font-weight: bold; color: #ffffff; }
.dt { font-size: 11px; color: #e2e8f0; }
.wtemp { font-size: 22px; font-weight: bold; color: #fde047; }
.wdesc { font-size: 11px; color: #f5d0fe; }
.ctitle { font-size: 13px; font-weight: bold; color: #fde047; }
.srow { font-size: 11.5px; color: #f1f5f9; }
.net { font-size: 12.5px; font-weight: bold; color: #7dd3fc; }
progressbar trough { min-height: 7px; border-radius: 5px; background-color: rgba(12, 8, 30, 0.85); }
progressbar progress { min-height: 7px; border-radius: 5px; background-image: linear-gradient(to right, #38bdf8, #e879f9); }
"""

def read_mem():
    info = {}
    with open("/proc/meminfo") as f:
        for l in f:
            k, v = l.split(":", 1); info[k] = int(v.strip().split()[0])
    tot = max(1, info.get("MemTotal", 1) // 1024)
    av = info.get("MemAvailable", info.get("MemFree", 0)) // 1024
    return int(round((tot - av) * 100.0 / tot))

def read_cpu():
    with open("/proc/stat") as f:
        p = [int(x) for x in f.readline().split()[1:8]]
    return p[3] + p[4], sum(p)

def read_disk():
    st = os.statvfs("/")
    tot = max(1, st.f_blocks)
    return int(round((tot - st.f_bfree) * 100.0 / tot))

def read_net():
    rx = tx = 0
    with open("/proc/net/dev") as f:
        for line in f.readlines()[2:]:
            if ":" not in line: continue
            iface, rest = line.split(":", 1)
            if iface.strip() == "lo": continue
            cols = rest.split()
            rx += int(cols[0]); tx += int(cols[8])
    return rx, tx

class Win13Widgets(Gtk.Window):
    def __init__(self):
        super().__init__(title="Windows 13 Widgets")
        self.pi, self.pt = read_cpu(); self.prx, self.ptx = read_net()
        prov = Gtk.CssProvider(); prov.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.set_default_size(275, -1); self.set_resizable(False); self.set_decorated(False)
        self.set_skip_taskbar_hint(True); self.set_skip_pager_hint(True); self.set_type_hint(Gdk.WindowTypeHint.DESKTOP); self.stick()
        scr = self.get_screen(); vis = scr.get_rgba_visual()
        if vis and scr.is_composited(): self.set_visual(vis); self.set_app_paintable(True); self.connect("draw", self.on_draw)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=9)
        for m in ("top", "bottom", "start", "end"): getattr(box, f"set_margin_{m}")(6)
        self.add(box)

        c1 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2); c1.get_style_context().add_class("wcard"); box.add(c1)
        c1.pack_start(Gtk.Label(label="👑"), False, False, 0)
        self.l_clk = Gtk.Label(label="20:45:00"); self.l_clk.get_style_context().add_class("clk"); c1.pack_start(self.l_clk, False, False, 0)
        self.l_dt = Gtk.Label(); self.l_dt.get_style_context().add_class("dt"); c1.pack_start(self.l_dt, False, False, 0)

        c2 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10); c2.get_style_context().add_class("wcard"); box.add(c2)
        self.l_wt = Gtk.Label(label="⛅ 14°C"); self.l_wt.get_style_context().add_class("wtemp"); c2.pack_start(self.l_wt, False, False, 0)
        c2r = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        self.l_wd = Gtk.Label(label="Lädt Wetter...", xalign=0); self.l_wd.get_style_context().add_class("wdesc")
        self.l_wc = Gtk.Label(label="Deutschland", xalign=0); self.l_wc.get_style_context().add_class("dt")
        c2r.pack_start(self.l_wd, False, False, 0); c2r.pack_start(self.l_wc, False, False, 0); c2.pack_start(c2r, True, True, 0)

        c3 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6); c3.get_style_context().add_class("wcard"); box.add(c3)
        t3 = Gtk.Label(label="⚡ Systemleistung", xalign=0); t3.get_style_context().add_class("ctitle"); c3.pack_start(t3, False, False, 0)
        self.l_cpu, self.b_cpu = self.mk_bar(c3, "CPU")
        self.l_ram, self.b_ram = self.mk_bar(c3, "RAM")
        self.l_ssd, self.b_ssd = self.mk_bar(c3, "SSD")

        c4 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4); c4.get_style_context().add_class("wcard"); box.add(c4)
        t4 = Gtk.Label(label="🌐 Netzwerk", xalign=0); t4.get_style_context().add_class("ctitle"); c4.pack_start(t4, False, False, 0)
        self.l_down = Gtk.Label(label="↓ 0.0 MB/s", xalign=0); self.l_down.get_style_context().add_class("net")
        self.l_up = Gtk.Label(label="↑ 0.0 MB/s", xalign=0); self.l_up.get_style_context().add_class("net")
        c4.pack_start(self.l_down, False, False, 0); c4.pack_start(self.l_up, False, False, 0)

        self.connect("destroy", Gtk.main_quit); self.tick(); GLib.timeout_add_seconds(1, self.tick)
        threading.Thread(target=self.get_weather, daemon=True).start(); self.show_all()
        mon = Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)
        if mon: g = mon.get_geometry(); w, _ = self.get_size(); self.move(g.x + g.width - w - 16, g.y + 16)

    def mk_bar(self, p, nm):
        b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2); r = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        nl = Gtk.Label(label=nm, xalign=0); nl.get_style_context().add_class("srow")
        vl = Gtk.Label(label="--%", xalign=1); vl.get_style_context().add_class("srow")
        r.pack_start(nl, True, True, 0); r.pack_start(vl, False, False, 0)
        pb = Gtk.ProgressBar(); pb.set_hexpand(True); b.pack_start(r, False, False, 0); b.pack_start(pb, False, False, 0)
        p.pack_start(b, False, False, 0); return vl, pb

    def on_draw(self, w, cr): cr.set_source_rgba(0,0,0,0); cr.set_operator(cairo.OPERATOR_SOURCE); cr.paint(); return False

    def tick(self):
        n = datetime.datetime.now()
        self.l_clk.set_text(n.strftime("%H:%M:%S"))
        self.l_dt.set_text(f"{WT[n.weekday()]}, {n.day}. {MO[n.month]} {n.year}")
        i, t = read_cpu(); di, dt = i - self.pi, max(1, t - self.pt)
        cp = max(0, min(100, int(round(100.0 * (dt - di) / dt)))); self.pi, self.pt = i, t
        self.l_cpu.set_text(f"{cp}%"); self.b_cpu.set_fraction(cp / 100.0)
        rp = read_mem(); self.l_ram.set_text(f"{rp}%"); self.b_ram.set_fraction(rp / 100.0)
        dp = read_disk(); self.l_ssd.set_text(f"{dp}%"); self.b_ssd.set_fraction(dp / 100.0)
        rx, tx = read_net()
        drx = max(0.0, (rx - self.prx) / 1048576.0); dtx = max(0.0, (tx - self.ptx) / 1048576.0)
        self.prx, self.ptx = rx, tx
        self.l_down.set_text(f"↓ {drx:.2f} MB/s" if drx >= 0.01 else f"↓ {(drx*1024):.0f} KB/s")
        self.l_up.set_text(f"↑ {dtx:.2f} MB/s" if dtx >= 0.01 else f"↑ {(dtx*1024):.0f} KB/s")
        return True

    def get_weather(self):
        try:
            with urllib.request.urlopen(urllib.request.Request("https://wttr.in/?format=j1&lang=de", headers={"User-Agent": "curl/8.0"}), timeout=5) as r:
                d = json.loads(r.read().decode())
            c = d["current_condition"][0]; temp = c.get("temp_C", "--")
            area = d.get("nearest_area", [{}])[0].get("areaName", [{}])[0].get("value", "Deutschland")
            desc = c["lang_de"][0].get("value", "Klar") if c.get("lang_de") else "Klar"
            GLib.idle_add(lambda: (self.l_wt.set_text(f"⛅ {temp}°C"), self.l_wd.set_text(desc), self.l_wc.set_text(area)))
        except Exception:
            GLib.idle_add(lambda: self.l_wd.set_text("Offline"))

if __name__ == "__main__":
    Win13Widgets(); Gtk.main()

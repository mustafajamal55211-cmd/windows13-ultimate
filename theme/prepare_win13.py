#!/usr/bin/env python3
import glob, os, shutil
from PIL import Image, ImageDraw, ImageFont, ImageOps

CHROOT = "config/includes.chroot"
for d in [
    f"{CHROOT}/usr/share/win13", f"{CHROOT}/usr/local/bin", f"{CHROOT}/usr/share/applications",
    f"{CHROOT}/etc/lightdm", f"{CHROOT}/etc/default", f"{CHROOT}/etc/sysctl.d",
    f"{CHROOT}/etc/skel/Bilder", f"{CHROOT}/etc/skel/Schreibtisch",
    f"{CHROOT}/etc/skel/.config/gtk-3.0", f"{CHROOT}/etc/skel/.config/autostart",
    f"{CHROOT}/etc/skel/.config/xfce4/panel", f"{CHROOT}/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml",
    f"{CHROOT}/etc/xdg/xfce4/panel", f"{CHROOT}/etc/xdg/xfce4/xfconf/xfce-perchannel-xml",
    "config/hooks/live", "config/includes.binary/isolinux", "config/includes.binary/boot/grub"
]:
    os.makedirs(d, exist_ok=True)

imgs = [f for f in sorted(glob.glob("assets/*")) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]
W, H = 1920, 1080
if imgs:
    orig = Image.open(imgs[0]).convert("RGBA")
    ImageOps.fit(orig, (W, H), method=Image.Resampling.LANCZOS).convert("RGB").save(f"{CHROOT}/usr/share/win13/wallpaper.png", "PNG")
else:
    Image.new("RGB", (W, H), (14, 10, 42)).save(f"{CHROOT}/usr/share/win13/wallpaper.png", "PNG")

def make_m_logo(sz, out_p):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, sz-3, sz-3), fill=(26, 12, 62, 255), outline=(250, 204, 21, 255), width=max(2, sz//18))
    d.ellipse((5, 5, sz-6, sz-6), outline=(232, 121, 249, 220), width=max(1, sz//32))
    cx, cy = sz // 2, int(sz * 0.25)
    cw, ch = int(sz * 0.34), int(sz * 0.14)
    d.polygon([(cx-cw//2, cy+ch), (cx-cw//2, cy), (cx-cw//6, cy+ch//2), (cx, cy-ch//3), (cx+cw//6, cy+ch//2), (cx+cw//2, cy), (cx+cw//2, cy+ch)], fill=(250, 204, 21, 255))
    try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(sz * 0.48))
    except Exception: font = ImageFont.load_default()
    bb = d.textbbox((0, 0), "M", font=font)
    tw, th = bb[2]-bb[0], bb[3]-bb[1]
    d.text(((sz - tw)//2 - bb[0], int(sz * 0.36) - bb[1]), "M", font=font, fill=(253, 224, 71, 255))
    im.save(out_p, "PNG")

make_m_logo(64, f"{CHROOT}/usr/share/win13/m-logo-64.png")
make_m_logo(256, f"{CHROOT}/usr/share/win13/m-logo-256.png")
shutil.copy(f"{CHROOT}/usr/share/win13/wallpaper.png", f"{CHROOT}/etc/skel/Bilder/Windows-13-Hintergrund.png")
shutil.copy(f"{CHROOT}/usr/share/win13/m-logo-256.png", f"{CHROOT}/etc/skel/Bilder/Windows-13-Logo.png")

l256 = Image.open(f"{CHROOT}/usr/share/win13/m-logo-256.png").convert("RGBA")
def mk_boot(bw, bh, op):
    bg = ImageOps.fit(Image.open(f"{CHROOT}/usr/share/win13/wallpaper.png").convert("RGBA"), (bw, bh), method=Image.Resampling.LANCZOS)
    bg = Image.alpha_composite(bg, Image.new("RGBA", (bw, bh), (10, 6, 30, 130)))
    sz = int(bh * 0.32); bg.paste(l256.resize((sz, sz), Image.Resampling.LANCZOS), (bw//2 - sz//2, int(bh*0.12)), l256.resize((sz, sz), Image.Resampling.LANCZOS))
    bg.convert("RGB").save(op, "PNG")

mk_boot(640, 480, "config/includes.binary/isolinux/splash.png"); mk_boot(800, 600, "config/includes.binary/boot/grub/splash.png")
if os.path.isdir("/usr/share/live/build/bootloaders"):
    if os.path.exists("config/bootloaders"): shutil.rmtree("config/bootloaders")
    shutil.copytree("/usr/share/live/build/bootloaders", "config/bootloaders", symlinks=True, ignore_dangling_symlinks=True)
    for sub, sz in [("isolinux", (640, 480)), ("syslinux_common", (640, 480)), ("grub-pc", (800, 600)), ("grub-efi", (800, 600))]:
        p = f"config/bootloaders/{sub}"
        if os.path.isdir(p):
            sp = os.path.join(p, "splash.png")
            if os.path.exists(os.path.join(p, "splash.svg")): os.remove(os.path.join(p, "splash.svg"))
            if os.path.islink(sp): os.unlink(sp)
            mk_boot(sz[0], sz[1], sp)

for fn in ["win13-widgets.py", "win13-menu.py", "win13-store.py", "win13-waydroid.py"]:
    shutil.copy(f"theme/{fn}", f"{CHROOT}/usr/local/bin/{fn}"); os.chmod(f"{CHROOT}/usr/local/bin/{fn}", 0o755)
open(f"{CHROOT}/usr/local/bin/win13-menu-toggle", "w").write("#!/bin/bash\nif pgrep -f /usr/local/bin/win13-menu.py >/dev/null; then pkill -f /usr/local/bin/win13-menu.py; else python3 /usr/local/bin/win13-menu.py & fi\n")
os.chmod(f"{CHROOT}/usr/local/bin/win13-menu-toggle", 0o755)

desk_items = [
    ("01-Firefox.desktop", "Firefox", "firefox-esr", "firefox-esr https://www.google.de"),
    ("02-MustafaBrowser.desktop", "Waydroid Play Store", "phone", "firefox-esr https://www.google.de"),
    ("03-MustafaAI.desktop", "Mustafa AI", "applications-science", "firefox-esr https://gemini.google.com"),
    ("04-MustafaStore.desktop", "Mustafa Store", "system-software-install", "python3 /usr/local/bin/win13-store.py"),
    ("05-MustafaExplorer.desktop", "Mustafa Explorer", "system-file-manager", "thunar"),
    ("06-MustafaSettings.desktop", "Mustafa Settings", "preferences-system", "xfce4-settings-manager"),
    ("07-MustafaCamera.desktop", "Mustafa Camera", "camera-photo", "cheese"),
    ("08-MustafaTerminal.desktop", "Mustafa Terminal", "utilities-terminal", "xfce4-terminal"),
]
for fn, nm, ic, ex in desk_items:
    c = f"[Desktop Entry]\nVersion=1.0\nType=Application\nName={nm}\nIcon={ic}\nExec={ex}\nTerminal=false\n"
    open(f"{CHROOT}/etc/skel/Schreibtisch/{fn}", "w").write(c); os.chmod(f"{CHROOT}/etc/skel/Schreibtisch/{fn}", 0o755)
    open(f"{CHROOT}/usr/share/applications/{fn}", "w").write(c)

tb_launchers = [
    (1, "win13-weather.desktop", "Wetter 14°C", "weather-few-clouds", "firefox-esr https://wttr.in/?lang=de"),
    (2, "win13-start.desktop", "Windows 13 Start", "/usr/share/win13/m-logo-64.png", "/usr/local/bin/win13-menu-toggle"),
    (3, "win13-search.desktop", "Suche...", "system-search", "python3 /usr/local/bin/win13-menu.py"),
    (4, "01-Firefox.desktop", "Firefox", "firefox-esr", "firefox-esr https://www.google.de"),
    (5, "05-MustafaExplorer.desktop", "Explorer", "system-file-manager", "thunar"),
    (6, "07-MustafaCamera.desktop", "Kamera", "camera-photo", "cheese"),
    (7, "06-MustafaSettings.desktop", "Settings", "preferences-system", "xfce4-settings-manager"),
    (8, "08-MustafaTerminal.desktop", "Terminal", "utilities-terminal", "xfce4-terminal"),
    (9, "04-MustafaStore.desktop", "Mustafa Store", "system-software-install", "python3 /usr/local/bin/win13-store.py"),
    (10, "win13-notes.desktop", "Notepad++", "accessories-text-editor", "mousepad"),
]
for pid, fn, nm, ic, ex in tb_launchers:
    c = f"[Desktop Entry]\nVersion=1.0\nType=Application\nName={nm}\nIcon={ic}\nExec={ex}\nTerminal=false\n"
    open(f"{CHROOT}/usr/share/applications/{fn}", "w").write(c)
    ld = f"{CHROOT}/etc/skel/.config/xfce4/panel/launcher-{pid}"; os.makedirs(ld, exist_ok=True)
    open(f"{ld}/{fn}", "w").write(c)

open(f"{CHROOT}/etc/skel/.config/gtk-3.0/gtk.css", "w").write("""
.xfce4-panel, .xfce4-panel .background, .xfce4-panel.background {
    background-color: rgba(34, 12, 68, 0.88);
    background-image: linear-gradient(to right, rgba(38, 14, 72, 0.90), rgba(82, 24, 118, 0.88), rgba(28, 16, 68, 0.90));
    border: 2px solid rgba(232, 121, 249, 0.85);
    border-radius: 16px;
    color: #f8fafc;
}
.xfce4-panel.background button, .xfce4-panel.background button.flat {
    background-color: transparent; background-image: none; border-color: transparent; box-shadow: none; border-radius: 10px; color: #f8fafc;
}
.xfce4-panel.background button:hover { background-color: rgba(232, 121, 249, 0.32); }
.xfce4-panel.background * { border-color: transparent; outline: none; }
""")

pxml = """<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-panel" version="1.0">
  <property name="configver" type="int" value="2"/>
  <property name="panels" type="array"><value type="int" value="1"/><property name="dark-mode" type="bool" value="true"/>
    <property name="panel-1" type="empty">
      <property name="position" type="string" value="p=10;x=0;y=0"/><property name="length" type="uint" value="98"/>
      <property name="position-locked" type="bool" value="true"/><property name="icon-size" type="uint" value="28"/><property name="size" type="uint" value="50"/><property name="background-style" type="uint" value="0"/>
      <property name="plugin-ids" type="array">
        <value type="int" value="1"/><value type="int" value="11"/><value type="int" value="2"/><value type="int" value="3"/>
        <value type="int" value="4"/><value type="int" value="5"/><value type="int" value="6"/><value type="int" value="7"/>
        <value type="int" value="8"/><value type="int" value="9"/><value type="int" value="10"/><value type="int" value="12"/>
        <value type="int" value="13"/><value type="int" value="14"/><value type="int" value="15"/><value type="int" value="16"/><value type="int" value="17"/>
      </property>
    </property>
  </property>
  <property name="plugins" type="empty">
    <property name="plugin-1" type="string" value="launcher"><property name="items" type="array"><value type="string" value="win13-weather.desktop"/></property></property>
    <property name="plugin-11" type="string" value="separator"><property name="expand" type="bool" value="true"/><property name="style" type="uint" value="0"/></property>
    <property name="plugin-2" type="string" value="launcher"><property name="items" type="array"><value type="string" value="win13-start.desktop"/></property><property name="show-label" type="bool" value="false"/></property>
    <property name="plugin-3" type="string" value="launcher"><property name="items" type="array"><value type="string" value="win13-search.desktop"/></property><property name="show-label" type="bool" value="true"/></property>
    <property name="plugin-4" type="string" value="launcher"><property name="items" type="array"><value type="string" value="01-Firefox.desktop"/></property></property>
    <property name="plugin-5" type="string" value="launcher"><property name="items" type="array"><value type="string" value="05-MustafaExplorer.desktop"/></property></property>
    <property name="plugin-6" type="string" value="launcher"><property name="items" type="array"><value type="string" value="07-MustafaCamera.desktop"/></property></property>
    <property name="plugin-7" type="string" value="launcher"><property name="items" type="array"><value type="string" value="06-MustafaSettings.desktop"/></property></property>
    <property name="plugin-8" type="string" value="launcher"><property name="items" type="array"><value type="string" value="08-MustafaTerminal.desktop"/></property></property>
    <property name="plugin-9" type="string" value="launcher"><property name="items" type="array"><value type="string" value="04-MustafaStore.desktop"/></property></property>
    <property name="plugin-10" type="string" value="launcher"><property name="items" type="array"><value type="string" value="win13-notes.desktop"/></property></property>
    <property name="plugin-12" type="string" value="tasklist"><property name="grouping" type="uint" value="1"/><property name="show-labels" type="bool" value="false"/><property name="flat-buttons" type="bool" value="true"/></property>
    <property name="plugin-13" type="string" value="separator"><property name="expand" type="bool" value="true"/><property name="style" type="uint" value="0"/></property>
    <property name="plugin-14" type="string" value="systray"><property name="square-icons" type="bool" value="true"/><property name="icon-size" type="int" value="18"/></property>
    <property name="plugin-15" type="string" value="pulseaudio"><property name="enable-keyboard-shortcuts" type="bool" value="true"/></property>
    <property name="plugin-16" type="string" value="power-manager-plugin"/>
    <property name="plugin-17" type="string" value="clock"><property name="mode" type="uint" value="2"/><property name="digital-layout" type="uint" value="1"/><property name="digital-time-format" type="string" value="%H:%M"/><property name="digital-date-format" type="string" value="%d.%m.%Y"/></property>
  </property>
</channel>"""
open(f"{CHROOT}/etc/xdg/xfce4/panel/default.xml", "w").write(pxml)
open(f"{CHROOT}/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml", "w").write(pxml)
open(f"{CHROOT}/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?><channel name="xfce4-desktop" version="1.0"><property name="desktop-icons" type="empty"><property name="style" type="int" value="2"/><property name="icon-size" type="uint" value="46"/><property name="file-icons" type="empty"><property name="show-home" type="bool" value="false"/><property name="show-filesystem" type="bool" value="true"/><property name="show-trash" type="bool" value="true"/><property name="show-removable" type="bool" value="true"/></property></property></channel>\n')
open(f"{CHROOT}/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?><channel name="xfwm4" version="1.0"><property name="general" type="empty"><property name="use_compositing" type="bool" value="true"/></property></channel>\n')
open(f"{CHROOT}/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?><channel name="xsettings" version="1.0"><property name="Net" type="empty"><property name="ThemeName" type="string" value="Arc-Dark"/><property name="IconThemeName" type="string" value="Papirus-Dark"/></property></channel>\n')

init_sh = """#!/bin/bash
xdg-user-dirs-update 2>/dev/null || true
BDIR=$(xdg-user-dir PICTURES 2>/dev/null || echo "$HOME/Bilder")
DDIR=$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Schreibtisch")
mkdir -p "$BDIR" "$DDIR"
cp -n /etc/skel/Bilder/* "$BDIR/" 2>/dev/null || true
cp -n /etc/skel/Schreibtisch/*.desktop "$DDIR/" 2>/dev/null || true
chmod +x "$DDIR"/*.desktop 2>/dev/null || true
for f in "$DDIR"/*.desktop; do gio set "$f" metadata::trusted true 2>/dev/null || true; done
if [ ! -f "$HOME/.config/.win13-wp-done" ]; then
  sleep 2
  for m in $(xrandr --query 2>/dev/null | awk '/ connected/{print $1}') Virtual-1 eDP-1 HDMI-1 VGA-1 DP-1 LVDS-1; do
    xfconf-query -c xfce4-desktop -p "/backdrop/screen0/monitor${m}/workspace0/last-image" -n -t string -s /usr/share/win13/wallpaper.png 2>/dev/null || true
    xfconf-query -c xfce4-desktop -p "/backdrop/screen0/monitor${m}/workspace0/image-style" -n -t int -s 5 2>/dev/null || true
  done
  xfdesktop --reload 2>/dev/null || true
  mkdir -p "$HOME/.config" && touch "$HOME/.config/.win13-wp-done"
fi
"""
open(f"{CHROOT}/usr/local/bin/win13-init", "w").write(init_sh); os.chmod(f"{CHROOT}/usr/local/bin/win13-init", 0o755)
open(f"{CHROOT}/etc/skel/.config/autostart/win13-init.desktop", "w").write("[Desktop Entry]\nType=Application\nName=Win13 Init\nExec=/usr/local/bin/win13-init\nX-GNOME-Autostart-enabled=true\n")
open(f"{CHROOT}/etc/skel/.config/autostart/win13-widgets.desktop", "w").write("[Desktop Entry]\nType=Application\nName=Win13 Widgets\nExec=bash -c 'sleep 2 && python3 /usr/local/bin/win13-widgets.py'\nX-GNOME-Autostart-enabled=true\n")

open(f"{CHROOT}/etc/lightdm/lightdm-gtk-greeter.conf", "w").write("[greeter]\nbackground=/usr/share/win13/wallpaper.png\ndefault-user-image=/usr/share/win13/m-logo-256.png\ntheme-name=Arc-Dark\nicon-theme-name=Papirus-Dark\n")
open(f"{CHROOT}/etc/default/zramswap", "w").write("ALGO=lz4\nPERCENT=50\nPRIORITY=100\n")
os.makedirs(f"{CHROOT}/etc/sudoers.d", exist_ok=True)
open(f"{CHROOT}/etc/sudoers.d/win13-wd", "w").write("%sudo ALL=(ALL) NOPASSWD: /usr/bin/waydroid, /usr/bin/systemctl\nuser ALL=(ALL) NOPASSWD: /usr/bin/waydroid, /usr/bin/systemctl\n")
os.chmod(f"{CHROOT}/etc/sudoers.d/win13-wd", 0o440)
open(f"{CHROOT}/etc/sysctl.d/99-win13-speed.conf", "w").write("vm.swappiness=100\nvm.vfs_cache_pressure=50\nvm.page-cluster=0\n")

open("config/hooks/live/010-win13.hook.chroot", "w").write("""#!/bin/bash
set -e
mkdir -p /etc/alternatives /usr/share/images/desktop-base
ln -sf /usr/share/win13/wallpaper.png /etc/alternatives/desktop-background
ln -sf /usr/share/win13/wallpaper.png /usr/share/images/desktop-base/desktop-background
cp /usr/share/win13/m-logo-256.png /etc/skel/.face
echo "windows13" > /etc/hostname
sed -i 's/^PRETTY_NAME=.*/PRETTY_NAME="Windows 13 Ultimate - Mustafa und Mariam"/' /etc/os-release || true
rfkill unblock all || true
systemctl enable NetworkManager 2>/dev/null || true
mkdir -p /usr/share/backgrounds/xfce /etc/modules-load.d
for xf in /usr/share/backgrounds/xfce/*; do [ -f "$xf" ] && cp /usr/share/win13/wallpaper.png "$xf" || true; done
cp /usr/share/win13/wallpaper.png /usr/share/backgrounds/xfce/xfce-x.svg
cp /usr/share/win13/wallpaper.png /usr/share/backgrounds/xfce/xfce-shapes.svg
echo "deb http://deb.debian.org/debian trixie-backports main contrib non-free-firmware" > /etc/apt/sources.list.d/backports.list
apt-get update && apt-get install -y -t trixie-backports waydroid || true
echo "binder_linux" > /etc/modules-load.d/waydroid.conf || true
waydroid init -s GAPPS -f || true
""")
os.chmod("config/hooks/live/010-win13.hook.chroot", 0o755)
print("Windows 13 1:1 Setup OK!")

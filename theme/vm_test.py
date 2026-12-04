#!/usr/bin/env python3
import os, socket, subprocess, sys, time
from PIL import Image, ImageStat

iso = sys.argv[1]
accel = ["-enable-kvm", "-cpu", "host"] if os.path.exists("/dev/kvm") else []
if os.path.exists("/dev/kvm"): subprocess.run(["sudo", "chmod", "666", "/dev/kvm"], capture_output=True)
for p in ("vm_boot.log", "vm-screenshot.png", "/tmp/vm.ppm", "/tmp/qmon"):
    if os.path.exists(p): os.remove(p)

proc = subprocess.Popen(["qemu-system-x86_64"] + accel + ["-m", "2048", "-smp", "2", "-cdrom", iso, "-boot", "d", "-vga", "std", "-display", "none", "-monitor", "unix:/tmp/qmon,server,nowait", "-serial", "file:vm_boot.log"])
def qcmd(c):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM); s.settimeout(3); s.connect("/tmp/qmon")
    try: s.recv(1024)
    except Exception: pass
    s.sendall((c + "\n").encode()); time.sleep(0.5); s.close()
try:
    time.sleep(5)
    try: qcmd("sendkey ret")
    except Exception: pass
    time.sleep(60 if accel else 85)
    try: qcmd("screendump /tmp/vm.ppm")
    except Exception: pass
    time.sleep(1)
    try: qcmd("quit")
    except Exception: pass
finally:
    try: proc.terminate(); proc.wait(timeout=5)
    except Exception: proc.kill()

if os.path.exists("/tmp/vm.ppm"):
    im = Image.open("/tmp/vm.ppm").convert("RGB"); im.save("vm-screenshot.png", "PNG")
    print(f"VM-Screenshot erstellt (Helligkeit: {sum(ImageStat.Stat(im).mean)/3:.1f})")

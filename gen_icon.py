#!/usr/bin/env python3
import math, os, struct, zlib
SIZES = {"mipmap-mdpi": 48, "mipmap-hdpi": 72, "mipmap-xhdpi": 96, "mipmap-xxhdpi": 144, "mipmap-xxxhdpi": 192}
def write_png(p, w, h, rgba):
    def ch(t, d): return struct.pack("!I", len(d)) + t + d + struct.pack("!I", zlib.crc32(t + d) & 0xFFFFFFFF)
    raw = bytearray()
    for y in range(h): raw.append(0); raw.extend(rgba[y*w*4:(y+1)*w*4])
    ihdr = struct.pack("!IIBBBBB", w, h, 8, 6, 0, 0, 0)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", ihdr) + ch(b"IDAT", zlib.compress(bytes(raw), 9)) + ch(b"IEND", b""))
def make_icon(sz):
    buf = bytearray(sz * sz * 4); cx = cy = (sz - 1) / 2.0; r_max = sz * 0.48; corner = sz * 0.24
    for y in range(sz):
        for x in range(sz):
            nx, ny = (x - cx) / (sz * 0.5), (y - cy) / (sz * 0.5)
            dx, dy = abs(x - cx) - (r_max - corner), abs(y - cy) - (r_max - corner)
            sdf = math.hypot(max(dx, 0.0), max(dy, 0.0)) + min(max(dx, dy), 0.0) - corner
            if sdf > 1.0: continue
            a = 1.0 if sdf < -1.0 else max(0.0, min(1.0, (1.0 - sdf) * 0.5))
            t = max(0.0, min(1.0, (nx + ny + 1.4) / 2.8))
            rad = math.hypot(nx, ny); glow = math.exp(-(rad**2)/0.3); sd = abs(nx)**0.58 + abs(ny)**0.58
            star = 1.0 if sd < 0.6 else max(0.0, 1.0 - (sd - 0.6) * 14.0)
            i = (y * sz + x) * 4
            buf[i] = min(255, int(18 + 38*(1-t) + glow*70 + star*220))
            buf[i+1] = min(255, int(24 + 48*t + glow*100 + star*235))
            buf[i+2] = min(255, int(44 + 95 + glow*140 + star*255))
            buf[i+3] = int(a * 255)
    return bytes(buf)
for f, s in SIZES.items(): write_png(f"app/res/{f}/ic_launcher.png", s, s, make_icon(s))

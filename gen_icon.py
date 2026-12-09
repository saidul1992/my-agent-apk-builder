#!/usr/bin/env python3
# UltraEdge icon: purple->indigo->cyan gradient rounded square + glowing white U (matches Mac AppIcon)
import math, os, struct, zlib
SIZES = {"mipmap-mdpi": 48, "mipmap-hdpi": 72, "mipmap-xhdpi": 96, "mipmap-xxhdpi": 144, "mipmap-xxxhdpi": 192}
def write_png(p, w, h, rgba):
    def ch(t, d): return struct.pack("!I", len(d)) + t + d + struct.pack("!I", zlib.crc32(t + d) & 0xFFFFFFFF)
    raw = bytearray()
    for y in range(h): raw.append(0); raw.extend(rgba[y*w*4:(y+1)*w*4])
    ihdr = struct.pack("!IIBBBBB", w, h, 8, 6, 0, 0, 0)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", ihdr) + ch(b"IDAT", zlib.compress(bytes(raw), 9)) + ch(b"IEND", b""))
STOPS = [(0.0, (124, 58, 237)), (0.5, (79, 70, 229)), (1.0, (6, 182, 212))]
def grad(t):
    t = max(0.0, min(1.0, t))
    for i in range(len(STOPS) - 1):
        t0, c0 = STOPS[i]; t1, c1 = STOPS[i + 1]
        if t <= t1:
            f = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
            return tuple(c0[k] + (c1[k] - c0[k]) * f for k in range(3))
    return STOPS[-1][1]
def _bez(p0, p1, p2, n=48):
    pts = []
    for i in range(n + 1):
        u = i / n
        pts.append(((1-u)**2*p0[0] + 2*(1-u)*u*p1[0] + u*u*p2[0], (1-u)**2*p0[1] + 2*(1-u)*u*p1[1] + u*u*p2[1]))
    return pts
def _seg_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay; wx, wy = px - ax, py - ay; L2 = vx*vx + vy*vy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, (wx*vx + wy*vy) / L2))
    return math.hypot(px - (ax + t*vx), py - (ay + t*vy))
def build_u():
    S = 1024.0
    pts = [(300/S, 300/S), (300/S, 600/S)]
    pts += _bez((300/S, 600/S), (300/S, 760/S), (512/S, 760/S))
    pts += _bez((512/S, 760/S), (724/S, 760/S), (724/S, 600/S))
    pts += [(724/S, 600/S), (724/S, 300/S)]
    return pts
U_PTS = build_u()
def make_icon(sz):
    buf = bytearray(sz * sz * 4); cx = cy = (sz - 1) / 2.0; r_max = sz * 0.48; corner = sz * 0.24
    halfw = 48.0 / 1024.0 * sz; nseg = len(U_PTS) - 1
    for y in range(sz):
        for x in range(sz):
            nx, ny = (x - cx) / (sz * 0.5), (y - cy) / (sz * 0.5)
            dx, dy = abs(x - cx) - (r_max - corner), abs(y - cy) - (r_max - corner)
            sdf = math.hypot(max(dx, 0.0), max(dy, 0.0)) + min(max(dx, dy), 0.0) - corner
            if sdf > 1.0: continue
            a = 1.0 if sdf < -1.0 else max(0.0, min(1.0, (1.0 - sdf) * 0.5))
            t = max(0.0, min(1.0, (nx + ny + 1.4) / 2.8))
            r, g, b = grad(t)
            sheen = 0.25 * max(0.0, 1.0 - (y / sz) / 0.5)
            r = r*(1-sheen) + 255*sheen; g = g*(1-sheen) + 255*sheen; b = b*(1-sheen) + 255*sheen
            px, py = x / sz, y / sz
            d = min(_seg_dist(px, py, U_PTS[i][0], U_PTS[i][1], U_PTS[i+1][0], U_PTS[i+1][1]) for i in range(nseg))
            dpx = d * sz
            glow = math.exp(-((dpx / (halfw * 2.2)) ** 2)) * 0.35
            cov = max(0.0, min(1.0, (halfw - dpx) / 1.5))
            w = max(glow, cov)
            r = r*(1-w) + 255*w; g = g*(1-w) + 255*w; b = b*(1-w) + 255*w
            i = (y * sz + x) * 4
            buf[i] = min(255, int(r)); buf[i+1] = min(255, int(g)); buf[i+2] = min(255, int(b)); buf[i+3] = int(a * 255)
    return bytes(buf)
for f, s in SIZES.items(): write_png(f"app/res/{f}/ic_launcher.png", s, s, make_icon(s))

"""The Shadow Confesses — one image: a perfectly innocent cat.

A front-facing orange cat sits primly under a halo, eyes closed, paws
folded. On the wall behind it, its enormous shadow tells the truth:
mid-pounce, a whole fish clamped in its jaws. Pure stdlib rasterizer
(supersampled shapes -> PNG via zlib), deterministic, no dependencies.
"""
import math
import os
import struct
import zlib

S = 2                 # supersample factor
W = H = 1024          # output size
CW = W * S            # canvas size
buf = bytearray(CW * CW * 3)


def put(x, y, rgb):
    if 0 <= x < CW and 0 <= y < CW:
        i = (y * CW + x) * 3
        buf[i:i + 3] = bytes(rgb)


def span(y, x0, x1, rgb):
    """Fill one canvas row between x0..x1 (canvas px), clipped."""
    if y < 0 or y >= CW:
        return
    x0, x1 = max(0, x0), min(CW, x1)
    if x1 <= x0:
        return
    base = y * CW * 3
    buf[base + x0 * 3: base + x1 * 3] = bytes(rgb) * (x1 - x0)


def rect(x0, y0, x1, y1, rgb):
    for y in range(int(y0 * S), int(y1 * S)):
        span(y, int(x0 * S), int(x1 * S), rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = ((y / S - cy) / ry) ** 2
        if t >= 1:
            continue
        dx = rx * math.sqrt(1 - t)
        span(y, int((cx - dx) * S), int((cx + dx) * S), rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def polygon(pts, rgb):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys) * S), int(max(ys) * S) + 1):
        yy = y / S
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, int(xs[i] * S), int(xs[i + 1] * S), rgb)


def thick_line(pts, width, rgb):
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S))
        for k in range(steps + 1):
            t = k / steps
            circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, rgb)


def arc(cx, cy, rx, ry, a0, a1, width, rgb):
    steps = 220
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * k / steps),
            cy + ry * math.sin(a0 + (a1 - a0) * k / steps))
           for k in range(steps + 1)]
    thick_line(pts, width, rgb)


# palette
WALL = (247, 232, 201)
WALL_D = (238, 217, 176)
FLOOR = (146, 96, 62)
FLOOR_D = (128, 82, 52)
RUG = (38, 110, 112)
RUG_RING = (222, 164, 74)
SHADOW = (59, 42, 74)
FISH = (110, 88, 140)
ORANGE = (245, 154, 60)
ORANGE_D = (214, 116, 36)
CREAM = (255, 243, 220)
PINK = (240, 130, 140)
DARK = (70, 42, 30)
GOLD = (255, 201, 60)
WHITE = (255, 252, 245)


def scene():
    # room
    rect(0, 0, W, 760, WALL)
    rect(0, 760, W, H, FLOOR)
    for x in range(0, W, 170):                      # floor boards
        rect(x, 760, x + 6, H, FLOOR_D)
    rect(0, 748, W, 764, WALL_D)                    # skirting
    ellipse(512, 905, 380, 92, RUG)                 # rug
    ellipse(512, 905, 330, 74, RUG_RING)
    ellipse(512, 905, 300, 64, RUG)

    # ---- THE SHADOW (the evidence): huge, on the wall, mid-pounce ----
    # tail sweeping up at the left
    thick_line([(250, 380), (150, 330), (105, 220), (130, 120), (185, 80)],
               52, SHADOW)
    # body, stretched in a pounce
    ellipse(440, 350, 300, 140, SHADOW)
    ellipse(300, 320, 170, 130, SHADOW)             # haunch
    # back leg driving off
    thick_line([(300, 430), (215, 540), (150, 600)], 62, SHADOW)
    ellipse(140, 608, 58, 30, SHADOW)               # back paw
    # front leg reaching forward-down
    thick_line([(640, 430), (730, 540), (800, 590)], 56, SHADOW)
    ellipse(812, 596, 56, 30, SHADOW)               # front paw
    # head in profile, high at the right
    circle(735, 255, 118, SHADOW)
    polygon([(655, 185), (640, 75), (725, 140)], SHADOW)    # ear 1
    polygon([(740, 150), (790, 55), (825, 165)], SHADOW)    # ear 2
    ellipse(825, 300, 78, 62, SHADOW)               # muzzle
    # one guilty eye, glancing sideways
    ellipse(762, 238, 26, 17, WALL)
    circle(776, 238, 10, SHADOW)
    # the fish, clamped crosswise in the shadow's jaws, fully in frame
    ellipse(878, 352, 98, 46, FISH)                 # fish body
    polygon([(962, 352), (1018, 296), (1018, 408)], FISH)  # forked tail
    polygon([(962, 352), (1018, 330), (1018, 374)], WALL)  # fork notch
    circle(822, 338, 12, WALL)                      # fish eye
    arc(852, 352, 28, 36, -1.2, 1.2, 8, SHADOW)     # gill line
    polygon([(838, 318), (856, 318), (847, 340)], WHITE)   # fang over fish
    polygon([(884, 322), (900, 322), (892, 342)], WHITE)

    # ---- THE CAT (the alibi): prim, haloed, eyes closed ----
    cx = 512
    # tail curled neatly around its side
    thick_line([(640, 850), (745, 845), (800, 790), (790, 725)],
               54, ORANGE)
    thick_line([(786, 770), (800, 762)], 56, ORANGE_D)      # tail stripe band
    circle(790, 725, 27, ORANGE)                            # tail tip
    # sitting body
    ellipse(cx, 720, 205, 215, ORANGE)
    ellipse(cx, 770, 128, 150, CREAM)               # chest / belly
    # haunches and neat front paws together
    ellipse(cx - 168, 855, 92, 70, ORANGE)
    ellipse(cx + 168, 855, 92, 70, ORANGE)
    thick_line([(cx - 52, 700), (cx - 52, 880)], 62, ORANGE)
    thick_line([(cx + 52, 700), (cx + 52, 880)], 62, ORANGE)
    ellipse(cx - 52, 892, 52, 30, CREAM)            # paws
    ellipse(cx + 52, 892, 52, 30, CREAM)
    for px in (cx - 70, cx - 36, cx + 36, cx + 70):  # toe lines
        thick_line([(px, 878), (px, 902)], 7, ORANGE_D)
    # head
    polygon([(cx - 150, 430), (cx - 165, 285), (cx - 55, 365)], ORANGE)
    polygon([(cx + 150, 430), (cx + 165, 285), (cx + 55, 365)], ORANGE)
    polygon([(cx - 138, 408), (cx - 148, 322), (cx - 78, 372)], PINK)
    polygon([(cx + 138, 408), (cx + 148, 322), (cx + 78, 372)], PINK)
    circle(cx, 478, 168, ORANGE)
    # forehead stripes
    for dx in (-58, 0, 58):
        thick_line([(cx + dx, 330), (cx + dx, 382)], 20, ORANGE_D)
    # muzzle
    ellipse(cx, 548, 96, 64, CREAM)
    # closed, saintly eyes (downward arcs)
    arc(cx - 78, 468, 44, 34, 0.15 * math.pi, 0.85 * math.pi, 13, DARK)
    arc(cx + 78, 468, 44, 34, 0.15 * math.pi, 0.85 * math.pi, 13, DARK)
    # nose and tiny blameless smile
    polygon([(cx - 20, 528), (cx + 20, 528), (cx, 552)], PINK)
    arc(cx - 24, 548, 26, 20, 0.1 * math.pi, 0.95 * math.pi, 9, DARK)
    arc(cx + 24, 548, 26, 20, 0.05 * math.pi, 0.9 * math.pi, 9, DARK)
    # blush
    ellipse(cx - 128, 540, 34, 20, (248, 176, 150))
    ellipse(cx + 128, 540, 34, 20, (248, 176, 150))
    # whiskers
    for dy, tilt in ((-14, -16), (6, 0), (26, 16)):
        thick_line([(cx - 92, 540 + dy), (cx - 225, 540 + dy + tilt)], 7, WHITE)
        thick_line([(cx + 92, 540 + dy), (cx + 225, 540 + dy + tilt)], 7, WHITE)
    # halo, floating a little too perfectly
    arc(cx, 268, 118, 34, 0, 2 * math.pi, 20, GOLD)


def downscale():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            for c in range(3):
                s = 0
                for dy in range(S):
                    base = ((y * S + dy) * CW + x * S) * 3 + c
                    s += buf[base] + buf[base + 3]
                out[i + c] = s // (S * S)
    return bytes(out)


def write_png(path, raw):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    scan = b"".join(b"\x00" + raw[y * W * 3:(y + 1) * W * 3]
                    for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(scan, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    scene()
    raw = downscale()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        write_png(path, raw)
    except OSError:
        write_png("entry.png", raw)


if __name__ == "__main__":
    main()

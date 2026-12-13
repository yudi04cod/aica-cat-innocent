#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A single-frame visual gag rendered with the Python standard library only:
a plump orange cat sits primly with its eyes closed in serene innocence,
while a tipped milk jug, a big puddle, and a bold trail of white
pawprints lead straight to its one milk-dipped paw.  A milk moustache
drips from its chin.  No caption: the pawprint trail carries the joke.

Deterministic: fixed geometry, no randomness, no network, no clock.
Writes a 1024x1024 PNG to /output/entry.png (falling back to
./output/entry.png when /output is not writable).
"""

import math
import os
import struct
import zlib

SIZE = 1024
SS = 2                      # supersampling factor for anti-aliasing
N = SIZE * SS               # framebuffer edge length

# --- palette (flat, high contrast, thumbnail-readable) -------------------
WALL      = (247, 232, 201)   # warm cream
SPOTLIGHT = (255, 246, 220)   # pale halo behind the cat
FLOOR     = (63, 143, 138)    # teal floor (white milk pops on it)
FLOOR_DK  = (52, 122, 118)
BASEBOARD = (42, 102, 99)
RUG       = (217, 108, 74)    # terracotta rug
RUG_DK    = (190, 88, 58)
INK       = (74, 44, 32)      # warm dark brown outlines
CAT       = (245, 154, 60)    # orange cat
CAT_DK    = (214, 110, 34)    # stripes
CREAM     = (255, 240, 214)   # belly / muzzle
PINK      = (244, 143, 160)   # nose / inner ears / blush
MILK      = (255, 255, 255)
MILK_SH   = (203, 226, 232)   # milk shadow edge
JUG       = (168, 196, 214)   # pale blue-grey jug
JUG_DK    = (116, 152, 178)
SHADOW    = (47, 110, 106)


class Canvas:
    """Tiny supersampled RGB rasteriser: spans, ellipses, polygons, lines."""

    def __init__(self):
        self.buf = bytearray(N * N * 3)

    def _span(self, y, x0, x1, colour):
        if y < 0 or y >= N:
            return
        x0 = max(0, x0)
        x1 = min(N - 1, x1)
        if x1 < x0:
            return
        start = (y * N + x0) * 3
        self.buf[start:start + (x1 - x0 + 1) * 3] = bytes(colour) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, colour):
        for y in range(int(y0 * SS), int(y1 * SS) + 1):
            self._span(y, int(x0 * SS), int(x1 * SS), colour)

    def ellipse(self, cx, cy, rx, ry, colour):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        y_lo, y_hi = int(cy - ry), int(cy + ry)
        for y in range(y_lo, y_hi + 1):
            t = (y - cy) / ry
            if -1.0 <= t <= 1.0:
                dx = rx * math.sqrt(1.0 - t * t)
                self._span(y, int(cx - dx), int(cx + dx), colour)

    def outlined_ellipse(self, cx, cy, rx, ry, fill, outline=INK, width=7):
        self.ellipse(cx, cy, rx + width, ry + width, outline)
        self.ellipse(cx, cy, rx, ry, fill)

    def polygon(self, points, colour):
        pts = [(x * SS, y * SS) for x, y in points]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if y0 == y1:
                    continue
                if min(y0, y1) <= y < max(y0, y1):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._span(y, int(nodes[i]), int(nodes[i + 1]), colour)

    def line(self, p, q, width, colour):
        """Thick segment: offset polygon plus round caps."""
        dx, dy = q[0] - p[0], q[1] - p[1]
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length * width / 2.0, dx / length * width / 2.0
        self.polygon([(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny),
                      (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)], colour)
        self.ellipse(p[0], p[1], width / 2.0, width / 2.0, colour)
        self.ellipse(q[0], q[1], width / 2.0, width / 2.0, colour)

    def polyline(self, points, width, colour):
        for a, b in zip(points, points[1:]):
            self.line(a, b, width, colour)

    def curve(self, p0, p1, p2, width, colour, steps=28):
        """Quadratic Bezier stroke."""
        pts = []
        for i in range(steps + 1):
            t = i / steps
            u = 1.0 - t
            pts.append((u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                        u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]))
        self.polyline(pts, width, colour)


def pawprint(cv, cx, cy, scale=1.0, tilt=0.0):
    """One bold white pawprint: main pad plus three toes."""
    cos_t, sin_t = math.cos(tilt), math.sin(tilt)
    for ox, oy, r in ((-26, -22, 11), (0, -30, 12), (26, -22, 11)):
        x = cx + (ox * cos_t - oy * sin_t) * scale
        y = cy + (ox * sin_t + oy * cos_t) * scale
        cv.ellipse(x, y, r * scale, r * scale, MILK)
    cv.ellipse(cx, cy, 27 * scale, 21 * scale, MILK)


def draw_scene(cv):
    # --- room -------------------------------------------------------------
    cv.rect(0, 0, SIZE, 662, WALL)
    cv.ellipse(625, 455, 345, 345, SPOTLIGHT)          # halo framing the cat
    cv.rect(0, 662, SIZE, SIZE, FLOOR)
    cv.rect(0, 640, SIZE, 668, BASEBOARD)
    for y in (760, 855, 950):                          # floor boards
        cv.rect(0, y, SIZE, y + 5, FLOOR_DK)

    # --- rug --------------------------------------------------------------
    cv.ellipse(590, 878, 445, 128, RUG_DK)
    cv.ellipse(590, 872, 432, 118, RUG)

    # --- THE CLUE: tipped jug, puddle, pawprint trail ---------------------
    cv.ellipse(215, 862, 200, 66, MILK_SH)             # puddle shadow edge
    cv.ellipse(210, 852, 195, 62, MILK)                # the puddle itself
    cv.ellipse(330, 880, 56, 26, MILK)                 # puddle lobe
    cv.ellipse(105, 888, 62, 24, MILK)

    # jug lying on its side, mouth pointing at the puddle / cat
    cv.curve((118, 662), (38, 712), (104, 786), 30, INK)    # handle outline
    cv.curve((118, 662), (38, 712), (104, 786), 16, JUG_DK)  # handle
    cv.outlined_ellipse(195, 725, 112, 86, JUG, width=8)    # jug body
    cv.polygon([(268, 668), (348, 692), (348, 748), (272, 782)], INK)
    cv.polygon([(268, 678), (340, 698), (340, 742), (272, 772)], JUG)  # neck
    cv.ellipse(348, 720, 20, 34, INK)                  # mouth rim
    cv.ellipse(348, 720, 13, 26, MILK)                 # milk at the mouth
    cv.ellipse(165, 700, 52, 34, (196, 218, 232))      # jug highlight
    cv.polyline([(352, 742), (360, 792), (352, 838)], 17, MILK)  # milk stream
    for x, y, r in ((318, 830, 12), (392, 842, 10), (356, 812, 8)):
        cv.ellipse(x, y, r, r, MILK)                   # splashes

    # (the pawprint trail is drawn last, in the foreground — see below)

    # --- the cat: prim, plump, far too calm -------------------------------
    cv.ellipse(635, 952, 265, 46, SHADOW)              # ground shadow

    # tail curled neatly around the right side to the front
    tail = [(790, 790), (838, 838), (862, 892), (838, 938), (778, 962),
            (712, 966), (648, 958)]
    cv.polyline(tail, 66, INK)
    cv.polyline(tail, 52, CAT)
    cv.line((842, 900), (812, 922), 16, CAT_DK)        # tail stripes
    cv.line((778, 950), (748, 936), 16, CAT_DK)
    cv.ellipse(648, 958, 30, 26, CREAM)                # cream tail tip

    # body and belly
    cv.outlined_ellipse(625, 715, 208, 238, CAT, width=8)
    cv.ellipse(625, 782, 122, 158, CREAM)
    for p0, p1, p2 in (((452, 640), (492, 668), (455, 700)),
                       ((798, 640), (758, 668), (795, 700)),
                       ((448, 745), (490, 768), (460, 800)),
                       ((802, 745), (760, 768), (790, 800))):
        cv.curve(p0, p1, p2, 17, CAT_DK)               # flank stripes

    # front legs, paws together like a statue of innocence
    for cx in (562, 688):
        cv.outlined_ellipse(cx, 838, 50, 118, CAT, width=7)
    # left paw (viewer's left) dipped in milk, wavy drip edge up the leg
    cv.polygon([(516, 862), (540, 838), (566, 860), (590, 840), (608, 864),
                (608, 946), (516, 946)], MILK)
    for x in (534, 562, 590):
        cv.ellipse(x, 852, 15, 15, MILK)
    cv.outlined_ellipse(562, 938, 60, 36, MILK, width=7)   # dipped paw
    cv.outlined_ellipse(688, 938, 60, 36, CAT, width=7)    # clean paw
    for cx in (562, 688):                              # toe lines
        cv.line((cx - 20, 918), (cx - 20, 942), 6, INK)
        cv.line((cx + 20, 918), (cx + 20, 942), 6, INK)

    # ears (behind head)
    cv.polygon([(492, 372), (508, 196), (612, 298)], INK)
    cv.polygon([(758, 372), (742, 196), (638, 298)], INK)
    cv.polygon([(504, 356), (518, 224), (594, 300)], CAT)
    cv.polygon([(746, 356), (732, 224), (656, 300)], CAT)
    cv.polygon([(522, 338), (530, 258), (574, 302)], PINK)
    cv.polygon([(728, 338), (720, 258), (676, 302)], PINK)

    # head
    cv.outlined_ellipse(625, 438, 188, 168, CAT, width=8)
    for x in (575, 625, 675):                          # forehead stripes
        cv.line((x, 292), (x, 338), 16, CAT_DK)
    cv.ellipse(512, 512, 34, 22, PINK)                 # blush
    cv.ellipse(738, 512, 34, 22, PINK)
    cv.ellipse(562, 512, 78, 58, CREAM)                # muzzle
    cv.ellipse(688, 512, 78, 58, CREAM)

    # serene closed eyes + raised innocent brows
    cv.curve((492, 432), (538, 466), (584, 432), 13, INK)
    cv.curve((666, 432), (712, 466), (758, 432), 13, INK)
    cv.curve((500, 392), (538, 374), (576, 390), 9, CAT_DK)
    cv.curve((674, 390), (712, 374), (750, 392), 9, CAT_DK)

    # nose and tiny self-satisfied mouth
    cv.polygon([(600, 482), (650, 482), (625, 508)], PINK)
    cv.curve((625, 508), (606, 530), (582, 522), 8, INK)
    cv.curve((625, 508), (644, 530), (668, 522), 8, INK)

    # milk moustache dripping from the chin (the second tell)
    cv.ellipse(625, 550, 88, 34, MILK)
    for x, length in ((562, 52), (600, 74), (642, 62), (682, 44)):
        cv.line((x, 552), (x, 552 + length), 24, MILK)
    cv.ellipse(600, 648, 13, 17, MILK)                # falling droplet

    # whiskers, one with a milk bead on it
    for p, q in (((540, 500), (408, 472)), ((540, 524), (414, 528)),
                 ((710, 500), (842, 472)), ((710, 524), (836, 528))):
        cv.line(p, q, 7, INK)
    cv.ellipse(452, 520, 11, 13, MILK)

    # --- THE CLUE, foreground: bold pawprint trail -------------------------
    # Drawn last so nothing occludes it: white prints curve along the front
    # of the rug from the puddle's edge straight to the milk-dipped paw.
    # This single trail carries the whole joke at thumbnail size.
    pawprint(cv, 292, 948, 1.10, tilt=0.50)
    pawprint(cv, 388, 974, 1.18, tilt=0.35)
    pawprint(cv, 482, 950, 1.22, tilt=0.20)


def downsample(buf):
    """Box-average the supersampled framebuffer to SIZE x SIZE RGB rows."""
    rows = []
    stride = N * 3
    for y in range(SIZE):
        top = (2 * y) * stride
        bottom = top + stride
        row = bytearray(SIZE * 3)
        for x in range(SIZE):
            i = top + 6 * x
            j = bottom + 6 * x
            o = 3 * x
            row[o] = (buf[i] + buf[i + 3] + buf[j] + buf[j + 3] + 2) >> 2
            row[o + 1] = (buf[i + 1] + buf[i + 4] + buf[j + 1] + buf[j + 4] + 2) >> 2
            row[o + 2] = (buf[i + 2] + buf[i + 5] + buf[j + 2] + buf[j + 5] + 2) >> 2
        rows.append(bytes(row))
    return rows


def encode_png(rows):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + row for row in rows)      # filter type 0 per row
    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)  # 8-bit RGB
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    cv = Canvas()
    draw_scene(cv)
    png = encode_png(downsample(cv.buf))
    try:
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.png", "wb") as fh:
            fh.write(png)
        print("wrote /output/entry.png (%d bytes)" % len(png))
    except OSError:
        os.makedirs("output", exist_ok=True)
        with open(os.path.join("output", "entry.png"), "wb") as fh:
            fh.write(png)
        print("wrote output/entry.png (%d bytes)" % len(png))


if __name__ == "__main__":
    main()

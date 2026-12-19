#!/usr/bin/env python3
"""Draw the app icons (Yaqeen-style star motif on navy) with only the standard library."""
import zlib, struct, math, pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent / 'site' / 'icons'
NAVY, WHITE, ORANGE = (0, 46, 93), (255, 255, 255), (255, 137, 4)


def png(path, size, scale, bg=NAVY, round_corner=0):
    ss = 2
    rows = []
    c = size / 2
    h = size * 0.28 * scale                      # half side of the square
    w = size * 0.022 * scale                     # stroke half-width
    r0 = size * 0.07 * scale
    cs, sn = math.cos(math.pi / 4), math.sin(math.pi / 4)
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            acc = [0, 0, 0, 0]
            for sy in range(ss):
                for sx in range(ss):
                    px, py = x + (sx + .5) / ss - c, y + (sy + .5) / ss - c
                    qx, qy = px * cs - py * sn, px * sn + py * cs
                    d1 = abs(max(abs(px), abs(py)) - h)
                    d2 = abs(max(abs(qx), abs(qy)) - h)
                    d3 = abs(math.hypot(px, py) - r0)
                    on = min(d1, d2, d3) <= w
                    col = WHITE if on else bg
                    a = 255
                    if round_corner:
                        rr = round_corner
                        cx, cy = min(max(x + .5, rr), size - rr), min(max(y + .5, rr), size - rr)
                        if math.hypot(x + .5 - cx, y + .5 - cy) > rr:
                            a = 0
                    for i in range(3):
                        acc[i] += col[i]
                    acc[3] += a
            n = ss * ss
            row += bytes(v // n for v in acc)
        rows.append(bytes(row))
    raw = b''.join(rows)

    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)) + \
        chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    path.write_bytes(data)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    png(OUT / 'icon-192.png', 192, 1.0)
    png(OUT / 'icon-512.png', 512, 1.0)
    png(OUT / 'maskable-512.png', 512, 0.72)     # extra padding for the maskable safe zone
    png(OUT / 'apple-touch-icon.png', 180, 1.0)
    print('icons written to', OUT)

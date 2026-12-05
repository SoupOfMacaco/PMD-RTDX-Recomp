"""media/pmd-rtdx-recomp.ico: this port's own icon, drawn here (no game artwork).

A rounded tile in a dusk gradient with a flight of stairs going down, the way into a dungeon.
Pure Python: PNG images (zlib) inside an .ico, at 256, 64, 48, 32 and 16 pixels.

  python tools/dev/make_icon.py
"""
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "media", "pmd-rtdx-recomp.ico")
SIZES = (256, 64, 48, 32, 16)
SS = 4   # samples per pixel side, for smooth edges


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def sample(x, y):
    """(r, g, b, a) at a point of the unit square."""
    r = 0.22                                   # the tile's corner radius
    cx, cy = min(max(x, r), 1 - r), min(max(y, r), 1 - r)
    if (x - cx) ** 2 + (y - cy) ** 2 > r * r:
        return (0, 0, 0, 0)
    color = mix((38, 54, 112), (232, 120, 70), y ** 1.4)          # night blue down to ember orange
    # four steps going down to the right, each a slab lighter on top than on its face
    steps, left, top, width, height = 4, 0.20, 0.34, 0.60, 0.46
    for i in range(steps):                                         # one column a step, each lower than the last
        x0, x1 = left + width * i / steps, left + width * (i + 1) / steps
        y0 = top + height * i / steps
        if x0 <= x <= x1 and y0 <= y <= top + height:
            tread = y0 + height / steps * 0.34
            color = (250, 240, 214) if y < tread else mix((214, 190, 168), (150, 120, 120), (y - y0) / height)
    return (*color, 255)


def png(size):
    rows = []
    for py in range(size):
        row = bytearray([0])
        for px in range(size):
            acc = [0.0, 0.0, 0.0, 0.0]
            for sy in range(SS):
                for sx in range(SS):
                    r, g, b, a = sample((px + (sx + 0.5) / SS) / size, (py + (sy + 0.5) / SS) / size)
                    acc[0] += r * a; acc[1] += g * a; acc[2] += b * a; acc[3] += a
            n = SS * SS
            if acc[3]:
                row += bytes((round(acc[0] / acc[3]), round(acc[1] / acc[3]), round(acc[2] / acc[3]), round(acc[3] / n)))
            else:
                row += b"\0\0\0\0"
        rows.append(bytes(row))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + chunk(b"IEND", b""))


def main():
    images = [png(s) for s in SIZES]
    head = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries = b""
    for size, data in zip(SIZES, images):
        entries += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(head + entries + b"".join(images))
    print(f"wrote {OUT}: {', '.join(str(s) for s in SIZES)} px, {offset:,} bytes")


if __name__ == "__main__":
    main()

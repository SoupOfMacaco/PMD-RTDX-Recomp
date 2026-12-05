"""Files of the game's RomFS as the runtime reads it (dump/modules/romfs.cfg: the update applied).

  python tools/dev/romfs_get.py --ls [text]            list the files (whose path holds text)
  python tools/dev/romfs_get.py <path in RomFS> <out>  copy one file out

The copy is the game's data: keep it under dump/, which is never committed.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from nca import RomfsImage, romfs_entries  # noqa: E402


def main():
    img = RomfsImage(os.path.join(ROOT, "dump", "modules", "romfs.cfg"))
    entries = list(romfs_entries(img))
    if sys.argv[1] == "--ls":
        text = sys.argv[2] if len(sys.argv) > 2 else ""
        for path, _off, size in entries:
            if text in path:
                print(f"{size:>12}  {path}")
        return
    want, out = sys.argv[1], sys.argv[2]
    for path, off, size in entries:
        if path == want:
            os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
            with open(out, "wb") as f:
                step = 1 << 22
                for at in range(0, size, step):
                    f.write(img.read(off + at, min(step, size - at)))
            print(f"wrote {out}: {size:,} bytes")
            return
    raise SystemExit(f"no {want} in the RomFS")


if __name__ == "__main__":
    main()

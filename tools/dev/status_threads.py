"""The guest threads of the last --status dump in a game log, with names for their frames.

  python tools/dev/status_threads.py <log>

`ssbu <modules> --status <seconds>` prints every guest thread's state and innermost frames now and
then. Here each frame gets a name: an exported symbol for the SDK modules, a C# method for `main`
(tools/dev/il2cpp_names.py's table, when it has been built). Threads with the same stack are shown once.
"""
import bisect
import os
import re
import sys
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import nso  # noqa: E402

EXEFS = os.path.join(ROOT, "dump", "exefs")
METHODS = os.path.join(ROOT, "dump", "il2cpp", "methods.tsv")


def tables():
    out = {}
    for name in ("main", "sdk", "subsdk0"):
        path = os.path.join(EXEFS, name)
        if os.path.exists(path):
            mod = nso.Module(path)
            out[name] = sorted((v, n) for n, v, _size, info, _shndx in mod.exports if info & 0xF == 2)
    if os.path.exists(METHODS):
        rows = []
        with open(METHODS, encoding="utf-8") as f:
            for line in f:
                a, n = line.rstrip("\n").split("\t", 1)
                rows.append((int(a, 16), n))
        out["main#"] = rows
    return out


def name(tabs, module, off):
    rows = tabs.get(module, [])
    i = bisect.bisect_right([a for a, _n in rows], off) - 1
    best = rows[i] if i >= 0 else None
    if module == "main":
        managed = tabs.get("main#", [])
        j = bisect.bisect_right([a for a, _n in managed], off) - 1
        # (a C# method's name only when the frame is the method's own start: the frames are function entries)
        if j >= 0 and managed[j][0] == off:
            return managed[j][1]
        return best[1] if best and best[0] == off else "(engine)"
    return best[1] if best and off - best[0] < 0x4000 else "?"


def main():
    with open(sys.argv[1], encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    starts = [i for i, s in enumerate(lines) if re.match(r"\s+thread 1 \(priority", s)]
    if not starts:
        raise SystemExit("no --status thread dump in that log")
    tabs, threads, cur = tables(), OrderedDict(), None
    for s in lines[starts[-1]:]:
        m = re.match(r"\s+thread (\d+) \(priority (\d+)\): (.*)", s)
        if m:
            cur = (int(m.group(1)), m.group(3))
            threads[cur] = []
            continue
        m = re.match(r"\s+(main|sdk|subsdk0)\+0x([0-9a-f]+)\s*$", s)
        if m and cur:
            threads[cur].append((m.group(1), int(m.group(2), 16)))
        elif cur and not s.startswith("      "):
            break
    groups = OrderedDict()
    for (tid, state), frames in threads.items():
        groups.setdefault((state, tuple(frames)), []).append(tid)
    for (state, frames), tids in groups.items():
        print(f"threads {', '.join(map(str, tids))}: {state}")
        for module, off in frames:
            print(f"    {module}+{off:#x}  {name(tabs, module, off)}")


if __name__ == "__main__":
    main()

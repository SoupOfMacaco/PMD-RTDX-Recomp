"""One line a draw from a frame's draw log (SSBU_GFX_DEBUG=16, SSBU_GFX_LOG_AT, SSBU_GFX_LOG_FRAMES).

  python tools/dev/draw_summary.py <log> [--frame N]

For each draw: its shaders, its render target, how many vertices, the blend, and the textures its
pixel shader samples (format, size, whether a render target). Clears, 2D blits and presents are
kept as they are, shortened. --frame N: only the Nth frame of the log (1 is the first whole one).
"""
import re
import sys


def main():
    path = sys.argv[1]
    only = int(sys.argv[sys.argv.index("--frame") + 1]) if "--frame" in sys.argv else None
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = [s.rstrip("\n") for s in f if s.startswith("[draw]")]
    frame, draw, out = 0, None, []

    def flush():
        nonlocal draw
        if draw and (only is None or frame == only):
            tex = "; ".join(draw["tex"]) or "no textures"
            out.append(f"  {draw['vs']} {draw['ps']} -> {draw['rt']} | {draw['count']} | blend {draw['blend']} | {tex}")
        draw = None

    for s in lines:
        m = re.match(r"\[draw\] (vs_\w+) (ps_\w+) rt0 (\S+) (\d+x\d+) fmt (\S+).*?\| (indexed|arrays) (\d+).*?blend (\d)", s)
        if m:
            flush()
            draw = {"vs": m.group(1)[:11], "ps": m.group(2)[:11], "rt": f"{m.group(3)[-8:]} {m.group(4)}",
                    "count": f"{m.group(6)} {m.group(7)}", "blend": m.group(8), "tex": []}
            continue
        m = re.match(r"\[draw\]\s+ps tex(\d+): .*?-> tic (\d+) tsc (\d+): fmt (\S+) (\d+x\d+) .*?swz (\S+).*?filter (\S+)(.*)", s)
        if m and draw:
            kind = "RT" if "render target" in m.group(8) else m.group(8).strip()[:28]
            draw["tex"].append(f"t{m.group(1)} fmt {m.group(4)} {m.group(5)} swz {m.group(6)} [{kind}]")
            continue
        if re.match(r"\[draw\]\s+(scissor|attr|vs cb|ps cb|indices|vs tex|copy engine|programs)", s):
            continue
        flush()
        if "frame presented" in s:
            if only is None or frame == only:
                out.append(s[7:])
            frame += 1
        elif only is None or frame == only:
            out.append(s[7:160])
    flush()
    print("\n".join(out))


if __name__ == "__main__":
    main()

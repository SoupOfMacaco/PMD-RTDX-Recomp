"""Which opcode patterns of runtime/gpu_shader.c can match the same instruction word.

  python tools/dev/shader_op_overlaps.py [name prefix...]

The translator picks, for an instruction's top 16 bits, the most specific pattern that matches (the
one with the most fixed bits). Two patterns that overlap are fine when one is the other's special
case; a new pattern that overlaps an old one takes over part of what the old one decoded. With name
prefixes, only pairs with such a pattern are listed.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    with open(os.path.join(ROOT, "runtime", "gpu_shader.c"), encoding="utf-8") as f:
        ops = re.findall(r'X\((\w+),\s*"([01-]{16})"\)', f.read())
    want = sys.argv[1:]
    print(f"{len(ops)} patterns")
    for i, (a, pa) in enumerate(ops):
        for b, pb in ops[i + 1:]:
            if want and not any(a.startswith(w) or b.startswith(w) for w in want):
                continue
            if all(x == y or x == "-" or y == "-" for x, y in zip(pa, pb)):
                fa, fb = 16 - pa.count("-"), 16 - pb.count("-")
                wins = a if fa > fb else b if fb > fa else "neither (same number of fixed bits)"
                print(f"{a:12} {pa}\n{b:12} {pb}   -> {wins} wins where both match\n")


if __name__ == "__main__":
    main()

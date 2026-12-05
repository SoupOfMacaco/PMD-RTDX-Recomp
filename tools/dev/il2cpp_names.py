"""Names for the game's C# methods: IL2CPP's metadata joined to the method pointers in `main`.

A Unity game built with IL2CPP keeps every C# type's and method's name in
Data/Managed/Metadata/global-metadata.dat, and `main` holds a table of each method's address
(Il2CppCodeRegistration's methodPointers), indexed by the metadata's methodIndex. Joined, an
address in a crash report reads as `Namespace.Type::Method`.

  python tools/dev/il2cpp_names.py build                  writes dump/il2cpp/methods.tsv
  python tools/dev/il2cpp_names.py at <hex offset in main>...   the method holding each offset
  python tools/dev/il2cpp_names.py find <text>            methods whose name holds the text

Metadata version 24 (Unity 2018.3: 24.1). Methods of generic instantiations have no entry in
that table (they are in genericMethodPointers) and stay unnamed. The output is the game's own
data: it stays under dump/, which is never committed.
"""
import bisect
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import nso  # noqa: E402

META = os.path.join(ROOT, "dump", "il2cpp", "global-metadata.dat")
MAIN = os.path.join(ROOT, "dump", "exefs", "main")
OUT = os.path.join(ROOT, "dump", "il2cpp", "methods.tsv")
R_RELATIVE = 1027
# (offset, size) pairs after the magic and the version, in the header's order
STRINGS, METHODS, TYPES = 2, 5, 19


class Metadata:
    def __init__(self, path):
        with open(path, "rb") as f:
            self.b = f.read()
        magic, self.version = struct.unpack_from("<Ii", self.b, 0)
        if magic != 0xFAB11BAF or self.version != 24:
            raise SystemExit(f"{path}: not IL2CPP metadata version 24 (magic {magic:#x}, version {self.version})")
        self.pair = lambda i: struct.unpack_from("<ii", self.b, 8 + 8 * i)
        self.str_off = self.pair(STRINGS)[0]
        self.method_size = self.record_size(METHODS, (52, 56), 20)     # methodIndex's place tells 24.1 from 24.0
        self.type_size = self.record_size(TYPES, (100, 104, 92), None)

    def record_size(self, pair, candidates, _hint):
        off, size = self.pair(pair)
        fit = [c for c in candidates if size % c == 0 and self.plausible(off, size, c)]
        if not fit:
            raise SystemExit(f"metadata: no record size of {candidates} fits table {pair} ({size} bytes)")
        return fit[0]

    def plausible(self, off, size, rec):
        """Whether the table reads as records of that size: every record's first field is a name's offset."""
        strings = self.pair(STRINGS)[1]
        n = size // rec
        for i in range(0, n, max(1, n // 400)):
            name = struct.unpack_from("<I", self.b, off + i * rec)[0]
            if name >= strings or (name and self.b[self.str_off + name - 1] != 0):
                return False
        return True

    def string(self, index):
        end = self.b.index(b"\0", self.str_off + index)
        return self.b[self.str_off + index:end].decode("utf-8", "replace")

    def types(self):
        off, size = self.pair(TYPES)
        # 24.1's record, 100 bytes: name 0, namespace 4, byval 8, byref 12, declaringType 16, parent 20,
        # elementType 24, rgctxStart 28, rgctxCount 32, genericContainer 36, flags 40, fieldStart 44,
        # methodStart 48, five more starts, then the 16-bit counts from 76 (method_count first).
        # 24.0 has customAttributeIndex after the namespace: everything from there 4 bytes later.
        extra = self.type_size - 100
        for i in range(size // self.type_size):
            rec = off + i * self.type_size
            name, namespace = struct.unpack_from("<II", self.b, rec)
            declaring = struct.unpack_from("<i", self.b, rec + 16 + extra)[0]
            method_start = struct.unpack_from("<i", self.b, rec + 48 + extra)[0]
            method_count = struct.unpack_from("<H", self.b, rec + 76 + extra)[0]
            yield name, namespace, declaring, method_start, method_count

    def methods(self):
        off, size = self.pair(METHODS)
        index_at = 20 if self.method_size == 52 else 24
        for i in range(size // self.method_size):
            rec = off + i * self.method_size
            name = struct.unpack_from("<I", self.b, rec)[0]
            yield name, struct.unpack_from("<i", self.b, rec + index_at)[0]


def method_pointers(mod, count):
    """The methodPointers array: `count` pointers into text, named by a (count, pointer) pair in data."""
    target = {off: addend for off, typ, _sym, addend in mod.relocs if typ == R_RELATIVE}
    text_end = mod.text.mem + mod.text.size if hasattr(mod.text, "size") else mod.rodata.mem
    best = None
    for off in sorted(target):
        if off < 8:
            continue
        n = mod.u64(off - 8)
        if not count * 0.5 <= n <= count * 1.5:
            continue
        array = target[off]
        if all(array + 8 * k in target and target[array + 8 * k] < text_end for k in (0, 1, n // 2, n - 1)):
            if best is None or abs(n - count) < abs(best[0] - count):
                best = (n, array)
    if best is None:
        raise SystemExit("main: no method pointer table of about that many entries was found")
    n, array = best
    return [target.get(array + 8 * k, 0) for k in range(n)]


def build():
    md = Metadata(META)
    mod = nso.Module(MAIN)
    methods = list(md.methods())
    types = list(md.types())
    names = {}
    for ti, (name, namespace, declaring, start, count) in enumerate(types):
        full, d = md.string(name), declaring
        while 0 <= d < len(types):                       # a nested type: its outer types' names first
            full, d = md.string(types[d][0]) + "." + full, types[d][2]
            namespace = types[d][1] if 0 <= d < len(types) else namespace
        ns = md.string(namespace)
        for m in range(start, start + count) if start >= 0 else ():
            if m < len(methods):
                names[m] = (ns + "." if ns else "") + full + "::" + md.string(methods[m][0])
    indexed = max((ix for _n, ix in methods), default=-1) + 1
    pointers = method_pointers(mod, indexed)
    rows = {}
    for m, (_name, ix) in enumerate(methods):
        if 0 <= ix < len(pointers) and pointers[ix] and m in names:
            rows.setdefault(pointers[ix], names[m])     # (identical code folded into one: the first name)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        for addr in sorted(rows):
            f.write(f"{addr:x}\t{rows[addr]}\n")
    print(f"metadata {md.version} (method records of {md.method_size} bytes, type records of {md.type_size}): "
          f"{len(types):,} types, {len(methods):,} methods, {len(pointers):,} method pointers")
    print(f"wrote {OUT}: {len(rows):,} addresses named")


def load():
    if not os.path.exists(OUT):
        raise SystemExit(f"no {OUT}: run `il2cpp_names.py build` first")
    rows = []
    with open(OUT, encoding="utf-8") as f:
        for line in f:
            a, name = line.rstrip("\n").split("\t", 1)
            rows.append((int(a, 16), name))
    return rows


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build()
    elif cmd == "at":
        rows = load()
        addrs = [a for a, _n in rows]
        for arg in sys.argv[2:]:
            off = int(arg.replace("main+", ""), 16)
            i = bisect.bisect_right(addrs, off) - 1
            print(f"main+{off:#x}: " + (f"{rows[i][1]} (+{off - rows[i][0]:#x})" if i >= 0 else "?"))
    elif cmd == "find":
        for a, name in load():
            if sys.argv[2].lower() in name.lower():
                print(f"main+{a:#x}\t{name}")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()

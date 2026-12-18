"""Find where the running game keeps a number shown on screen (a test aid, Windows).

    memscan.py new  <value>     first pass: every 4-byte word that could hold <value>, in several encodings
    memscan.py next <value>     keep the candidates that now hold <value> (after it changed on screen)
    memscan.py show             the candidates left, with what they hold now

Encodings tried for a shown whole number V: a 32-bit integer V; a float within 1 of V; 16.16 fixed
point within 1 of V; an integer of tenths, hundredths or thousandths within 1 of V. The address found
goes to SSBU_LIVE's WATCH=<address> (with SSBU_WATCH=1) to learn which game function writes it.
The candidates are kept in memscan.npz in the current directory.
"""
import ctypes, sys
import ctypes.wintypes as wt
import numpy as np

K = ctypes.WinDLL('kernel32', use_last_error=True)


class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_ulonglong), ('AllocationBase', ctypes.c_ulonglong), ('AllocationProtect', wt.DWORD),
                ('PartitionId', wt.WORD), ('RegionSize', ctypes.c_ulonglong), ('State', wt.DWORD), ('Protect', wt.DWORD), ('Type', wt.DWORD)]


def process():
    import subprocess
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq ssbu.exe', '/FO', 'CSV', '/NH'], capture_output=True, text=True).stdout
    pid = int(out.split(',')[1].strip('"'))
    K.OpenProcess.restype = wt.HANDLE
    h = K.OpenProcess(0x0410, False, pid)   # VM_READ | QUERY_INFORMATION
    if not h:
        raise SystemExit('cannot open the game process')
    return h


def read(h, addr, size):
    buf = (ctypes.c_char * size)()
    got = ctypes.c_size_t()
    K.ReadProcessMemory.argtypes = [wt.HANDLE, ctypes.c_ulonglong, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
    if not K.ReadProcessMemory(h, addr, buf, size, ctypes.byref(got)) or got.value != size:
        return None
    return np.frombuffer(buf, dtype=np.uint32)


def regions(h):
    K.VirtualQueryEx.argtypes = [wt.HANDLE, ctypes.c_ulonglong, ctypes.POINTER(MBI), ctypes.c_size_t]
    a, m = 0x10000, MBI()
    while a < 0x7FFFFFFF0000 and K.VirtualQueryEx(h, a, ctypes.byref(m), ctypes.sizeof(m)):
        if m.State == 0x1000 and m.Protect == 0x04 and m.Type != 0x1000000:   # committed, read-write, not an image
            yield m.BaseAddress, m.RegionSize
        a = m.BaseAddress + m.RegionSize


ENC = ['int', 'float', 'fixed16', 'tenths', 'hundredths', 'thousandths']


def holds(words, v):
    """A row of booleans per encoding: could this word show as v?"""
    f = words.view(np.float32)
    i = words.view(np.int32)
    with np.errstate(invalid='ignore'):
        return [i == v, (f > v - 1) & (f < v + 1), (i > (v - 1) << 16) & (i < (v + 1) << 16),
                (i > (v - 1) * 10) & (i < (v + 1) * 10), (i > (v - 1) * 100) & (i < (v + 1) * 100), (i > (v - 1) * 1000) & (i < (v + 1) * 1000)]


def main():
    cmd = sys.argv[1]
    h = process()
    if cmd == 'new':
        v = int(sys.argv[2])
        found = [[] for _ in ENC]
        total = 0
        for base, size in regions(h):
            for off in range(0, size, 64 << 20):
                n = min(64 << 20, size - off)
                w = read(h, base + off, n)
                if w is None:
                    continue
                total += n
                for k, mask in enumerate(holds(w, v)):
                    idx = np.nonzero(mask)[0]
                    if len(idx):
                        found[k].append(base + off + idx.astype(np.uint64) * 4)
        cands = {e: (np.concatenate(f) if f else np.zeros(0, np.uint64)) for e, f in zip(ENC, found)}
        np.savez('memscan.npz', **cands)
        print(f'{total >> 20} MB read;', ', '.join(f'{e} {len(c)}' for e, c in cands.items()))
        return
    cands = dict(np.load('memscan.npz'))
    if cmd == 'next':
        v = int(sys.argv[2])
        for k, e in enumerate(ENC):
            addrs = cands[e]
            keep = []
            pages = addrs >> np.uint64(12)
            upages, starts = np.unique(pages, return_index=True)   # (the addresses are in order)
            ends = np.append(starts[1:], len(addrs))
            for page, s0, e0 in zip(upages, starts, ends):   # (a page read once, its candidates looked at together)
                w = read(h, int(page) << 12, 4096)
                if w is None:
                    continue
                mine = addrs[s0:e0]
                ok = holds(w[((mine & np.uint64(4095)) >> np.uint64(2)).astype(np.int64)], v)[k]
                keep.append(mine[ok])
            cands[e] = np.concatenate(keep) if keep else np.zeros(0, np.uint64)
        np.savez('memscan.npz', **cands)
        print(', '.join(f'{e} {len(c)}' for e, c in cands.items()))
    for e in ENC:
        if cmd == 'show' or len(cands[e]) <= 12:
            for a in cands[e][:40]:
                w = read(h, int(a), 4)
                if w is not None:
                    print(f'  {e:12} {int(a):#x}: int {int(w.view(np.int32)[0])}  float {float(w.view(np.float32)[0]):.4f}  hex {int(w[0]):#010x}')


main()

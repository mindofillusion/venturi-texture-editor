from pathlib import Path
import sys
import numpy as np
import struct

def addr(ptr, bank=0):
    assert 0x200000 <= ptr < 0x300000, hex(ptr)
    return (bank - 1) * 0x100000 + ptr


def long(cpu, i):
    return struct.unpack_from(">I", cpu, i)[0]


def get(cpu, n, off):
    pos = 0xFC056 if not n else 0xEFFEA + (n - 1) * 250
    i = cpu.index(struct.pack(">I", off + 0x100000), pos - 72, pos + 70)
    assert cpu[i - 6 : i - 4] == b"\x23\xfc"
    return long(cpu, i - 4)


def read(cpu, n):
    idx = np.frombuffer(
        cpu, ">u2", 1952, (addr(get(cpu, n, 0xE68), 4) if n else 0x5F6EA2)
    ).astype(int)
    groups = []
    for lo in range(0, idx.max() + 1, 16):
        bank, r0, p = struct.unpack_from(
            ">HII",
            cpu,
            (addr(get(cpu, n, 0xE64), 4) if n else 0xFD58E) + (lo // 16) * 10,
        )
        count = min(16, int(idx.max()) + 1 - lo)
        src, tab = addr(r0, bank), addr(p, bank)
        words = np.frombuffer(cpu, ">i2")
        offs = words[src // 2 : src // 2 + count * 20].astype(int)
        cols = words[tab // 2 + offs[:, None] // 2 + np.arange(4)].astype(int)
        cells = np.concatenate(
            [
                tab + cols[:, j, None] + np.arange(size) * 4
                for j, size in enumerate([4, 4, 3, 4])
            ],
            axis=1,
        )
        groups.append(cells.reshape(-1, 20, 15))
    return idx, np.concatenate(groups)


def palettes(cpu, n):
    if n == 0:
        return 0xFCD52, np.frombuffer(cpu, ">u2", 31 * 34, 0xFCD52).reshape(2, -1, 17)
    start = 0xEFFA6 + (n - 1) * 250
    offset = addr(long(cpu, start + 0xAC), 4)
    size = cpu[start + 0xBD] + 1
    return offset, np.frombuffer(cpu, ">u2", size * 34, offset).reshape(2, -1, 17)


def load(path):
    b = bytearray(Path(path).read_bytes())
    return bytearray(
        np.frombuffer(b, "<u2", 0x480000, 4096).astype(">u2").tobytes()
    ), np.frombuffer(b, "u1", offset=len(b) - 0x4000000).reshape(-1, 128)

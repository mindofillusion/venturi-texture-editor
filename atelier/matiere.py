"""Audit des ruptures de matière au bord d'une case, après décodage de la ROM."""

import numpy as np

from terrain import read, load, palettes
from disposition import END
from codec import decode


def palette(p, n):
    w = np.frombuffer(p, ">u2")
    t = palettes(p, n)[1].astype(int)
    rgb = np.zeros((256, 16), np.int64)
    rgb[t[0, :, 0] // 32] = (t[0, :, 1:] << 16) | t[1, :, 1:]
    start = p.index(bytes.fromhex("4e75000e"), END, END + 128) + 2
    off = start + int(w[start // 2 + n])
    mask = np.zeros((256, 16), bool)
    while w[off // 2] == 0x3345:
        mask.flat[w[off // 2 + 1] // 2] = True
        off += 4
    assert w[off // 2] == 0x4E75
    rgb[mask] = -1
    rgb[:, 0] = -2
    return rgb


def check(p, c, n):
    w = np.frombuffer(p, ">u2")
    rgb = palette(p, n)
    ix, loc = read(p, n)
    keys = w[loc[ix] // 2].astype(int) | (w[loc[ix] // 2 + 1].astype(int) << 16)
    keys, inv = np.unique(keys, return_inverse=True)
    flags = keys >> 16
    t = (keys & 65535) | ((flags & 112) << 12)
    px = decode(c[t].tobytes())
    px = np.where((flags & 2)[:, None, None] > 0, px[:, ::-1], px)
    px = np.where((flags & 1)[:, None, None] > 0, px[:, :, ::-1], px)
    colors = rgb[(flags >> 8)[:, None, None], px]
    # Inspect the four external edges, using the prevalent colour from each.
    lut = inv.reshape(ix.size, 20, 15)
    sides = []
    for vec, axis, step in [
        (colors[:, :, -1], 1, 1),
        (colors[:, :, 0], 1, -1),
        (colors[:, -1, :], 2, 1),
        (colors[:, 0], 2, -1),
    ]:
        major = np.sort(vec)[:, 8]
        major[(vec == major[:, None]).sum(1) < 11] = -2
        v = np.roll(major[lut], step, axis=axis)
        v.swapaxes(0, axis)[0 if step == 1 else -1] = -2
        sides.append(v)
    around = np.stack(sides, -1)
    center = colors[:, 8, 8]
    dense = (colors == center[:, None, None]).sum((1, 2))
    ans = []
    for side in sides[:2]:
        # Any set of three neighbours necessarily includes one left or right edge.
        found = (
            (side != -2)
            & ((around == side[..., None]).sum(3) >= 3)
            & (center[lut] != side)
            & (dense[lut] >= 224)
            & (center[lut] != -2)
        )
        for i, x, y in np.argwhere(found):
            key = lut[i, x, y]
            ans.append(
                tuple(
                    map(
                        int,
                        (
                            i,
                            x,
                            y,
                            t[key],
                            flags[key] >> 8,
                            center[key],
                            side[i, x, y],
                            dense[key],
                        ),
                    )
                )
            )
    return sorted(set(ans))


# Joint clair entre les briques au-dessus du panneau du tunnel, vérifié
# dans Saint-Cloud. Exemption limitée au motif et à ses couleurs.
joint = (897, 11, 1, 154341, 146, 0x6EEE6EEE, 0x6A986A98, 225)


def anomalies(p, c, n):
    return [k for k in check(p, c, n) if not (n == 3 and k == joint)]


def avis(job, changes, path):
    if not changes:
        return ""
    p, c = load(path)
    messages = []
    for n in sorted({job.data[key][2] for key in changes}):
        for i, x, y, t, *_ in anomalies(p, c, n):
            messages.append(
                f"Table {n}, vue {i}, colonne {x}, ligne {y}, motif C{t:05X}"
            )
    if not messages:
        return "Aucun bloc de couleur isolé détecté dans les tables retouchées."
    return f"{len(messages)} raccord(s) à vérifier dans la ROM créée.\n" + "\n".join(
        messages[:5]
    )

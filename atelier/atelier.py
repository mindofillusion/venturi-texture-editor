"""Shared-road tiles for the existing AutoIt VTX1 editor. Work on a private copy."""

import configparser, csv, hashlib, sys
from pathlib import Path
import numpy as np
from terrain import load, palettes
from codec import encode, decode


def check(ok, why):
    if not ok:
        raise ValueError(why)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def rgb(w):
    w = int(w)
    return "".join(
        f"{round(c * 255 / 31):02X}"
        for c in (
            ((w >> 8 & 15) * 2 + (w >> 14 & 1)),
            ((w >> 4 & 15) * 2 + (w >> 13 & 1)),
            ((w & 15) * 2 + (w >> 12 & 1)),
        )
    )


def config():
    cp = configparser.ConfigParser(interpolation=None)
    cp.optionxform = str
    return cp


class Atelier:
    def __init__(self, rom):
        self.rom = Path(rom)
        self.sha = digest(self.rom.read_bytes())
        check(self.sha == EXPECTED, "ROM de départ incompatible")
        self.cpu, self.tiles = load(self.rom)
        self.words = np.frombuffer(self.cpu, ">u2")
        table = Path(__file__).with_name("Mutualisation.csv")
        check(digest(table.read_bytes()) == MANIFEST, "Table incompatible")
        with table.open(encoding="utf-8-sig") as src:
            self.data = {
                k: (int(d[1:], 16), int(a, 16), int(n), int(t))
                for k, d, a, n, t, _, _ in list(csv.reader(src, delimiter=";"))[1:]
            }

        free = Path(__file__).with_name("reserve.bin").read_bytes()
        check(digest(free) == RESERVE, "Réserve incompatible")
        slots = set(map(int, np.frombuffer(free, ">u4")))
        self.free = slots
        self.assigned = {}
        # Keep the addresses of earlier projects where safe. For isolated edits
        # prefer a singleton in the same bank to preserve contiguous runs.
        ids = {key: int(key[1:], 16) for key in self.data}
        pool = slots - set(ids.values())
        for key, i in ids.items():
            if i in slots:
                self.assigned[key] = i
            else:
                possibles = [j for j in pool if j >> 16 == i >> 16]
                check(bool(possibles), "Banque saturée")
                j = min(possibles, key=lambda x: ((x - 1 in pool) + (x + 1 in pool), x))
                self.assigned[key] = j
                pool.remove(j)
        check(len(set(self.assigned.values())) == len(ids), "Collision de cases")

    def project(self, key, phase):
        check(key in self.data and phase in (0, 1), "Tuile ou palette inconnue")
        d, a, n, t = self.data[key]
        attr = int(self.words[a // 2 + 1])
        check(
            int(self.words[a // 2]) | ((attr & 112) << 12) == d and attr >> 8 == t,
            "Renvoi incohérent",
        )
        check(
            int(key[1:], 16) >> 16 == d >> 16
            and not self.tiles[int(key[1:], 16)].any(),
            "Case indisponible",
        )
        table = palettes(self.cpu, n)[1][phase]
        colour = table[table[:, 0] == 32 * t, 1:]
        check(colour.shape == (1, 16), "Palette ambiguë")
        pix = decode(self.tiles[d].tobytes()).reshape(16, 16)
        cp = config()
        cp["projet"] = dict(
            format="VTX1",
            largeur=16,
            hauteur=16,
            calques=1,
            nom=f"Route-{key}-palette-{phase}",
            palette_verifiee=1,
            source_type="route_partagee",
            source_sha256=self.sha,
            route_id=key,
            phase=phase,
        )
        cp["palette"] = {f"c{i:X}": rgb(v) for i, v in enumerate(colour[0])}
        cp["calque0"] = {
            f"y{i:03}": "".join(f"{x:X}" for x in line) for i, line in enumerate(pix)
        }
        return cp

    def export(self, folder):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=False)
        for key in self.data:
            for phase in (0, 1):
                with (folder / f"{key}-palette-{phase}.vtx").open(
                    "x", encoding="ascii"
                ) as out:
                    self.project(key, phase).write(out, space_around_delimiters=False)

    def parse(self, cp):
        head = cp["projet"]
        key = head["route_id"]
        expect = self.project(key, int(head["phase"]))
        for name, value in expect["projet"].items():
            # Older VTX1 road projects share the same palette, identifiers and bitmaps.
            if name == "source_sha256" and head[name] in (LEGACY, CINEMA, REFLETS, ANNEAU, CRENEAUX, PODIUM, ENVOL, NEUF, V095, V100, V101):
                continue
            if name not in ("calques", "nom"):
                check(head[name] == value, "Métadonnées modifiées")
        check(dict(cp["palette"]) == dict(expect["palette"]), "Palette modifiée")
        layers = int(head["calques"])
        check(1 <= layers <= 4, "Nombre de calques invalide")
        img = np.zeros((16, 16), np.uint8)
        for level in range(layers):
            for y in range(16):
                row = cp[f"calque{level}"][f"y{y:03}"]
                check(
                    len(row) == 16
                    and all(
                        ch in ("0123456789ABCDEFabcdef" + ("." if level else ""))
                        for ch in row
                    ),
                    "Ligne invalide",
                )
                for x, ch in enumerate(row):
                    if ch != ".":
                        img[y, x] = int(ch, 16)
        raw = encode(img[None])
        check(
            len(raw) == 128 and np.array_equal(decode(raw)[0], img), "Encodage invalide"
        )
        # Old city composites must never overwrite the new clear shoulders.
        if head["source_sha256"] not in (EXPECTED,V095,V100, V101) and key in OLD_BUILDINGS:
            check(raw == self.tiles[OLD_BUILDINGS[key]].tobytes(),
                  key + " contient une ancienne façade. Reprendre cette retouche sur le projet 1.0.")
            raw = self.tiles[self.data[key][0]].tobytes()
        return key, raw

    def apply(self, files, out):
        result = bytearray(self.rom.read_bytes())
        check(digest(result) == self.sha, "La ROM a changé")
        changes = {}
        for file in files:
            cp = config()
            with Path(file).open(encoding="utf-8-sig") as f:
                cp.read_file(f)
            key, raw = self.parse(cp)
            d, a, _, _ = self.data[key]
            if raw == self.tiles[d].tobytes():
                continue
            check(
                key not in changes or changes[key] == raw,
                "Deux versions différentes pour " + key,
            )
            changes[key] = raw
        for key, raw in changes.items():
            d, a, _, _ = self.data[key]
            old = self.assigned[key]
            result[4096 + a : 4098 + a] = (old & 65535).to_bytes(2, "little")
            off = len(result) - 0x4000000 + 128 * old
            result[off : off + 128] = raw
        check(len(result) == 77467648, "Taille ROM incohérente")
        with Path(out).open("xb") as f:
            f.write(result)
        return sorted(changes)


OLD_BUILDINGS = {'C1F0A0': 84014, 'C1F088': 83988, 'C1EFEA': 83734, 'C1F26F': 84618,
                 'C1F2B2': 84701, 'C1F2DB': 84745, 'C1F1E8': 84447, 'C1F0A3': 84017,
                 'C1EFD2': 83717, 'C1F59B': 83570, 'C1F467': 85189, 'C1F45A': 85161,
                 'C1F14D': 84264, 'C1F342': 84854, 'C1F26B': 120578}
RESERVE = "c1bb973e0abfe20bc5166c245a2f384e4e80a08d9eb714bedf50a97b71b14999"
EXPECTED = "21c72d86ebfff26d4a1ed84261d342a0a789e05685e2d7adba1997544782471c"
V101 = "1d32553102cb80e38024dd79eaacd7354d9c741718d1c49e1121f0b178d06746"
V100 = "bf6aec8db20281fa90100dbee0cc7d30bd3cc52b0a632c5410dd2ac315868925"
V095 = "7c3b10fbfb715b120e2686c250911f6a9f05b8a7d23dab8656caad2be33ea356"
NEUF = "de99288fb361cf7861482fcb4f79505f6314c6919eaacb38fcc4b8e7f0f9e27a"
ENVOL = "542de90e45def5374adabb256927da30c94bd1fc80c748c69902e6ce55eadb8e"
PODIUM = "ccc6e636e1fabb9acd9fa506cbe0fdc569d5034991cf8524677175afd19ce107"
CRENEAUX = "5b094eb9595f737e6ef52614d71709592ac939ef625be6babf7b5d20710698c4"
ANNEAU = "333caddcdca5974a292028b4c4e38f248d1838bf0a39e9bf3ef75a9b61c18f9c"
REFLETS = "c5b64f53563066f2164f6aedfa8032ed47ace3cd040f25eb6f858c15538665ad"
CINEMA = "9223a4095631cc506873f6d6e07121e8bc6910631b26723fb840f98147238a1b"
LEGACY = "7a69e8a4b08e47ca1945eed9509723bf38901facd618d94d0224edf1df70248d"
MANIFEST = "5a5529af5081417357b4ebdb1cb240505c627fe9e2fdab91dbea3269ea8197e3"
if __name__ == "__main__":
    try:
        job = Atelier(sys.argv[1])
        if sys.argv[2] == "export":
            job.export(sys.argv[3])
        elif sys.argv[2] == "apply" and len(sys.argv) > 4:
            print("Cases reprises :", job.apply(sys.argv[4:], sys.argv[3]))
        else:
            raise ValueError("Indiquer export ou apply et une destination")
    except (OSError, ValueError, KeyError, IndexError, configparser.Error) as exc:
        sys.exit(f"Refus : {exc}")

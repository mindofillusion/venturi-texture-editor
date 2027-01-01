from atelier import *
from tempfile import TemporaryDirectory
import copy


def test():
    a = Atelier(sys.argv[1] if len(sys.argv) > 1 else "relief.neo")
    with TemporaryDirectory() as temp:
        t = Path(temp)
        a.export(t / "vtx")
        projects = list((t / "vtx").glob("*.vtx"))
        assert len(projects) == 2 * len(a.data)
        assert not a.apply(projects, t / "identique.neo")
        assert digest((t / "identique.neo").read_bytes()) == a.sha

        def invalid(cp):
            try:
                a.parse(cp)
            except ValueError:
                return
            raise AssertionError("Invalid project accepted")

        edited = []
        for key in a.data:
            cp = a.project(key, 0)
            bad = copy.deepcopy(cp)
            bad["palette"]["c1"] = "ABCXYZ"
            invalid(bad)
            bad = copy.deepcopy(cp)
            bad["calque0"]["y000"] = "." * 16
            invalid(bad)
            cp["projet"]["calques"] = "2"
            cp["calque1"] = {f"y{i:03}": "." * 16 for i in range(16)}
            cp["calque1"]["y000"] = (
                "1" if cp["calque0"]["y000"][0] != "1" else "2"
            ) + "." * 15
            edited.append(t / (key + ".vtx"))
            with edited[-1].open("x", encoding="ascii") as f:
                cp.write(f, space_around_delimiters=False)
        assert len(a.apply(edited, t / "essai.neo")) == len(a.data)
        from matiere import avis

        assert avis(a, [], t / "identique.neo") == ""
        assert avis(a, list(a.data), t / "essai.neo").startswith("Aucun bloc")
        p, c = load(t / "essai.neo")
        words = np.frombuffer(p, ">u2")
        keys = []
        for key, (target, off, n, pal) in a.data.items():
            k = a.assigned[key]
            assert k in a.free and k >> 16 == int(key[1:], 16) >> 16
            keys.append(k)
            assert int(words[off // 2]) | ((int(words[off // 2 + 1]) & 112) << 12) == k
            assert np.array_equal(a.tiles[target], c[target])
            assert (
                decode(a.tiles[target].tobytes()) != decode(c[k].tobytes())
            ).sum() == 1
        assert set(np.flatnonzero((a.tiles != c).any(axis=1))) == set(keys)
        assert set(np.flatnonzero(a.words != words)) == {
            v[1] // 2 for v in a.data.values()
        }
        try:
            a.apply(edited, t / "essai.neo")
        except FileExistsError:
            pass
        else:
            raise AssertionError("Overwrite")
        # Simuler un aplat qui casse le raccord sur la vue 966 de Dijon.
        suspect = next(k for k, slot in a.assigned.items() if slot == 0x09D66)
        project = a.project(suspect, 0)
        for y in range(16):
            project["calque0"][f"y{y:03}"] = "C" * 16
        flat = t / "aplat.vtx"
        with flat.open("x", encoding="ascii") as f:
            project.write(f, space_around_delimiters=False)
        changed = a.apply([flat], t / "aplat.neo")
        assert "vue 966, colonne 6, ligne 7" in avis(a, changed, t / "aplat.neo")
        print(len(projects), "VTX,", len(edited), "isolated edits, no overwrite")


if __name__ == "__main__":
    test()

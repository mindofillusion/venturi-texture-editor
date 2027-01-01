"""Run with py tests.py or py tests.py --autoit PATH/AutoIt3.exe."""
import argparse
import configparser
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "atelier"))


def read(path):
    project = configparser.ConfigParser(interpolation=None)
    with path.open(encoding="utf-8-sig") as file:
        project.read_file(file)
    return project


def run_tests(cmd, tmp):
    def run(*args, expected=0):
        proc = subprocess.run([*cmd, *args], cwd=tmp, timeout=45)
        if proc.returncode != expected:
            raise RuntimeError(f"{args} returned {proc.returncode}, expected {expected}")

    src = ROOT / "Exemples/Vibreur.vtx"
    original = read(src)
    copy = tmp / "copie.vtx"
    run("--selftest", src, copy)
    assert read(copy) == original
    run("--selftest", src, copy, expected=8)
    edited = tmp / "essai.vtx"
    run("--selftest-paint", copy, edited)
    changed = read(edited)
    assert changed["calque1"]["y002"][5] == "E"
    assert changed["calque1"]["y000"][10] == "."
    assert changed["calque0"] == original["calque0"]
    assert changed["palette"] == original["palette"]
    preview = tmp / "apercu.png"
    run("--apercu", edited, preview)
    assert preview.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    run("--apercu", src, preview, expected=8)
    invalid = tmp / "invalide.vtx"
    invalid.write_bytes(src.read_bytes().replace(b"y000=", b"y000=.", 1))
    run("--selftest", invalid, tmp / "rejet.vtx", expected=3)
    print("VTX1 load, save, paint, erase, PNG and invalid input OK")


def test_tools():
    import numpy as np
    from atelier import RESERVE, MANIFEST, digest, encode, decode, Atelier
    for name, sha in (("reserve.bin", RESERVE), ("Mutualisation.csv", MANIFEST)):
        assert digest((ROOT / "atelier" / name).read_bytes()) == sha
    tiles = np.arange(256, dtype=np.uint8).reshape((1, 16, 16)) % 16
    assert np.array_equal(decode(encode(tiles)), tiles)
    try:
        Atelier(ROOT / "Exemples/Vibreur.vtx")
    except ValueError as exc:
        assert "incompatible" in str(exc)
    else:
        raise AssertionError("Unexpected ROM accepted")
    print("Manifest, reserve, 16 colour codec and ROM rejection OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--autoit", type=Path)
    parser.add_argument("--tools", action="store_true")
    args = parser.parse_args()
    command = ([args.autoit.resolve(), "/ErrorStdOut", ROOT / "src/editeur-textures.au3"]
               if args.autoit else [ROOT / "Venturi-Texture-Editor.exe"])
    if args.tools:
        test_tools()
    with tempfile.TemporaryDirectory(prefix="Venturi VTX ") as d:
        run_tests(command, Path(d))

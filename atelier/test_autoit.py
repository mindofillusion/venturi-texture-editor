"""Exercise the installed editor's VTX1 load/save routines without opening a desktop window."""

import re, sys, tempfile, subprocess
from pathlib import Path
from atelier import Atelier, digest


def verify(kit):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        a = Atelier(sys.argv[2] if len(sys.argv) > 2 else "relief.neo")
        a.export(folder / "src")
        (folder / "out").mkdir()
        code = (kit / "src/editeur-textures.au3").read_text(encoding="utf-8-sig")
        save = (kit / "src/sauvegarde-projet.au3").read_text(encoding="utf-8-sig")
        src = """Global $w,$h,$layers,$layer,$scale,$palette[16],$swatch[16],$pixels[4][112][320],$path,$name,$brakeRows,$help,$mirror,$dirty
Local $handle = FileFindFirstFile(@ScriptDir & '\\src\\*.vtx')
While True
 Local $file = FileFindNextFile($handle)
 If @error Then ExitLoop
 If Not _Load(@ScriptDir & '\\src\\' & $file) Then Exit 11
 If Not _Save(@ScriptDir & '\\out\\' & $file) Then Exit 12
WEnd
FileClose($handle)
Exit 0
Func _Layers()
EndFunc
Func _Info()
EndFunc
"""
        for fn, source in (("_Load", code), ("_WriteProject", code), ("_Save", save)):
            src += re.search(r"(?ms)^Func " + fn + r"\(.*?^EndFunc", source)[0] + "\n"
        au = folder / "check.au3"
        au.write_text(src, encoding="utf-8-sig")
        subprocess.run(
            [
                Path(sys.argv[1]).resolve(),
                "/ErrorStdOut",
                au,
            ],
            cwd=folder,
            check=True,
            timeout=180,
        )
        files = list((folder / "out").glob("*.vtx"))
        assert len(files) == 188, len(files)
        assert not a.apply(files, folder / "copie.neo")
        assert digest((folder / "copie.neo").read_bytes()) == a.sha
        print("AutoIt VTX1", len(files), "OK")


if __name__ == "__main__":
    verify(Path(__file__).resolve().parents[1])

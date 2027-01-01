from pathlib import Path
import subprocess
import argparse

ROOT = Path(__file__).resolve().parent
EXE = ROOT / 'Venturi-Texture-Editor.exe'
MAIN = ROOT / 'src' / 'editeur-textures.au3'


def build(autoit):
    autoit = autoit.resolve()
    check = autoit / 'Au3Check.exe'
    compiler = autoit / 'Aut2Exe' / 'Aut2Exe.exe'
    for tool in (check, compiler):
        if not tool.is_file():
            raise SystemExit(f'Outil manquant — {tool}')
    subprocess.run([check, '-q', '-I', autoit / 'Include', MAIN], check=True, timeout=30)
    subprocess.run([compiler, '/in', MAIN, '/out', EXE, '/x64', '/nopack'],
                   check=True, timeout=60)
    if not EXE.is_file():
        raise SystemExit('Exécutable introuvable')
    print(EXE)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Construire Venturi Texture Editor pour Windows x64')
    parser.add_argument('autoit', type=Path, help='Répertoire contenant AutoIt3.exe')
    build(parser.parse_args().autoit)

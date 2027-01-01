"""Front end for applying VTX1 edits to a clean v1.02 cartridge."""

from pathlib import Path
import tkinter as tk
from tkinter import filedialog as pick, messagebox as box
from atelier import Atelier
from matiere import avis


def main():
    ui = tk.Tk()
    ui.withdraw()
    try:
        rom = pick.askopenfilename(
            parent=ui,
            title="1/3    ROM Venturi France 25 v1.02 d’origine",
            filetypes=[("Cartouche NeoSD", "*.neo")],
        )
        if not rom:
            return
        job = Atelier(rom)
        files = pick.askopenfilenames(
            parent=ui,
            title="2/3    Sélectionner toutes les retouches à intégrer",
            initialdir=Path(__file__).resolve().parents[1] / "build" / "VTX",
            filetypes=[("Projet de texture Venturi", "*.vtx")],
        )
        if not files:
            return
        out = pick.asksaveasfilename(
            parent=ui,
            title="3/3    Créer une nouvelle cartouche sous un nom libre",
            initialdir=Path(rom).parent,
            initialfile="Venturi-retouches.neo",
            defaultextension=".neo",
            filetypes=[("Cartouche NeoSD", "*.neo")],
            confirmoverwrite=False,
        )
        if not out:
            return
        keys = job.apply(files, out)
        try:
            bilan = avis(job, keys, out)
        except Exception as exc:
            bilan = f"Contrôle des raccords indisponible ({exc})"
        box.showinfo(
            "Venturi",
            f"Copie créée dans {out}\n\nVous avez retouché {len(keys)} des 94 motifs.\nIl reste {len(job.free) - len(keys)} cases dans la réserve.\nLes autres références au motif partagé sont conservées.\n\n{bilan}",
            parent=ui,
        )
    except FileExistsError:
        box.showerror(
            "Venturi", "Le fichier existe déjà. Choisissez un autre nom.", parent=ui
        )
    except Exception as exc:
        box.showerror("Création impossible", str(exc), parent=ui)
    finally:
        ui.destroy()


if __name__ == "__main__":
    main()

# Venturi Texture Editor

Éditez les textures de [Venturi Gentlemen’s Racing](https://github.com/mindofillusion/venturi-gentlemens-racing) au format VTX1. Le studio présente les pixels à leur échelle entière, avec une palette de 16 indices, quatre calques au maximum et un fond de contrôle.

**[Télécharger la version Windows x64](https://github.com/mindofillusion/venturi-texture-editor/releases/download/v0.1.0/Venturi-Texture-Editor-0.1.0-win64.zip)** · [Exemple VTX](Exemples/Vibreur.vtx) · [Sources](src) · [Licence MIT](LICENSE)

![Exemple de vibreur en deux calques, exporté depuis l’éditeur](Exemples/Vibreur.png)

## Premier essai sans ROM

1. Extrayez **tout le ZIP** puis lancez `Venturi-Texture-Editor.exe`. Le projet [Vibreur](Exemples/Vibreur.vtx) s’ouvre automatiquement. L’éditeur fonctionne sans installation de Python ni d’AutoIt.
2. Choisissez **Enregistrer sous** pour travailler sur une copie. Le premier calque porte la chaussée, le second le vibreur.
3. Sélectionnez **Calque 2**, choisissez une couleur dans le nuancier puis utilisez **Crayon** ou **Pinceau 3×3**. La gomme révèle le calque inférieur. Sur le premier calque, elle inscrit l’indice transparent 0.
4. Utilisez **Fond de contrôle** pour visualiser les zones transparentes sur un damier, en vert, en blanc ou en noir. Enregistrez le projet VTX pour conserver les calques.

Le vibreur est un exemple original de 16 × 16 pixels. Il est indépendant du jeu et ne porte aucun identifiant de cartouche. Pour intervenir sur une texture du jeu, partez d’un fichier exporté depuis votre propre ROM.

### Aperçu PNG

Dans PowerShell, utilisez un nom de sortie libre. La commande exporte le dessin agrandi avec son fond de contrôle. Les calques restent dans le fichier VTX.

```powershell
.\Venturi-Texture-Editor.exe --apercu ".\Exemples\Vibreur.vtx" ".\Mon-apercu.png"
```

## Retoucher les tuiles de route de la 1.02

Cette partie nécessite votre copie locale de **Venturi France 25 MVS 1.02**, Python 3.11 ou ultérieur et NumPy. Le sélecteur graphique utilise également Tkinter. Le fichier d’entrée attendu a pour empreinte SHA-256 `21c72d86ebfff26d4a1ed84261d342a0a789e05685e2d7adba1997544782471c`. Le dépôt et le ZIP ne contiennent ni jeu ni BIOS.

### Extraire les projets

Depuis la racine du dossier extrait, adaptez le chemin de la ROM et choisissez un répertoire de destination qui n’existe pas encore.

```powershell
py -m pip install -r requirements.txt
$rom = "D:\roms\Venturi-France-25-v1.02-MVS.neo"
py atelier/atelier.py $rom export build/VTX
```

Les **94 motifs** ont chacun deux variantes de palette, soit **188 fichiers VTX**. Les deux variantes partagent le même dessin. Ouvrez une variante par motif, gardez la palette et les métadonnées intactes et enregistrez vos modifications sous un nouveau nom.

### Produire une copie du jeu

Lancez `py atelier/Creer-ROM.py`. Choisissez la ROM 1.02 intacte, les projets modifiés, puis un nom de sortie libre. Les calques sont aplatis pour l’intégration. Chaque motif modifié utilise une case de réserve. Le programme conserve la ROM source et refuse d’écraser une sortie existante. Il signale les retouches contradictoires pour un même motif. Le contrôle des raccords est disponible dans cette interface.

La ligne de commande accepte également un ou plusieurs projets VTX.

```powershell
py atelier/atelier.py $rom apply build/Venturi-retouches.neo "build/VTX/Ma-retouche.vtx"
```

## Format et limites

- Le [lecteur](src/editeur-textures.au3) accepte les formats 8 × 8, 16 × 16, 80 × 48 et 192 × 64. La réinsertion dans la 1.02 est limitée aux tuiles de route de 16 × 16 exportées par [l’atelier](atelier/atelier.py).
- Les projets INI contiennent les sections `[projet]`, `[palette]` et `[calque0]` à `[calque3]`. Une ligne de pixels est une suite d’indices hexadécimaux. Un point laisse voir les calques inférieurs et ne peut pas figurer sur le calque de base.
- L’[éditeur de circuits](https://github.com/mindofillusion/venturi-circuit-editor) traite séparément les tracés VTC.

## Compilation et tests

Avec [AutoIt 3](https://www.autoitscript.com/site/autoit/downloads/) et Python installés, adaptez le dossier AutoIt à votre poste. La version 0.1.0 a été compilée avec Au3Check et Aut2Exe 3.3.16.1.

```powershell
$autoit = "C:\Program Files (x86)\AutoIt3"
py build.py $autoit
py tests.py
py tests.py --autoit "$autoit\AutoIt3.exe"
```

Après installation de NumPy, `py tests.py --tools` vérifie aussi la table de correspondance, la réserve, le codage des tuiles et le refus d’une base incompatible. Les deux commandes suivantes nécessitent la ROM 1.02 et utilisent des copies temporaires.

```powershell
py atelier/test_atelier.py $rom
py atelier/test_autoit.py "$autoit\AutoIt3.exe" $rom
```

## Crédits et licence

Projet indépendant dirigé par [mindofillusion](https://github.com/mindofillusion), développé avec Codex, l’agent de programmation d’OpenAI. Les sources proviennent de [Venturi Gentlemen’s Racing](https://github.com/mindofillusion/venturi-gentlemens-racing/tree/1febc3f3e60cb84c75fe276855a29ffa8dea6003). La version de l’éditeur suit sa propre numérotation.

Les contributions originales de ce dépôt sont publiées sous [licence MIT](LICENSE). Les composants tiers, les marques et les ressources extraites de votre cartouche conservent leurs conditions respectives.

#pragma compile(FileDescription, Venturi Texture Editor)
#pragma compile(ProductName, Venturi Texture Editor)
#pragma compile(FileVersion, 0.1.0.0)
#pragma compile(ProductVersion, 0.1.0.0)
#include <GUIConstantsEx.au3>
#include <WindowsConstants.au3>
#include <StaticConstants.au3>
#include "affichage.au3"
#include <FileConstants.au3>
#include <MsgBoxConstants.au3>
Opt('MustDeclareVars', 1)
Opt('GUIOnEventMode', 0)
Global $w=80,$h=48,$scale=8,$layers=1,$layer=0,$color=1,$brush=1,$erase=False,$dirty=False,$path=''
Global $pixels[4][112][320],$palette[16],$swatch[16],$name='',$mirror=False,$background=0x2D7D46,$brakeRows=False
Global Const $rootDir = @Compiled ? @ScriptDir : @ScriptDir & "\.."
Global Const $demo = $rootDir & "\Exemples\Vibreur.vtx"
Global $workDir = FileExists($rootDir & "\build\VTX") ? $rootDir & "\build\VTX" : $rootDir & "\Exemples"
Global $gui=GUICreate('Venturi Gentlemen’s Racing   /   Atelier des textures 0.1.0', 960, 680)
Global $open=GUICtrlCreateButton('Ouvrir',12,10,75,27),$save=GUICtrlCreateButton('Enregistrer sous',92,10,120,27)
Global $backgroundLabel=GUICtrlCreateLabel('Fond de contrôle',800,187,140,20),$backgroundCombo=GUICtrlCreateCombo('',800,210,140,25)
GUICtrlSetData($backgroundCombo,'Vert|Noir|Blanc|Damier','Vert')
Global $pen=GUICtrlCreateButton('Crayon',225,10,70,27),$paint=GUICtrlCreateButton('Pinceau 3x3',300,10,95,27),$rubber=GUICtrlCreateButton('Gomme',400,10,70,27)
Global $canvas=_VScreen(12,48,768,480)
Global $layerLabel=GUICtrlCreateLabel('Calque actif',800,50,120,20),$layerCombo=GUICtrlCreateCombo('',800,72,140,25)
GUICtrlSetData($layerCombo,'Calque 1','Calque 1')
Global $add=GUICtrlCreateButton('+ calque',800,105,95,25),$remove=GUICtrlCreateButton('- calque',800,136,95,25)
Global $info=GUICtrlCreateLabel('Ouvrir un projet .vtx',12,545,900,23)
For $i=0 To 15
 $swatch[$i]=GUICtrlCreateLabel(Hex($i,1),12+$i*48,580,44,32,BitOR($SS_CENTER,$SS_CENTERIMAGE))
 GUICtrlSetBkColor($swatch[$i],0x777777)
Next
Global $help=GUICtrlCreateLabel('L’indice 0 est transparent. Sur un calque supérieur, la gomme révèle le dessin en dessous.',12,630,900,22)
_GDIPlus_Startup()
Global $surface=_GDIPlus_BitmapCreateFromScan0(768,480),$gfx=_GDIPlus_ImageGetGraphicsContext($surface),$lastx=-1,$lasty=-1
If $CmdLine[0]>0 Then
 If $CmdLine[1]='--selftest' Or $CmdLine[1]='--selftest-mirror' Or $CmdLine[1]='--selftest-paint' Or $CmdLine[1]='--apercu' Then
  If $CmdLine[0]<>3 Then Exit 2
  If FileExists($CmdLine[3]) Then Exit 8
 EndIf
 If $CmdLine[1]='--apercu' Then
  If StringLower(StringRight($CmdLine[3],4))<>'.png' Or Not _Load($CmdLine[2]) Then Exit 3
  _Render()
  Local $crop=_GDIPlus_BitmapCloneArea($surface,0,0,$w*$scale,$h*$scale)
  If Not _GDIPlus_ImageSaveToFile($crop,$CmdLine[3]) Then Exit 4
  _GDIPlus_BitmapDispose($crop)
  Exit 0
 EndIf
 If $CmdLine[1]='--selftest-paint' Then
  If Not _Load($CmdLine[2]) Or $layers<>2 Then Exit 3
  $layer=1
  $color=14
  _Paint(5,2)
  $erase=True
  _Paint(10,0)
  If Not _Save($CmdLine[3]) Then Exit 4
  Exit 0
 EndIf
 If $CmdLine[1]='--selftest-mirror' Then
  If Not _Load($CmdLine[2]) Or Not $mirror Then Exit 5
  $brush=1
  $erase=False
  $color=1
  _Paint(5,2)
  _Paint(74,3)
  If $pixels[0][2][5]<>1 Or $pixels[0][2][74]<>1 Or $pixels[0][3][5]<>1 Or $pixels[0][3][74]<>1 Then Exit 6
  If Not _Save($CmdLine[3]) Then Exit 7
  _CloseCanvas()
  _GDIPlus_Shutdown()
  GUIDelete($gui)
  Exit 0
 EndIf
 If $CmdLine[1]='--selftest' Then
  If Not _Load($CmdLine[2]) Then Exit 3
  If Not _Save($CmdLine[3]) Then Exit 4
  _CloseCanvas()
  _GDIPlus_Shutdown()
  GUIDelete($gui)
  Exit 0
 EndIf
 If Not _Load($CmdLine[1]) Then MsgBox($MB_ICONERROR,'Projet VTX','Projet invalide ou introuvable.')
Else
 If Not _Load($demo) Then MsgBox($MB_ICONWARNING,'Projet VTX','Exemple introuvable. Extrayez tout le ZIP ou ouvrez un projet VTX.')
EndIf
GUISetState(@SW_SHOW,$gui)
_Render()
While True
 Local $msg=GUIGetMsg()
 Switch $msg
  Case $GUI_EVENT_CLOSE
   If $dirty And MsgBox(BitOR($MB_YESNO,$MB_ICONWARNING),'Modifications','Fermer sans enregistrer les modifications ?')<>$IDYES Then ContinueLoop
   ExitLoop
  Case $open
   If $dirty And MsgBox(BitOR($MB_YESNO,$MB_ICONWARNING),'Modifications','Ouvrir un autre projet sans enregistrer ?')<>$IDYES Then ContinueLoop
   Local $f=FileOpenDialog('Ouvrir un projet Venturi',$workDir,'Projet Venturi (*.vtx)',1)
   If Not @error Then
    If Not _Load($f) Then MsgBox($MB_ICONERROR,'Erreur','Projet invalide ou dimensions non prises en charge.')
    _Render()
   EndIf
  Case $save
   If $path='' Then ContinueLoop
   Local $f=FileSaveDialog('Enregistrer le projet',$workDir,'Projet Venturi (*.vtx)',18)
   If Not @error Then
    If StringRight(StringLower($f),4)<>'.vtx' Then $f &= '.vtx'
    If _Save($f) Then
     $workDir=StringRegExpReplace($f,'[^\\/]+$','')
    Else
     MsgBox($MB_ICONERROR,'Erreur','Enregistrement impossible.')
    EndIf
   EndIf
  Case $backgroundCombo
   Switch GUICtrlRead($backgroundCombo)
    Case 'Noir'
     $background=0x000000
    Case 'Blanc'
     $background=0xFFFFFF
    Case 'Damier'
     $background=-1
    Case Else
     $background=0x2D7D46
   EndSwitch
   _Render()
  Case $pen
   $erase=False
   $brush=1
  Case $paint
   $erase=False
   $brush=3
  Case $rubber
   $erase=True
  Case $add
   If $path='' Then ContinueLoop
   If $layers<4 Then
    For $yy=0 To $h-1
     For $xx=0 To $w-1
      $pixels[$layers][$yy][$xx]=-1
     Next
    Next
    $layers+=1
    $layer=$layers-1
    $dirty=True
    _Layers()
   EndIf
  Case $remove
   If $layers>1 And $layer>0 Then
    For $ll=$layer To $layers-2
     For $yy=0 To $h-1
      For $xx=0 To $w-1
       $pixels[$ll][$yy][$xx]=$pixels[$ll+1][$yy][$xx]
      Next
     Next
    Next
    $layers-=1
    $layer=$layers-1
    $dirty=True
    _Layers()
    _Render()
   EndIf
  Case $layerCombo
   $layer=Number(StringTrimLeft(GUICtrlRead($layerCombo),7))-1
   If $layer<0 Or $layer >= $layers Then $layer=0
   _Info()
 EndSwitch
 For $i=0 To 15
  If $msg=$swatch[$i] Then
   $color=$i
   $erase=False
   _Info()
  EndIf
 Next
 Local $cur=GUIGetCursorInfo($gui)
 If $path<>"" And IsArray($cur) And $cur[2] And $cur[0]>=12 And $cur[1]>=48 And $cur[0]<12+$w*$scale And $cur[1]<48+$h*$scale Then
  Local $x=Int(($cur[0]-12)/$scale),$y=Int(($cur[1]-48)/$scale)
  If $x>=0 And $y>=0 And $x<$w And $y<$h And ($x<>$lastx Or $y<>$lasty) Then
   Local $steps=1
   If $lastx<0 Then
    $lastx=$x
    $lasty=$y
   EndIf
   $steps=Abs($x-$lastx)
   If $steps<Abs($y-$lasty) Then $steps=Abs($y-$lasty)
   If $steps=0 Then $steps=1
   For $pt=1 To $steps
    _Paint(Round($lastx+($x-$lastx)*$pt/$steps),Round($lasty+($y-$lasty)*$pt/$steps))
   Next
   $lastx=$x
   $lasty=$y
   _VPresent($canvas,$surface)
  EndIf
 Else
  $lastx=-1
  $lasty=-1
 EndIf
 Sleep(10)
WEnd
_CloseCanvas()
_GDIPlus_Shutdown()
GUIDelete($gui)

Func _Load($f)
 If IniRead($f,'projet','format','')<>'VTX1' Then Return False
 Local $nw=Int(IniRead($f,'projet','largeur','0')),$nh=Int(IniRead($f,'projet','hauteur','0')),$nl=Int(IniRead($f,'projet','calques','0'))
 If Not (($nw=8 And $nh=8) Or ($nw=16 And $nh=16) Or ($nw=80 And $nh=48) Or ($nw=192 And $nh=64)) Then Return False
 If $nl<1 Or $nl>4 Or IniRead($f,'projet','palette_verifiee','0')<>'1' Then Return False
 Local $temp[4][112][320],$pals[16]
 For $i=0 To 15
  Local $v=IniRead($f,'palette','c' & Hex($i,1),'')
  If Not StringRegExp($v,'^[0-9A-Fa-f]{6}$') Then Return False
  $pals[$i]=Dec($v)
 Next
 For $l=0 To $nl-1
  For $yy=0 To $nh-1
   Local $row=IniRead($f,'calque' & $l,'y' & StringFormat('%03d',$yy),'')
   If StringLen($row)<>$nw Or Not StringRegExp($row,'^[0-9A-Fa-f.]+$') Then Return False
   For $xx=0 To $nw-1
    Local $chx=StringMid($row,$xx+1,1)
    If $chx='.' Then
     If $l=0 Then Return False
     $temp[$l][$yy][$xx]=-1
    Else
     $temp[$l][$yy][$xx]=Dec($chx)
    EndIf
   Next
  Next
 Next
 $w=$nw
 $h=$nh
 $layers=$nl
 $layer=0
 $scale=Int(480/$h)
 If Int(768/$w)<$scale Then $scale=Int(768/$w)
 If $scale>24 Then $scale=24
 For $i=0 To 15
  $palette[$i]=$pals[$i]
  If $i=0 Then
   GUICtrlSetBkColor($swatch[$i],0x2D7D46)
  Else
   GUICtrlSetBkColor($swatch[$i],$palette[$i])
  EndIf
 Next
 For $l=0 To $layers-1
  For $yy=0 To $h-1
   For $xx=0 To $w-1
    $pixels[$l][$yy][$xx]=$temp[$l][$yy][$xx]
   Next
  Next
 Next
 $path=$f
 $name=IniRead($f,'projet','nom','sprite')
 $brakeRows=($w=80 And StringInStr($name,'-frein-')>0)
 If $brakeRows Then
  GUICtrlSetData($help,'Freinage : lignes modifiables 19 a 25. Pour la carrosserie, ouvrir la pose normale.')
 Else
  GUICtrlSetData($help,'L’indice 0 est transparent. Sur un calque supérieur, la gomme révèle le dessin en dessous.')
 EndIf
 $mirror=($nw=80 And IniRead($f,'projet','symetrie','aucune')='colonnes')
 $dirty=False
 _Layers()
 Return True
EndFunc
Func _Layers()
 Local $items=''
 For $i=1 To $layers
  If $i>1 Then $items &= '|'
  $items &= 'Calque ' & $i
 Next
 GUICtrlSetData($layerCombo,'|' & $items,'Calque ' & ($layer+1))
 _Info()
EndFunc
Func _Info()
 GUICtrlSetData($info,$name & '  -  ' & $w & ' x ' & $h & '  -  couleur ' & Hex($color,1) & '  -  calque ' & ($layer+1))
EndFunc
Func _Paint($x,$y)
 Local $r=Int($brush/2)
 For $yy=$y-$r To $y+$r
  If $brakeRows And ($yy<19 Or $yy>25) Then ContinueLoop
  For $xx=$x-$r To $x+$r
   If $xx>=0 And $xx<$w And $yy>=0 And $yy<$h Then
    If $erase Then
     If $layer=0 Then
      $pixels[$layer][$yy][$xx]=0
     Else
      $pixels[$layer][$yy][$xx]=-1
     EndIf
    Else
     $pixels[$layer][$yy][$xx]=$color
    EndIf
    _Cell($xx,$yy)
    If $mirror And ($xx<32 Or $xx>=48) Then
     $pixels[$layer][$yy][79-$xx]=$pixels[$layer][$yy][$xx]
     _Cell(79-$xx,$yy)
    EndIf
   EndIf
  Next
 Next
EndFunc
Func _Cell($cx,$cy)
 Local $idx=$pixels[0][$cy][$cx],$rgb=$background
 For $j=1 To $layers-1
  If $pixels[$j][$cy][$cx]>=0 Then $idx=$pixels[$j][$cy][$cx]
 Next
 If $rgb<0 Then $rgb=(Mod(Int($cx/8)+Int($cy/8),2)=1 ? 0xAAAAAA : 0xDDDDDD)
 If $idx>0 And $idx<16 Then $rgb=$palette[$idx]
 Local $ink=_GDIPlus_BrushCreateSolid(BitOR(0xFF000000,$rgb))
 _GDIPlus_GraphicsFillRect($gfx,$cx*$scale,$cy*$scale,$scale,$scale,$ink)
 _GDIPlus_BrushDispose($ink)
EndFunc
Func _CloseCanvas()
 _VRelease($canvas)
 _GDIPlus_GraphicsDispose($gfx)
 _GDIPlus_BitmapDispose($surface)
EndFunc
Func _Render()
 Local $bg=$background
 If $bg<0 Then $bg=0xDDDDDD
 _GDIPlus_GraphicsClear($gfx,BitOR(0xFF000000,$bg))
 If $background<0 Then
  Local $checkBrush=_GDIPlus_BrushCreateSolid(0xFFAAAAAA)
  For $cy=0 To $h-1 Step 8
   For $cx=0 To $w-1 Step 8
    If Mod(Int($cx/8)+Int($cy/8),2)=1 Then _GDIPlus_GraphicsFillRect($gfx,$cx*$scale,$cy*$scale,8*$scale,8*$scale,$checkBrush)
   Next
  Next
  _GDIPlus_BrushDispose($checkBrush)
 EndIf
 Local $brushes[16]
 For $i=0 To 15
  Local $c=$palette[$i]
  If $i=0 Then $c=0x2D7D46
  $brushes[$i]=_GDIPlus_BrushCreateSolid(BitOR(0xFF000000,$c))
 Next
 For $y=0 To $h-1
  For $x=0 To $w-1
   Local $idx=$pixels[0][$y][$x]
   For $l=1 To $layers-1
    If $pixels[$l][$y][$x]>=0 Then $idx=$pixels[$l][$y][$x]
   Next
   If $idx>0 And $idx<16 Then
    Local $startX=$x
    While $x+1<$w
     Local $adj=$pixels[0][$y][$x+1]
     For $l=1 To $layers-1
      If $pixels[$l][$y][$x+1]>=0 Then $adj=$pixels[$l][$y][$x+1]
     Next
     If $adj<>$idx Then ExitLoop
     $x+=1
    WEnd
    _GDIPlus_GraphicsFillRect($gfx,$startX*$scale,$y*$scale,($x+1-$startX)*$scale,$scale,$brushes[$idx])
   EndIf
  Next
 Next
 For $i=0 To 15
  _GDIPlus_BrushDispose($brushes[$i])
 Next
 _VPresent($canvas,$surface)
EndFunc
Func _WriteProject($f)
 If Not IniWrite($f,'projet','calques',$layers) Then Return False
 For $l=0 To 3
  IniDelete($f,'calque' & $l)
 Next
 For $l=0 To $layers-1
  For $y=0 To $h-1
   Local $row=''
   For $x=0 To $w-1
    Local $v=$pixels[$l][$y][$x]
    If $v<0 Then
     $row &= '.'
    Else
     $row &= Hex($v,1)
    EndIf
   Next
   If Not IniWrite($f,'calque' & $l,'y' & StringFormat('%03d',$y),$row) Then Return False
  Next
 Next
 Return True
EndFunc



#include "sauvegarde-projet.au3"

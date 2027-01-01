#include-once
#include <GDIPlus.au3>
#include <StaticConstants.au3>
#include <WinAPIGdi.au3>
; The static control owns the visible bitmap until the next swap. This also
; lets Windows restore a covered or minimised window without polling.
Func _VScreen($left, $top, $width, $height)
 Return GUICtrlCreateLabel("",$left,$top,$width,$height,BitOR($SS_BITMAP,$SS_NOTIFY))
EndFunc
Func _VPresent($id, $surface)
 Local $next=_GDIPlus_BitmapCreateHBITMAPFromBitmap($surface,0xFF000000)
 If Not $next Then Return False
 Local $prev=GUICtrlSendMsg($id,0x0172,0,$next)
 Local $shown=GUICtrlSendMsg($id,0x0173,0,0)
 If $prev And $prev<>$shown Then _WinAPI_DeleteObject($prev)
 If $next<>$shown Then _WinAPI_DeleteObject($next)
 Return $shown<>0
EndFunc
Func _VRelease($id)
 Local $prev=GUICtrlSendMsg($id,0x0172,0,0)
 If $prev Then _WinAPI_DeleteObject($prev)
EndFunc
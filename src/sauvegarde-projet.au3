#include-once
; Stage next to the destination so MoveFileExW renames on the same volume.
Func _Save($f)
 If $path='' Then Return False
 Local $tmp=$f & '.' & @AutoItPID & '.' & Random(100000,999999,1) & '.tmp'
 If Not FileCopy($path,$tmp,0) Then Return False
 If Not _WriteProject($tmp) Then
  FileDelete($tmp)
  Return False
 EndIf
 Local $rc=DllCall('kernel32.dll','bool','MoveFileExW','wstr',$tmp,'wstr',$f,'dword',9)
 If @error Or Not IsArray($rc) Then
  FileDelete($tmp)
  Return False
 EndIf
 If Not $rc[0] Then
  FileDelete($tmp)
  Return False
 EndIf
 $path=$f
 $dirty=False
 Return True
EndFunc

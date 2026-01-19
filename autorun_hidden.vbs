Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

' Obtenir le répertoire du script VBScript
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
batchFile = scriptDir & "\autorun.bat"

' Lancer le batch de manière cachée (0 = fenêtre cachée)
WshShell.Run chr(34) & batchFile & chr(34), 0, False

Set WshShell = Nothing
Set fso = Nothing


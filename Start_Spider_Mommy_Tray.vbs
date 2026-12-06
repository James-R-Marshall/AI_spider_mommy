Set WshShell = CreateObject("WScript.Shell")
repoDir = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
WshShell.CurrentDirectory = repoDir
WshShell.Run """" & repoDir & "\.venv\Scripts\pythonw.exe"" -m spider_mommy.cli tray", 0, False

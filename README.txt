MARKITDOWN ATTACHMENT BRIDGE

Goal:
Attach a normal local file to Claude Desktop -> Claude uses the attachment filename ->
markitdown.convert_to_markdown -> the bridge finds the original file on Windows ->
MarkItDown converts it.

INSTALL:
1. Keep Docker Desktop running.
2. Open PowerShell in this folder.
3. Run:
   Set-ExecutionPolicy -Scope Process Bypass
   .\install-bridge.ps1
4. Fully quit Claude Desktop (Task Manager if needed) and reopen it.
5. Upload the included Skill ZIP through Claude Customize -> Skills.

NOTES:
- The bridge mounts your Windows user profile read-only, but searches only common folders:
  Desktop, Downloads, Documents, Pictures, OneDrive, University/Study/School.
- C:\ClaudeFiles is also mounted read-only as /workdir.
- AppData, .git, node_modules, caches, and virtual environments are skipped.
- Files pasted only from clipboard with no filename cannot be resolved by filename.

# markitdown-attachment-bridge

A small MCP server that lets Claude Desktop convert files you attach to a chat with [MarkItDown](https://github.com/microsoft/markitdown). Claude passes only the attachment's filename; the bridge finds the original file on your Windows PC and returns it as Markdown.

## How it works

attached file -> Claude calls `markitdown.convert_to_markdown` with the filename -> `bridge_server.py` searches common folders for it -> MarkItDown converts it.

- Your user profile is mounted into the container **read-only** and only common folders are searched: Desktop, Downloads, Documents, Pictures, OneDrive, University/Study/School.
- `C:\ClaudeFiles` is also mounted read-only as `/workdir`.
- AppData, `.git`, `node_modules`, caches and virtual environments are skipped.
- Files pasted from the clipboard without a filename cannot be resolved.

## Requirements

- Windows with Docker Desktop running
- Claude Desktop
- A local Docker image named `markitdown-mcp:latest`. It is **not published** on Docker Hub or ghcr under that name, so build it yourself (next section).

## Build the base image first

`markitdown-mcp:latest` is built from the official Dockerfile in the Microsoft MarkItDown repository:

```powershell
git clone https://github.com/microsoft/markitdown.git
cd markitdown\packages\markitdown-mcp
docker build -t markitdown-mcp:latest .
```

Then return to this repository and run the install step below. `bridge_server.py` imports `mcp.server.mcpserver`, so it needs the MCP SDK that ships with the upstream `main` branch; if the import fails after a future upstream change, build from an older commit.

## Install

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install-bridge.ps1
```

The script builds the `markitdown-bridge` image, creates `C:\ClaudeFiles` and adds the server to `%APPDATA%\Claude\claude_desktop_config.json`. Then fully quit and reopen Claude Desktop, and add `auto-markitdown-bridge/skill.md` (zipped) under Customize -> Skills so Claude routes attachments through the bridge.

## License

MIT, see [LICENSE](LICENSE).
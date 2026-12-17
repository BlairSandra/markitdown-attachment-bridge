---
name: Auto MarkItDown Bridge
description: Automatically route attached local files through the MarkItDown MCP by filename before analyzing them.
---

# Auto MarkItDown Bridge

Use this workflow whenever the user attaches or refers to a supported local document or image.

## Primary behavior

For PDF, DOCX, PPTX, XLSX, XLS, HTML, CSV, JSON, XML, EPUB, ZIP, TXT, JPG, JPEG, PNG, WEBP, supported audio, and other MarkItDown-compatible local files:

1. Read the exact attachment filename shown in the conversation.
2. Call `markitdown.convert_to_markdown` immediately with ONLY that filename as the `uri` argument.
   Example: `lecture.pdf`
3. The local MarkItDown bridge will resolve that filename against the original file on the user's Windows PC.
4. Use the returned Markdown as the primary source for the user's task.
5. Do not use `pdftotext`, `python-pptx`, native PDF extraction, or other fallback parsing before trying MarkItDown.

## Important

Do NOT pass `/root/.claude/uploads/...` paths to MarkItDown. Those paths belong to Claude's isolated environment and are not visible to the local Docker server.

Do NOT ask the user to move the file to `C:\ClaudeFiles` unless filename lookup fails.

If the attached item has no filename because it was pasted from the clipboard as an inline image, MarkItDown may not be able to resolve the original local file. In that case, use native vision or ask the user to attach/save the image as a normal file if they specifically require MarkItDown.

## After conversion

Complete the user's actual request using the Markdown output. Do not dump all Markdown unless asked.

## Fallback

If MarkItDown fails to find or convert the file:
1. State briefly that the local original could not be resolved or converted.
2. Then use Claude's native file-reading/vision tools.
3. Never invent missing content.

import os
import urllib.parse
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from markitdown import MarkItDown, FileConversionException, UnsupportedFormatException
import requests

mcp = MCPServer("markitdown")

SEARCH_ROOT = Path(os.getenv("MARKITDOWN_SEARCH_ROOT", "/search"))
WORKDIR = Path(os.getenv("MARKITDOWN_WORKDIR", "/workdir"))

# Search only common user folders. AppData and other private/system folders are intentionally excluded.
COMMON_DIR_NAMES = {
    "desktop", "downloads", "documents", "pictures", "onedrive",
    "university", "study", "studies", "school"
}
SKIP_DIR_NAMES = {
    "appdata", ".git", ".cache", "node_modules", "__pycache__",
    ".venv", "venv", "temp", "tmp"
}

def _safe_resolve(path: Path) -> Path:
    try:
        return path.resolve(strict=False)
    except Exception:
        return path

def _is_under(path: Path, root: Path) -> bool:
    p = _safe_resolve(path)
    r = _safe_resolve(root)
    try:
        p.relative_to(r)
        return True
    except ValueError:
        return False

def _candidate_roots():
    roots = []
    if SEARCH_ROOT.exists():
        # Files directly in the user profile root
        roots.append(SEARCH_ROOT)
        try:
            for child in SEARCH_ROOT.iterdir():
                if not child.is_dir():
                    continue
                name = child.name.lower()
                if name in SKIP_DIR_NAMES:
                    continue
                if name in COMMON_DIR_NAMES or name.startswith("onedrive"):
                    roots.append(child)
        except OSError:
            pass
    return roots

def _find_by_filename(filename: str) -> Path:
    filename = Path(filename).name
    if not filename:
        raise ToolError("No filename was provided.")

    matches = []

    # Fast direct checks first.
    for root in _candidate_roots():
        direct = root / filename
        if direct.is_file():
            matches.append(direct)

    # Recursive search through common user folders.
    if not matches:
        for root in _candidate_roots():
            for current, dirs, files in os.walk(root):
                dirs[:] = [
                    d for d in dirs
                    if d.lower() not in SKIP_DIR_NAMES
                    and not d.startswith(".")
                ]
                if filename in files:
                    matches.append(Path(current) / filename)

    if not matches:
        raise ToolError(
            f'Could not find a local file named "{filename}" in Desktop, Downloads, '
            "Documents, Pictures, OneDrive, or other configured study folders. "
            "Keep the original file on this PC, or place it in C:\\ClaudeFiles."
        )

    # If duplicates exist, use the most recently modified file.
    matches.sort(key=lambda p: p.stat().st_mtime if p.exists() else 0, reverse=True)
    return matches[0]

def _normalize_input(value: str) -> str:
    value = value.strip()

    # Normal URI: pass through, but constrain local file URIs.
    parsed = urllib.parse.urlparse(value)
    if parsed.scheme in {"http", "https", "data"}:
        return value

    if parsed.scheme == "file":
        local_path = Path(urllib.parse.unquote(parsed.path))
        # Docker Linux paths are expected here.
        if not (_is_under(local_path, WORKDIR) or _is_under(local_path, SEARCH_ROOT)):
            raise ToolError("Local file URI is outside the allowed read-only folders.")
        return value

    # No URI scheme -> treat as the original attachment filename.
    found = _find_by_filename(value)
    return found.as_uri()

@mcp.tool()
async def convert_to_markdown(uri: str) -> str:
    """Convert an http:, https:, file:, data: URI, or an attached file name, to Markdown.

    If only a filename such as "lecture.pdf" is supplied, this bridge searches the
    locally mounted Windows user folders for the original file and converts it.
    """
    converter = MarkItDown(enable_plugins=True)
    normalized = _normalize_input(uri)

    try:
        result = converter.convert_uri(normalized).markdown
        return result
    except UnsupportedFormatException as exc:
        raise ToolError(str(exc)) from exc
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        raise ToolError(f"Fetching the resource failed with HTTP status {status}.") from exc
    except requests.exceptions.RequestException as exc:
        raise ToolError("Could not fetch the resource.") from exc
    except FileConversionException as exc:
        raise ToolError("File conversion failed.") from exc
    except OSError as exc:
        detail = os.strerror(exc.errno) if exc.errno else "the resource could not be read"
        raise ToolError(f"Could not read the resource: {detail}.") from exc
    except ValueError as exc:
        raise ToolError(str(exc)) from exc

if __name__ == "__main__":
    mcp.run()

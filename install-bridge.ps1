$ErrorActionPreference = "Stop"

Write-Host "Building MarkItDown attachment bridge..."
docker build -t markitdown-bridge:latest .

$claudeFiles = "C:\ClaudeFiles"
New-Item -ItemType Directory -Force -Path $claudeFiles | Out-Null

$configDir = Join-Path $env:APPDATA "Claude"
$configPath = Join-Path $configDir "claude_desktop_config.json"
New-Item -ItemType Directory -Force -Path $configDir | Out-Null

if (Test-Path $configPath) {
    $raw = Get-Content $configPath -Raw
    if ([string]::IsNullOrWhiteSpace($raw)) {
        $cfg = [pscustomobject]@{}
    } else {
        $cfg = $raw | ConvertFrom-Json
    }
} else {
    $cfg = [pscustomobject]@{}
}

if (-not ($cfg.PSObject.Properties.Name -contains "mcpServers")) {
    $cfg | Add-Member -NotePropertyName "mcpServers" -NotePropertyValue ([pscustomobject]@{})
}

$profileMount = ($env:USERPROFILE -replace "\\","/") + ":/search:ro"
$workMount = "C:/ClaudeFiles:/workdir:ro"

$server = [pscustomobject]@{
    command = "docker"
    args = @(
        "run",
        "--rm",
        "-i",
        "-v",
        $profileMount,
        "-v",
        $workMount,
        "-e",
        "MARKITDOWN_SEARCH_ROOT=/search",
        "-e",
        "MARKITDOWN_WORKDIR=/workdir",
        "markitdown-bridge:latest"
    )
}

if ($cfg.mcpServers.PSObject.Properties.Name -contains "markitdown") {
    $cfg.mcpServers.markitdown = $server
} else {
    $cfg.mcpServers | Add-Member -NotePropertyName "markitdown" -NotePropertyValue $server
}

$cfg | ConvertTo-Json -Depth 10 | Set-Content -Path $configPath -Encoding UTF8

Write-Host ""
Write-Host "Done."
Write-Host "Updated: $configPath"
Write-Host "Now fully quit Claude Desktop and open it again."

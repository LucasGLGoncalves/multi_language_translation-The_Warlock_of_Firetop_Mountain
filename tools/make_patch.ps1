# Creates the patch and the .bat of a language from the files written by build.py.
# usage: powershell -ExecutionPolicy Bypass -File make_patch.ps1 <original game folder> <build.py output folder> <language, e.g. fr>
param([Parameter(Mandatory=$true)][string]$Game, [Parameter(Mandatory=$true)][string]$Output, [Parameter(Mandatory=$true)][string]$Language)
$ErrorActionPreference = 'Stop'
$translator = Join-Path (Split-Path $PSScriptRoot -Parent) 'translator'
Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $translator 'engine/Delta.cs')))
$info = (ConvertFrom-Json ([IO.File]::ReadAllText((Join-Path $PSScriptRoot 'languages.json')))).$Language
if (-not $info) { throw "Language '$Language' is not listed in languages.json" }
$Game = (Resolve-Path -LiteralPath $Game).ProviderPath
$Output = (Resolve-Path -LiteralPath $Output).ProviderPath
$dest = Join-Path $translator "languages/$Language"
New-Item -ItemType Directory -Force $dest | Out-Null
$list = @()
Get-ChildItem -LiteralPath $Output -Recurse -File | Sort-Object FullName | ForEach-Object {
    $rel = $_.FullName.Substring($Output.Length + 1).Replace('\', '/')
    $orig = Join-Path $Game $rel
    $name = $_.Name + '.delta'
    [Delta]::Create($orig, $_.FullName, (Join-Path $dest $name))
    $list += [pscustomobject]@{
        file = $rel; patch = $name
        original = (Get-FileHash -LiteralPath $orig).Hash
        translated = (Get-FileHash -LiteralPath $_.FullName).Hash
    }
    Write-Host $rel
}
# The release being replaced stays known to the installer, so that people who have it can update
$manifest = Join-Path $dest 'manifest.json'
$previous = Join-Path $translator 'engine/previous_versions.json'
$versions = @()
if (Test-Path -LiteralPath $previous) { foreach ($v in (ConvertFrom-Json ([IO.File]::ReadAllText($previous)))) { $versions += $v } }
if (Test-Path -LiteralPath $manifest) {
    $current = @{}; foreach ($i in $list) { $current[$i.file + '|' + $i.translated] = $true; $current[$i.file + '|' + $i.original] = $true }
    foreach ($i in (ConvertFrom-Json ([IO.File]::ReadAllText($manifest)))) {
        $v = $i.file + '|' + $i.translated
        if (-not $current.ContainsKey($v)) { $versions += $v }
    }
}
[IO.File]::WriteAllText($previous, (ConvertTo-Json @($versions | Sort-Object -Unique)))
[IO.File]::WriteAllText($manifest, (ConvertTo-Json $list))
$bat = "@echo off`r`ntitle $($info.name)`r`npowershell -NoProfile -ExecutionPolicy Bypass -File `"%~dp0engine\install.ps1`" -Language $Language`r`npause`r`n"
[IO.File]::WriteAllText((Join-Path $translator "$($info.bat).bat"), $bat)

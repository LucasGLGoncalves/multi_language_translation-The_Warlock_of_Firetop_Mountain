# Switches the language of the game. Use the .bat files in the translator folder.
param([string]$Language, [string]$Game, [switch]$Restore)
$ErrorActionPreference = 'Stop'
$exe = 'The Warlock of Firetop Mountain.exe'
$root = Split-Path $PSScriptRoot -Parent

function Stop-Install($m) { Write-Host ''; Write-Host "ERROR: $m" -ForegroundColor Red; exit 1 }
function Get-Sha($p) { if (Test-Path -LiteralPath $p) { (Get-FileHash -LiteralPath $p).Hash } else { '' } }
function Read-Json($p) { ConvertFrom-Json ([IO.File]::ReadAllText($p)) }

try {
    if (-not $Game) { $Game = Split-Path $root -Parent }
    if (-not (Test-Path -LiteralPath (Join-Path $Game $exe))) {
        Stop-Install "put the 'translator' folder inside the game folder, next to '$exe'."
    }
    $Game = (Resolve-Path -LiteralPath $Game).ProviderPath
    if (Get-Process -Name 'The Warlock of Firetop Mountain' -ErrorAction SilentlyContinue) { Stop-Install 'close the game first.' }

    # Everything the packages know: the original hash of each file and the translated hashes
    $originals = @{}; $known = @{}; $items = @()
    foreach ($m in Get-ChildItem -LiteralPath (Join-Path $root 'languages') -Recurse -Filter 'manifest.json') {
        foreach ($i in (Read-Json $m.FullName)) {
            $originals[$i.file] = $i.original
            $known[$i.file + '|' + $i.translated] = $true
        }
    }
    # Older releases, so that an already translated game can be updated
    $previous = Join-Path $PSScriptRoot 'previous_versions.json'
    if (Test-Path -LiteralPath $previous) { foreach ($v in (Read-Json $previous)) { $known[$v] = $true } }

    if (-not $Restore) {
        $package = Join-Path $root "languages/$Language"
        if (-not (Test-Path -LiteralPath (Join-Path $package 'manifest.json'))) { Stop-Install "language not found: $Language" }
        foreach ($i in (Read-Json (Join-Path $package 'manifest.json'))) { $items += $i }
    }
    $target = @{}; foreach ($i in $items) { $target[$i.file] = $i }

    # 1. Find the original of each file (in the game or in a backup). Nothing is changed here.
    # The last folders are backups made by the Portuguese-only version of this project.
    $backup = Join-Path $root 'originals'
    $places = @($backup, (Join-Path $Game 'tradutor/originais'), (Join-Path $Game 'backup_traducao_ptbr'), (Join-Path $Game 'traducao_ptbr/backup_originais'))
    $source = @{}; $todo = @()
    foreach ($f in ($originals.Keys | Sort-Object)) {
        $path = Join-Path $Game $f
        $h = Get-Sha $path
        $want = $originals[$f]; if ($target.ContainsKey($f)) { $want = $target[$f].translated }
        if (-not $h) { Stop-Install "$f is missing. Run the game once from Steam, close it and try again." }
        if ($h -eq $originals[$f]) { $source[$f] = $path }
        elseif (-not $known.ContainsKey($f + '|' + $h)) {
            Stop-Install "$f is from another game version or was modified. Nothing was changed."
        }
        if ($h -ne $want) { $todo += $f }
        if (-not $source.ContainsKey($f)) {
            foreach ($l in $places) {
                $c = Join-Path $l $f
                if ((Get-Sha $c) -eq $originals[$f]) { $source[$f] = $c; break }
            }
        }
        if (-not $source.ContainsKey($f) -and $h -ne $want) {
            Stop-Install "no backup of $f was found. In Steam, use 'Verify integrity of game files' and try again."
        }
    }
    if (-not $todo) { Write-Host 'The game is already in this language.' -ForegroundColor Green; exit 0 }

    # 2. Back up the originals and build the new files in a temporary folder
    Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $PSScriptRoot 'Delta.cs')))
    $tmp = Join-Path $root 'temp'
    New-Item -ItemType Directory -Force $tmp | Out-Null
    $new = @{}; $n = 0
    foreach ($f in $todo) {
        $n++; Write-Host "[$n/$($todo.Count)] $f"
        $b = Join-Path $backup $f
        if ((Get-Sha $b) -ne $originals[$f]) {
            New-Item -ItemType Directory -Force (Split-Path $b -Parent) | Out-Null
            Copy-Item -LiteralPath $source[$f] $b -Force
            if ((Get-Sha $b) -ne $originals[$f]) { Stop-Install 'the backup failed. Nothing was changed.' }
        }
        if ($target.ContainsKey($f)) {
            $i = $target[$f]; $new[$f] = Join-Path $tmp "$n.tmp"
            [Delta]::Apply($b, (Join-Path $package $i.patch), $new[$f])
            if ((Get-Sha $new[$f]) -ne $i.translated) { Stop-Install "could not build $f. Nothing was changed." }
        } else { $new[$f] = $b }
    }

    # 3. Install
    foreach ($f in $todo) { Copy-Item -LiteralPath $new[$f] (Join-Path $Game $f) -Force }
    Remove-Item -LiteralPath $tmp -Recurse -Force
    Write-Host 'Done! Start the game from Steam.' -ForegroundColor Green
    exit 0
} catch {
    Stop-Install $_.Exception.Message
}

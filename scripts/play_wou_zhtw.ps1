<#
.SYNOPSIS
    Worlds of Ultima zh-TW High-Res Launcher (0-byte modification to GOG originals)

.DESCRIPTION
    Verifies GOG EXE SHA-256, launches The Savage Empire (SE) or Martian Dreams (MD)
    in an isolated player working copy (local\play\{se,md}), and supports:
      -Mode zh|en       (Traditional Chinese high-res vs pure English fallback)
      -Scale 2x|4x      (640x400 vs 1280x800 native high-res font rendering)
      -HudLabels:$false (Disable optional HUD lever/icon Chinese labels)
      -DirectGame       (Skip official title menu SAVAGE.EXE/MARTIAN.EXE, boot GAME.EXE)
      -BackupSaves      (Create timestamped SAVEGAME backup before launch)

.EXAMPLE
    .\scripts\play_wou_zhtw.ps1 -Game se
    .\scripts\play_wou_zhtw.ps1 -Game md -Scale 4x
    .\scripts\play_wou_zhtw.ps1 -Game md -Mode en
    .\scripts\play_wou_zhtw.ps1 -Game se -DirectGame
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("se", "md")]
    [string]$Game,

    [ValidateSet("zh", "en")]
    [string]$Mode = "zh",

    [ValidateSet("2x", "4x")]
    [string]$Scale = "2x",

    [bool]$HudLabels = $true,

    [switch]$DirectGame,

    [switch]$BackupSaves,

    [string]$GameDir = "",

    [string]$FontPath = "",

    [string]$DosboxExe = "",

    [string]$WorkDir = ""
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

# Known GOG EXE SHA-256 allowlist (Route A: 0 bytes modified)
$KnownHashes = @{
    se = @{
        subdir        = "SAVAGE"
        game_exe      = "GAME.EXE"
        game_sha256   = "19d1b76efdd14b70122d99b74243e37456602a34f8123644a37c2f0ef0ff2122"
        launch_exe    = "SAVAGE.EXE"
        launch_sha256 = "764e75a02eb904b5a954706e6fb02c61f29d7f248e8f6dfcc6cbce3be3d5a90e"
        title         = "The Savage Empire (SE)"
    }
    md = @{
        subdir        = "MARTIAN"
        game_exe      = "GAME.EXE"
        game_sha256   = "c96758de1fb64ed223ca818762c82039d9420adca1a9d6a06a95ee9c515df8f3"
        launch_exe    = "MARTIAN.EXE"
        launch_sha256 = "15e781a05d2db61cfc72e6ae5c8d84e16767efd6c0300b2bded69d444828c38c"
        title         = "Martian Dreams (MD)"
    }
}

$Info = $KnownHashes[$Game]

# 1. Load optional config/local.json
$LocalCfg = $null
$LocalCfgPath = Join-Path $Root "config\local.json"
if (Test-Path $LocalCfgPath) {
    try {
        $LocalCfg = Get-Content -Raw -Encoding UTF8 $LocalCfgPath | ConvertFrom-Json
    } catch {
        Write-Warning "Failed to parse config/local.json: $($_.Exception.Message)"
    }
}

# 2. Resolve GOG game directory
if ([string]::IsNullOrWhiteSpace($GameDir)) {
    if ($LocalCfg) {
        $prop = if ($Game -eq "se") { "gog_se_dir" } else { "gog_md_dir" }
        if ($LocalCfg.PSObject.Properties[$prop]) {
            $GameDir = [string]$LocalCfg.$prop
        }
    }
}
if ([string]::IsNullOrWhiteSpace($GameDir)) {
    $DefaultGog = if ($Game -eq "se") {
        "C:\GOG Games\The Savage Empire"
    } else {
        "C:\GOG Games\Martian Dreams"
    }
    if (Test-Path $DefaultGog) { $GameDir = $DefaultGog }
}
if ([string]::IsNullOrWhiteSpace($GameDir) -or !(Test-Path $GameDir)) {
    Write-Host "[ERROR] GOG directory not found for $($Info.title)." -ForegroundColor Red
    Write-Host "Copy config\local.example.json to config\local.json and set gog_${Game}_dir, or pass -GameDir."
    exit 2
}

# 3. Resolve patched DOSBox-X executable
if ([string]::IsNullOrWhiteSpace($DosboxExe)) {
    $Candidates = @(
        (Join-Path $Root "dosbox-x\dosbox-x.exe"),
        (Join-Path $Root "build\dosbox-x-wou\bin\x64\Release\dosbox-x.exe")
    )
    foreach ($c in $Candidates) {
        if (Test-Path $c) { $DosboxExe = $c; break }
    }
}
if ([string]::IsNullOrWhiteSpace($DosboxExe) -or !(Test-Path $DosboxExe)) {
    Write-Host "[ERROR] Patched dosbox-x.exe not found." -ForegroundColor Red
    Write-Host "Check dosbox-x\dosbox-x.exe or build\dosbox-x-wou\bin\x64\Release\dosbox-x.exe, or pass -DosboxExe."
    exit 3
}

# 4. Resolve Traditional Chinese font
if ($Mode -eq "zh") {
    if ([string]::IsNullOrWhiteSpace($FontPath)) {
        if ($LocalCfg -and $LocalCfg.PSObject.Properties["font_path"]) {
            $FontPath = [string]$LocalCfg.font_path
        }
    }
    if ([string]::IsNullOrWhiteSpace($FontPath) -or !(Test-Path $FontPath)) {
        $BundledFont = Join-Path $Root "fonts\jf-openhuninn-2.1.ttf"
        if (Test-Path $BundledFont) { $FontPath = $BundledFont }
    }
    if ([string]::IsNullOrWhiteSpace($FontPath) -or !(Test-Path $FontPath)) {
        Write-Host "[ERROR] Traditional Chinese font not found (recommended: jf-openhuninn-2.1.ttf)." -ForegroundColor Red
        Write-Host "Set font_path in config\local.json or place jf-openhuninn-2.1.ttf in fonts\."
        exit 4
    }
}

# 5. Prepare isolated player working copy (separate from automated test local\work-copy; NEVER touches GOG dir)
if ([string]::IsNullOrWhiteSpace($WorkDir)) {
    $WorkDir = Join-Path $Root "local\play\$Game"
}
$WorkSub = Join-Path $WorkDir $Info.subdir
$SrcSub  = Join-Path $GameDir $Info.subdir
if (!(Test-Path $SrcSub)) {
    Write-Host "[ERROR] Missing $($Info.subdir) subfolder in GOG dir: $SrcSub" -ForegroundColor Red
    exit 2
}
if (!(Test-Path $WorkSub)) {
    Write-Host "[INIT] Creating clean isolated player copy (original GOG dir untouched): $WorkDir" -ForegroundColor Cyan
    New-Item -ItemType Directory -Force -Path $WorkDir | Out-Null
    Copy-Item -Path $SrcSub -Destination $WorkSub -Recurse -Force
}

# 6. Verify EXE SHA-256 (Version Guard) - default boots official title menu (SAVAGE.EXE / MARTIAN.EXE)
$ExeName = if ($DirectGame) { $Info.game_exe } else { $Info.launch_exe }
$ExpectedSha = if ($DirectGame) { $Info.game_sha256 } else { $Info.launch_sha256 }
$TargetExePath = Join-Path $WorkSub $ExeName
if (!(Test-Path $TargetExePath)) {
    Write-Host "[ERROR] Missing executable in working copy: $TargetExePath" -ForegroundColor Red
    exit 5
}
$ActualSha = (Get-FileHash -Algorithm SHA256 -Path $TargetExePath).Hash.ToLowerInvariant()
if ($ActualSha -ne $ExpectedSha) {
    Write-Host "[REJECT] Unsupported or modified $ExeName (SHA-256 mismatch):" -ForegroundColor Yellow
    Write-Host "  Expected: $ExpectedSha"
    Write-Host "  Actual  : $ActualSha"
    Write-Host "Refusing to hook unknown binary. Pass -Mode en to launch unmodified English mode."
    if ($Mode -eq "zh") { exit 6 }
}

# 7. Optional timestamped SAVEGAME backup
$SaveDir = Join-Path $WorkSub "SAVEGAME"
if ($BackupSaves -and (Test-Path $SaveDir)) {
    $Stamp = Get-Date -Format "yyyyMMdd_HHmmss"
    $BackupDest = Join-Path $WorkDir "SAVEGAME_BACKUP_$Stamp"
    Copy-Item -Path $SaveDir -Destination $BackupDest -Recurse -Force
    Write-Host "[BACKUP] Saved backup to: $BackupDest" -ForegroundColor Green
}

# 8. Generate clean per-session DOSBox-X config
$WinRes = if ($Scale -eq "4x") { "1280x800" } else { "640x400" }
$Scaler = if ($Scale -eq "4x") { "normal4x" } else { "normal2x" }
$ConfPath = Join-Path $WorkDir "play_${Game}_${Mode}_${Scale}.conf"
$LogDir = Join-Path $Root "local\logs"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$WouLogPath = Join-Path $LogDir "wou_zh_${Game}.log"

$ConfContent = @"
[sdl]
output=surface
windowresolution=$WinRes
autolock=false

[dosbox]
machine=svga_s3
memsize=16

[render]
aspect=false
scaler=$Scaler

[cpu]
core=normal
cycles=6000

[mixer]
nosound=false

[autoexec]
mount c "$WorkDir"
c:
cd \$($Info.subdir)
$ExeName
"@
Set-Content -Path $ConfPath -Value $ConfContent -Encoding ASCII

# 9. Configure WOU_ZH environment variables and launch
$PackSe = Join-Path $Root "translations\se\wou_zhtw.woupack"
$PackMd = Join-Path $Root "translations\md\wou_zhtw.woupack"

$env:WOU_ZH_ENABLED     = if ($Mode -eq "zh") { "1" } else { "0" }
$env:WOU_ZH_FONT        = $FontPath
$env:WOU_ZH_PACK_SE     = $PackSe
$env:WOU_ZH_PACK_MD     = $PackMd
$env:WOU_ZH_HUD_LABELS  = if ($HudLabels) { "1" } else { "0" }
$env:WOU_ZH_LOG         = $WouLogPath
$env:WOU_ZH_RAW_CAPTURE = "0"

$ModeLabel = if ($Mode -eq "zh") { "zh-TW High-Res ($Scale, HudLabels=$HudLabels)" } else { "Original English Mode" }
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " Launching $($Info.title) -- $ModeLabel" -ForegroundColor Cyan
Write-Host " Executable: $ExeName (SHA-256 verified)" -ForegroundColor Cyan
Write-Host " Tips: Click red keywords, press F5-F9 quick bar, or type zh-TW IME" -ForegroundColor Gray
Write-Host "============================================================" -ForegroundColor Cyan

& $DosboxExe -conf $ConfPath
exit $LASTEXITCODE

<#
.SYNOPSIS
    Worlds of Ultima zh-TW High-Res Launcher (0-byte modification to GOG originals)

.DESCRIPTION
    Verifies GOG EXE SHA-256, launches The Savage Empire (SE) or Martian Dreams (MD)
    in an isolated player working copy (local\play\{se,md}), and reads optional user
    preferences from config\user_settings.json (for future Settings UI integration).

    Supported options:
      -Mode zh|en            (Traditional Chinese high-res vs pure English fallback)
      -Scale 2x|3x|4x|5x     (Default: 4x = 1280x800 native 28px CJK; 2x=640x400, 3x=960x600, 5x=1600x1000)
      -Width / -Height       (Optional explicit window size, overrides -Scale windowresolution)
      -Fullscreen            (Launch in fullscreen mode)
      -HudLabels:$false      (Disable optional HUD lever/icon/menu Chinese labels)
      -DisableIme:$false     (Keep Windows Chinese IME active on start; default disables IME for hotkeys)
      -ControlScheme u7|classic (Default: u7 = Ultima VII mouse controls; classic = original 1990 mouse)
      -DirectGame            (Skip official title menu SAVAGE.EXE/MARTIAN.EXE, boot GAME.EXE)
      -BackupSaves           (Create timestamped SAVEGAME backup before launch)

.EXAMPLE
    .\scripts\play_wou_zhtw.ps1 -Game se
    .\scripts\play_wou_zhtw.ps1 -Game md -Scale 3x
    .\scripts\play_wou_zhtw.ps1 -Game se -Fullscreen
    .\scripts\play_wou_zhtw.ps1 -Game md -Mode en
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("se", "md")]
    [string]$Game,

    [ValidateSet("zh", "en")]
    [string]$Mode = "zh",

    [ValidateSet("", "2x", "3x", "4x", "5x")]
    [string]$Scale = "",

    [int]$Width = 0,

    [int]$Height = 0,

    [switch]$Fullscreen,

    [bool]$HudLabels = $true,

    [bool]$DisableIme = $true,

    [ValidateSet("", "u7", "classic")]
    [string]$ControlScheme = "",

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

# 1. Load optional config/local.json and config/user_settings.json
$LocalCfg = $null
$LocalCfgPath = Join-Path $Root "config\local.json"
if (Test-Path $LocalCfgPath) {
    try {
        $LocalCfg = Get-Content -Raw -Encoding UTF8 $LocalCfgPath | ConvertFrom-Json
    } catch {
        Write-Warning "Failed to parse config/local.json: $($_.Exception.Message)"
    }
}

$UserCfg = $null
$UserCfgPath = Join-Path $Root "config\user_settings.json"
if (Test-Path $UserCfgPath) {
    try {
        $UserCfg = Get-Content -Raw -Encoding UTF8 $UserCfgPath | ConvertFrom-Json
    } catch {
        Write-Warning "Failed to parse config/user_settings.json: $($_.Exception.Message)"
    }
}

# Apply user_settings.json defaults (explicit CLI parameters always win)
if ([string]::IsNullOrWhiteSpace($Scale)) {
    if ($UserCfg -and $UserCfg.PSObject.Properties["scale"] -and ![string]::IsNullOrWhiteSpace([string]$UserCfg.scale)) {
        $Scale = [string]$UserCfg.scale
    } else {
        $Scale = "4x"
    }
}
if ($Width -le 0 -and $UserCfg -and $UserCfg.PSObject.Properties["window_width"]) {
    $Width = [int]$UserCfg.window_width
}
if ($Height -le 0 -and $UserCfg -and $UserCfg.PSObject.Properties["window_height"]) {
    $Height = [int]$UserCfg.window_height
}
$UseFullscreen = [bool]$Fullscreen
if (!$PSBoundParameters.ContainsKey("Fullscreen") -and $UserCfg -and $UserCfg.PSObject.Properties["fullscreen"]) {
    $UseFullscreen = [bool]$UserCfg.fullscreen
}
if (!$PSBoundParameters.ContainsKey("HudLabels") -and $UserCfg -and $UserCfg.PSObject.Properties["hud_labels"]) {
    $HudLabels = [bool]$UserCfg.hud_labels
}
if (!$PSBoundParameters.ContainsKey("DisableIme") -and $UserCfg -and $UserCfg.PSObject.Properties["disable_ime_on_start"]) {
    $DisableIme = [bool]$UserCfg.disable_ime_on_start
}
if ([string]::IsNullOrWhiteSpace($ControlScheme)) {
    if ($UserCfg -and $UserCfg.PSObject.Properties["control_scheme"] -and ![string]::IsNullOrWhiteSpace([string]$UserCfg.control_scheme)) {
        $ControlScheme = ([string]$UserCfg.control_scheme).ToLowerInvariant()
    } else {
        $ControlScheme = "u7"
    }
}
if ($ControlScheme -ne "u7" -and $ControlScheme -ne "classic") {
    $ControlScheme = "u7"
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

# 8. Resolve window resolution, scaler & output backend
# Note: DOSBox-X VGA Mode 13h is already double-scanned to 640x400, so:
#   normal2x        -> 640x400  (2x native, 14px CJK)
#   normal2x forced -> 1280x800 (4x native, 28px CJK!)
# For 3x/5x/custom/fullscreen, render native 1280x800 (normal2x forced) + OpenGL window scaling.
switch ($Scale) {
    "2x" { $DefW = 640;  $DefH = 400;  $Scaler = "normal2x";        $OutBackend = "surface" }
    "3x" { $DefW = 960;  $DefH = 600;  $Scaler = "normal2x forced"; $OutBackend = "opengl"  }
    "5x" { $DefW = 1600; $DefH = 1000; $Scaler = "normal2x forced"; $OutBackend = "opengl"  }
    default { $DefW = 1280; $DefH = 800; $Scaler = "normal2x forced"; $OutBackend = "surface" }
}
$FinalW = if ($Width -gt 0)  { $Width }  else { $DefW }
$FinalH = if ($Height -gt 0) { $Height } else { $DefH }
if ($UseFullscreen -or ($FinalW -ne $DefW) -or ($FinalH -ne $DefH)) {
    $OutBackend = "opengl"
    if ($FinalW -ge 960) { $Scaler = "normal2x forced" }
}
$WinRes = if ($OutBackend -eq "surface") { "original" } else { "${FinalW}x${FinalH}" }
$DispRes = "${FinalW}x${FinalH}"
$FsStr  = if ($UseFullscreen) { "true" } else { "false" }
$ImeStr = if ($DisableIme) { "false" } else { "true" }

$ConfPath = Join-Path $WorkDir "play_${Game}_${Mode}_${Scale}.conf"
$LogDir = Join-Path $Root "local\logs"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$WouLogPath = Join-Path $LogDir "wou_zh_${Game}.log"

$ConfContent = @"
[sdl]
output=$OutBackend
fullscreen=$FsStr
fullresolution=desktop
windowresolution=$WinRes
autolock=false

[dosbox]
machine=svga_s3
memsize=16
ime=$ImeStr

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
$env:WOU_ZH_HUD_LABELS     = if ($HudLabels) { "1" } else { "0" }
$env:WOU_ZH_DISABLE_IME    = if ($DisableIme) { "1" } else { "0" }
$env:WOU_ZH_CONTROL_SCHEME = $ControlScheme
$env:WOU_ZH_LOG            = $WouLogPath
$env:WOU_ZH_RAW_CAPTURE    = "0"

$ModeLabel = if ($Mode -eq "zh") { "zh-TW High-Res ($DispRes, scaler=$Scaler, FS=$FsStr, Controls=$ControlScheme, HudLabels=$HudLabels, DisableIME=$DisableIme)" } else { "Original English Mode ($DispRes)" }
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " Launching $($Info.title) -- $ModeLabel" -ForegroundColor Cyan
Write-Host " Executable: $ExeName (SHA-256 verified)" -ForegroundColor Cyan
if ($ControlScheme -eq "u7") {
    Write-Host " Controls (U7): RMB=Move/Cancel, LMB=Look, DblClick=Talk/Use/Equip, Drag=Move/Get/Drop" -ForegroundColor Gray
}
Write-Host " Tips: Click red keywords, wheel to scroll history, F5-F9 quick bar" -ForegroundColor Gray
Write-Host "============================================================" -ForegroundColor Cyan

$Proc = Start-Process -FilePath $DosboxExe -ArgumentList @("-conf", "`"$ConfPath`"") -Wait -PassThru
$ExitCode = if ($null -ne $Proc -and $null -ne $Proc.ExitCode) { [int]$Proc.ExitCode } else { 0 }
exit $ExitCode

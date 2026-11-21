<#
.SYNOPSIS
    Worlds of Ultima 繁體中文高解析版 一鍵啟動器（不修改 GOG 原版檔案）

.DESCRIPTION
    自動驗證 GOG 原版 EXE SHA-256，於隔離工作副本啟動 The Savage Empire (SE) 或
    Martian Dreams (MD) 繁體中文高解析版，並支援原版英文回退模式 (-Mode en)、
    4x 超高解析度 (-Scale 4x)、選用 HUD 圖像標籤開關 (-HudLabels:$false) 與存檔自動備份。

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
        subdir       = "SAVAGE"
        game_exe     = "GAME.EXE"
        game_sha256  = "19d1b76efdd14b70122d99b74243e37456602a34f8123644a37c2f0ef0ff2122"
        launch_exe   = "SAVAGE.EXE"
        launch_sha256= "764e75a02eb904b5a954706e6fb02c61f29d7f248e8f6dfcc6cbce3be3d5a90e"
        title        = "The Savage Empire (SE)"
    }
    md = @{
        subdir       = "MARTIAN"
        game_exe     = "GAME.EXE"
        game_sha256  = "c96758de1fb64ed223ca818762c82039d9420adca1a9d6a06a95ee9c515df8f3"
        launch_exe   = "MARTIAN.EXE"
        launch_sha256= "15e781a05d2db61cfc72e6ae5c8d84e16767efd6c0300b2bded69d444828c38c"
        title        = "Martian Dreams (MD)"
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
        Write-Warning "無法解析 config/local.json：$($_.Exception.Message)"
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
    Write-Host "[錯誤] 找不到 $($Info.title) 的原版 GOG 遊戲目錄。" -ForegroundColor Red
    Write-Host "請複製 config\local.example.json 為 config\local.json 並填入 gog_${Game}_dir，或使用 -GameDir 參數指定路徑。"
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
    Write-Host "[錯誤] 找不到已套用繁中補丁的 dosbox-x.exe。" -ForegroundColor Red
    Write-Host "請確認 dosbox-x\dosbox-x.exe 或 build\dosbox-x-wou\bin\x64\Release\dosbox-x.exe 存在，或使用 -DosboxExe 指定。"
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
        Write-Host "[錯誤] 找不到繁體中文字型（建議 jf-openhuninn-2.1.ttf）。" -ForegroundColor Red
        Write-Host "請下載 jf open 粉圓 2.1（SIL OFL 1.1）並設定 config\local.json 的 font_path，或放到 fonts\jf-openhuninn-2.1.ttf。"
        exit 4
    }
}

# 5. Prepare isolated player working copy (separate from automated test local\work-copy, NEVER modifies GOG)
if ([string]::IsNullOrWhiteSpace($WorkDir)) {
    $WorkDir = Join-Path $Root "local\play\$Game"
}
$WorkSub = Join-Path $WorkDir $Info.subdir
$SrcSub  = Join-Path $GameDir $Info.subdir
if (!(Test-Path $SrcSub)) {
    Write-Host "[錯誤] 遊戲目錄缺少 $($Info.subdir) 子資料夾：$SrcSub" -ForegroundColor Red
    exit 2
}
if (!(Test-Path $WorkSub)) {
    Write-Host "[初始化] 正在建立乾淨的玩家專屬遊戲副本（原版 GOG 目錄絕不會被更動）：$WorkDir" -ForegroundColor Cyan
    New-Item -ItemType Directory -Force -Path $WorkDir | Out-Null
    Copy-Item -Path $SrcSub -Destination $WorkSub -Recurse -Force
}

# 6. Verify EXE SHA-256 (Version Guard) — default boots official title menu (SAVAGE.EXE / MARTIAN.EXE)
$ExeName = if ($DirectGame) { $Info.game_exe } else { $Info.launch_exe }
$ExpectedSha = if ($DirectGame) { $Info.game_sha256 } else { $Info.launch_sha256 }
$TargetExePath = Join-Path $WorkSub $ExeName
if (!(Test-Path $TargetExePath)) {
    Write-Host "[錯誤] 工作副本缺少執行檔：$TargetExePath" -ForegroundColor Red
    exit 5
}
$ActualSha = (Get-FileHash -Algorithm SHA256 -Path $TargetExePath).Hash.ToLowerInvariant()
if ($ActualSha -ne $ExpectedSha) {
    Write-Host "[安全拒絕] 偵測到未支援或已修改的 $ExeName（SHA-256 不符）：" -ForegroundColor Yellow
    Write-Host "  預期：$ExpectedSha"
    Write-Host "  實際：$ActualSha"
    Write-Host "為避免破壞遊戲或存檔，繁中掛鉤將不會啟用。若要改以原版英文啟動，請加上 -Mode en。"
    if ($Mode -eq "zh") { exit 6 }
}

# 7. Optional timestamped SAVEGAME backup
$SaveDir = Join-Path $WorkSub "SAVEGAME"
if ($BackupSaves -and (Test-Path $SaveDir)) {
    $Stamp = Get-Date -Format "yyyyMMdd_HHmmss"
    $BackupDest = Join-Path $WorkDir "SAVEGAME_BACKUP_$Stamp"
    Copy-Item -Path $SaveDir -Destination $BackupDest -Recurse -Force
    Write-Host "[備份] 已備份存檔至：$BackupDest" -ForegroundColor Green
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

$ModeLabel = if ($Mode -eq "zh") { "繁體中文高解析 ($Scale, HUD標籤=$($HudLabels))" } else { "原版英文回退模式" }
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " 啟動 $($Info.title) — $ModeLabel" -ForegroundColor Cyan
Write-Host " 執行檔：$ExeName (SHA-256 驗證通過)" -ForegroundColor Cyan
Write-Host " 操作提示：對話中可點紅字關鍵詞、按 F5-F9 快捷詞，或直接打中文輸入法" -ForegroundColor Gray
Write-Host "============================================================" -ForegroundColor Cyan

& $DosboxExe -conf $ConfPath
exit $LASTEXITCODE

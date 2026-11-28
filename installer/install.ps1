param([string]$GamePath, [switch]$NoPause)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

function Find-GamePath {
    $candidates = @()
    $steamReg = Get-ItemProperty "HKCU:\Software\Valve\Steam" -ErrorAction SilentlyContinue
    if ($steamReg -and $steamReg.SteamPath) {
        $steam = $steamReg.SteamPath
        $candidates += (Join-Path $steam "steamapps\common\Twilight Struggle")
        $vdf = Join-Path $steam "steamapps\libraryfolders.vdf"
        if (Test-Path $vdf) {
            foreach ($m in [regex]::Matches((Get-Content $vdf -Raw), '"path"\s+"([^"]+)"')) {
                $p = $m.Groups[1].Value -replace '\\\\', '\'
                $candidates += (Join-Path $p "steamapps\common\Twilight Struggle")
            }
        }
    }
    $candidates += "C:\Program Files (x86)\Steam\steamapps\common\Twilight Struggle"
    $candidates += "C:\Program Files\Steam\steamapps\common\Twilight Struggle"
    foreach ($c in $candidates) {
        if (Test-Path (Join-Path $c "TwilightStruggle.exe")) { return $c }
    }
    return $null
}

Write-Host "=== 冷战热斗 汉化补丁 安装程序 ===" -ForegroundColor Cyan
if (-not $GamePath) { $GamePath = Find-GamePath }
if (-not $GamePath) {
    Write-Host "未能自动找到游戏目录。" -ForegroundColor Yellow
    $GamePath = Read-Host "请粘贴游戏安装目录（包含 TwilightStruggle.exe 的文件夹）"
    $GamePath = $GamePath.Trim('"').Trim()
}
$exe = Join-Path $GamePath "TwilightStruggle.exe"
if (-not (Test-Path $exe)) {
    Write-Host "错误：在以下目录未找到 TwilightStruggle.exe：" -ForegroundColor Red
    Write-Host "  $GamePath"
    if (-not $NoPause) { Read-Host "按回车退出" }
    exit 1
}
Write-Host "游戏目录：$GamePath"

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$backup = Join-Path $GamePath "TwilightCN_backup_$stamp"
$hasBackup = $false

function Backup-Path([string]$name) {
    $src = Join-Path $GamePath $name
    if (Test-Path $src) {
        if (-not (Test-Path $backup)) { New-Item -ItemType Directory -Path $backup | Out-Null }
        Move-Item $src (Join-Path $backup $name) -Force
        $script:hasBackup = $true
    }
}

try {
    # 如果已有 BepInEx / dotnet / doorstop，先整体备份，卸载时可还原
    if (Test-Path (Join-Path $GamePath "BepInEx")) {
        $marker = Join-Path $GamePath "TwilightCN_installed.txt"
        if (Test-Path $marker) {
            Write-Host "检测到已安装本汉化，先移除旧版本..." -ForegroundColor Yellow
            & (Join-Path $here "uninstall.ps1") -GamePath $GamePath -Quiet
        } else {
            Write-Host "检测到已有 BepInEx，正在备份..." -ForegroundColor Yellow
            Backup-Path "BepInEx"
            Backup-Path "dotnet"
            Backup-Path "winhttp.dll"
            Backup-Path "doorstop_config.ini"
            Backup-Path ".doorstop_version"
            Backup-Path "changelog.txt"
        }
    }

    Write-Host "正在复制文件（约 50 MB，请稍候）..."
    Copy-Item (Join-Path $here "BepInEx") $GamePath -Recurse -Force
    Copy-Item (Join-Path $here "dotnet") $GamePath -Recurse -Force
    foreach ($f in @("winhttp.dll", "doorstop_config.ini", ".doorstop_version", "changelog.txt")) {
        Copy-Item (Join-Path $here $f) $GamePath -Force
    }

    $info = @{ version = "1.0"; installedAt = $stamp; gamePath = $GamePath; backup = $(if ($hasBackup) { $backup } else { $null }) }
    $info | ConvertTo-Json | Set-Content (Join-Path $GamePath "TwilightCN_installed.txt") -Encoding UTF8

    Write-Host ""
    Write-Host "安装完成！" -ForegroundColor Green
    Write-Host "首次启动游戏可能需要 1-2 分钟（BepInEx 正在生成 IL2CPP 中间程序集），" -ForegroundColor Yellow
    Write-Host "之后会在 BepInEx\LogOutput.log 中显示加载信息。" -ForegroundColor Yellow
    Write-Host "如需卸载，请运行 卸载汉化.bat。" -ForegroundColor Yellow
} catch {
    Write-Host "安装失败：$($_.Exception.Message)" -ForegroundColor Red
}
if (-not $NoPause) { Read-Host "按回车退出" }

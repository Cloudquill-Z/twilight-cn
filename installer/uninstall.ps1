param([string]$GamePath, [switch]$Quiet, [switch]$NoPause)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

function Find-GamePath {
    $steamReg = Get-ItemProperty "HKCU:\Software\Valve\Steam" -ErrorAction SilentlyContinue
    if ($steamReg -and $steamReg.SteamPath) {
        $p = Join-Path $steamReg.SteamPath "steamapps\common\Twilight Struggle"
        if (Test-Path (Join-Path $p "TwilightStruggle.exe")) { return $p }
    }
    $c = "C:\Program Files (x86)\Steam\steamapps\common\Twilight Struggle"
    if (Test-Path (Join-Path $c "TwilightStruggle.exe")) { return $c }
    return $null
}

if (-not $Quiet) { Write-Host "=== 冷战热斗 汉化补丁 卸载程序 ===" -ForegroundColor Cyan }
if (-not $GamePath) { $GamePath = Find-GamePath }
if (-not $GamePath -or -not (Test-Path (Join-Path $GamePath "TwilightStruggle.exe"))) {
    Write-Host "未找到游戏目录，请在参数中指定，例如：卸载汉化.bat \"D:\Steam\steamapps\common\Twilight Struggle\"" -ForegroundColor Yellow
    if (-not $Quiet -and -not $NoPause) { Read-Host "按回车退出" }
    exit 1
}
$marker = Join-Path $GamePath "TwilightCN_installed.txt"
if (-not (Test-Path $marker)) {
    Write-Host "未检测到本汉化的安装记录（TwilightCN_installed.txt），已停止卸载。" -ForegroundColor Yellow
    if (-not $Quiet -and -not $NoPause) { Read-Host "按回车退出" }
    exit 1
}

$info = Get-Content $marker -Raw | ConvertFrom-Json
if (-not $Quiet) { Write-Host "正在移除汉化文件..." }

foreach ($name in @("BepInEx", "dotnet", "winhttp.dll", "doorstop_config.ini", ".doorstop_version", "changelog.txt")) {
    $p = Join-Path $GamePath $name
    if (Test-Path $p) { Remove-Item $p -Recurse -Force -ErrorAction SilentlyContinue }
}
Remove-Item $marker -Force -ErrorAction SilentlyContinue

if ($info.backup -and (Test-Path $info.backup)) {
    if (-not $Quiet) { Write-Host "正在还原安装前的文件..." }
    foreach ($item in Get-ChildItem $info.backup) {
        Move-Item $item.FullName (Join-Path $GamePath $item.Name) -Force -ErrorAction SilentlyContinue
    }
    Remove-Item $info.backup -Recurse -Force -ErrorAction SilentlyContinue
}

if (-not $Quiet) {
    Write-Host "卸载完成。" -ForegroundColor Green
    Read-Host "按回车退出"
}

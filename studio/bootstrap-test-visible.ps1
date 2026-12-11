# 测试后端可见窗口启动器 (UTF-8 with BOM)
# 复用 bootstrap.ps1 的「智能找 Python + 依赖自检」，但：
#   1. 显式指定端口（参数），不抢占 17860
#   2. 不拉 MCP 桥接（测试不需要，避免再残留一个无窗口进程）
#   3. 窗口标题写明「测试后端 + 端口 + PID」，由 app.py 的 _set_console_title 设置
param([int]$Port = 17870)

$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$RootDir = Split-Path -Parent $PSScriptRoot
Set-Location -Path $RootDir

# 初始标题（app.py 启动后会覆盖为带端口+PID的标题）
$Host.UI.RawUI.WindowTitle = "【测试后端】端口=$Port 启动中..."
Write-Host "[测试后端] 端口 $Port | 独立可见窗口 | 关闭即释放显存" -ForegroundColor Cyan

function Test-Python($exe) {
    if ([string]::IsNullOrWhiteSpace($exe)) { return $false }
    if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) { return $false }
    try {
        $out = & $exe -c "import sys; print('PY_OK' if sys.version_info >= (3,9) else 'OLD')" 2>$null
        return ($LASTEXITCODE -eq 0 -and ($out -join "") -match "PY_OK")
    } catch { return $false }
}

function Find-Python {
    $localEmbed = Join-Path $RootDir "python_embeded\python.exe"
    if (Test-Python $localEmbed) { return $localEmbed }
    $py = Get-Command "python.exe" -ErrorAction SilentlyContinue
    if ($py -and (Test-Python $py.Source)) { return $py.Source }
    foreach ($u in (Get-ChildItem "C:\Users" -Directory -ErrorAction SilentlyContinue)) {
        $cand = "$($u.FullName)\AppData\Local\Programs\Python"
        if (Test-Path $cand) {
            foreach ($p in (Get-ChildItem "$cand\Python3*\python.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending)) {
                if (Test-Python $p.FullName) { return $p.FullName }
            }
        }
    }
    # 本机实测：ComfyUI 便携包 Python 有全套依赖
    foreach ($d in @("E:\Comfy-UI\ComfyUI-aki-v1.4\python\python.exe", "C:\ComfyUI_windows_portable\python_embeded\python.exe")) {
        if (Test-Python $d) { return $d }
    }
    return ""
}

$PyExe = Find-Python
if ([string]::IsNullOrWhiteSpace($PyExe)) {
    Write-Host "[错误] 未找到 Python 3.9+，请先运行正式桌面端完成一次环境自检。" -ForegroundColor Red
    exit 1
}
Write-Host "[测试后端] Python: $PyExe" -ForegroundColor Green

# 依赖自检（缺则补，与正式 bootstrap 一致）
& $PyExe -c "import fastapi, uvicorn, multipart, requests" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "[测试后端] 首次运行补齐依赖..." -ForegroundColor Yellow
    & $PyExe -m pip install -q -U fastapi uvicorn python-multipart requests -i https://pypi.tuna.tsinghua.edu.cn/simple --no-warn-script-location
}

# 端口占用检测：若被占，明确提示是谁，不盲目抢占
try {
    $listen = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
} catch { $listen = $null }
if ($listen) {
    $owner = Get-Process -Id $listen.OwningProcess -ErrorAction SilentlyContinue
    Write-Host "[警告] 端口 $Port 已被占用：PID=$($listen.OwningProcess) 进程=$($owner.ProcessName)" -ForegroundColor Red
    Write-Host "[警告] 请换一个端口，例如：启动测试后端-可见窗口.bat 18770" -ForegroundColor Red
    exit 1
}

$env:PYTHONPATH = $RootDir
& $PyExe -m studio.app

@echo off
chcp 65001 >nul
setlocal
rem ============================================================
rem  Tela Studio · 测试后端启动器（可见窗口）
rem  用途：以「带标题的可见窗口」方式启动中台后端，标题会显示
rem        端口与真实 PID，方便在任务栏/任务管理器一眼辨认。
rem  与正式桌面端隔离：使用独立端口，默认 17870，不抢占 17860。
rem  用法：
rem     双击运行 = 端口 17870
rem     带参数   = 启动测试后端-可见窗口.bat 18770
rem  关闭窗口即停止该后端（会同时释放常驻引擎显存）。
rem ============================================================

set "TELA_PORT=%~1"
if "%TELA_PORT%"=="" set "TELA_PORT=17870"
set "TELA_NO_BROWSER=1"
set "TELA_TITLE_LABEL=测试后端(可见)"
set "PYTHONIOENCODING=utf-8"

echo [*] 测试后端端口：%TELA_PORT%（不会占用正式端口 17860）
echo [*] 本窗口标题将显示：端口 + 真实 PID，可在任务栏辨认
echo [*] 关闭本窗口即可停止后端并释放显存
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0studio\bootstrap-test-visible.ps1" %TELA_PORT%

echo.
echo [后端已退出]
pause

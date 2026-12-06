@echo off
set ELECTRON_RUN_AS_NODE=
cd /d "%~dp0"
rem 启动前确保任务栏图标 exe 就绪（缺失或图标更新时自动从 electron.exe 重建）
node "%~dp0desktop\setup-exe.js"
start "" "%~dp0desktop\node_modules\electron\dist\TelaStudio.exe" "%~dp0desktop"

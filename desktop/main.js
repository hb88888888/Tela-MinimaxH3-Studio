const { app, BrowserWindow, ipcMain, shell } = require('electron');
const http = require('http');
const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');

/* 该机远程/无独显环境下 GPU 子进程会崩溃，统一走软件渲染与无沙箱模式 */
app.disableHardwareAcceleration();
// 任务栏图标分组：让 Windows 用我们的 ico，而不是默认 Electron 图标
app.setAppUserModelId('com.tela.studio.h3');
app.commandLine.appendSwitch('no-sandbox');
app.commandLine.appendSwitch('disable-gpu');
app.commandLine.appendSwitch('disable-gpu-compositing');

const ROOT = path.resolve(__dirname, '..');
const APP_URL = 'http://127.0.0.1:17860/?appmode=1&_=' + Date.now();
const STATUS_URL = 'http://127.0.0.1:17860/api/status';
const BOOTSTRAP = path.join(ROOT, 'studio', 'bootstrap.ps1');
const BACKEND_LOG = path.join(__dirname, 'backend.log');
const BOOT_PAGE = 'file://' + path.join(__dirname, 'boot.html').replace(/\\/g, '/');

let mainWindow = null;
let backendProc = null;
let lastReloadAt = 0;
let reloadRetryCount = 0;
let appPageLoaded = false;   // 是否已经切到真实前端页面（boot 页失败不触发重试）
let rendererRecovering = false;  // 渲染进程崩溃恢复中，页面加载成功后停止重试
let backendFailed = false;  // 后端启动是否已判定失败（避免兜底轮询重复上报）
let lastFailInfo = null;    // 保存最近的失败详情，供 boot 页晚加载时补发

/* 读取后端日志尾部若干字符，供启动失败时展示给用户自查 */
function readBackendLogTail(limit = 4000) {
  try {
    if (!fs.existsSync(BACKEND_LOG)) return '（未找到 backend.log）';
    const text = fs.readFileSync(BACKEND_LOG, 'utf8');
    return text.length > limit ? text.slice(-limit) : text;
  } catch (e) {
    return `（读取日志失败：${e.message}）`;
  }
}

/* 把后端启动失败的原因与日志推送给 boot 页展示，不再无限转圈 */
function reportBackendFailure(reason) {
  if (backendFailed) return;
  backendFailed = true;
  console.error('中台服务启动失败:', reason);
  lastFailInfo = {
    reason: reason || '中台服务未能在 17860 端口就绪',
    logTail: readBackendLogTail(),
    logPath: BACKEND_LOG,
  };
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send('backend:failed', lastFailInfo);
  }
}

/* 统一强制刷新入口：绕过缓存重载当前页，带节流避免 F5 与默认行为重复触发 */
function forceReload() {
  if (!mainWindow || mainWindow.isDestroyed() || !appPageLoaded) return;
  const now = Date.now();
  if (now - lastReloadAt < 500) return;
  lastReloadAt = now;
  const wc = mainWindow.webContents;
  if (wc && !wc.isDestroyed()) wc.reloadIgnoringCache();
}

/* 渲染进程崩溃恢复：进程 gone 后 webContents 已失效，loadURL/reload 都无效，
   必须销毁并重建整个窗口。重建后直接加载真实前端（跳过 boot 页）。 */
function recoverRenderer() {
  if (rendererRecovering) return;
  rendererRecovering = true;
  console.log('渲染进程崩溃，正在重建窗口...');
  try {
    if (mainWindow && !mainWindow.isDestroyed()) mainWindow.destroy();
  } catch (e) { console.error('销毁旧窗口失败:', e.message); }
  mainWindow = null;
  setTimeout(() => {
    createWindow();
    // 后端已就绪，直接切到真实前端；showAppPage 有 appPageLoaded 守卫，先重置
    appPageLoaded = false;
    showAppPage();
    rendererRecovering = false;
    console.log('窗口已重建');
  }, 600);
}

function probeBackend() {
  return new Promise((resolve) => {
    const req = http.get(STATUS_URL, (res) => {
      res.resume();
      resolve(true);
    });
    req.setTimeout(1000, () => { req.destroy(); resolve(false); });
    req.on('error', () => resolve(false));
  });
}

async function ensureBackend() {
  if (await probeBackend()) return true;
  // 复用项目原有的 bootstrap：智能找 Python + 自动装依赖 + 拉起 MCP 桥接(17861)
  // TELA_NO_BROWSER=1 禁止它再弹 Chrome/Edge 窗口，窗口由本 Electron 壳提供
  let exitInfo = null;
  try {
    const logFd = fs.openSync(BACKEND_LOG, 'a');
    fs.writeSync(logFd, `\n===== ${new Date().toISOString()} 中台启动 =====\n`);
    backendProc = spawn('powershell', [
      '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', BOOTSTRAP
    ], {
      cwd: ROOT,
      windowsHide: true,
      stdio: ['ignore', logFd, logFd],
      env: { ...process.env, TELA_NO_BROWSER: '1', PYTHONIOENCODING: 'utf-8' },
    });
    backendProc.on('error', (e) => {
      exitInfo = `启动脚本无法执行：${e.message}`;
      try { fs.writeSync(logFd, `[desktop] bootstrap 启动失败: ${e.message}\n`); } catch (_) {}
    });
    backendProc.on('exit', (code, signal) => {
      if (code !== 0) exitInfo = `启动脚本意外退出（退出码 ${code}${signal ? '，信号 ' + signal : ''}）`;
    });
  } catch (e) {
    reportBackendFailure(`启动中台失败：${e.message}`);
    return false;
  }
  // bootstrap 首次运行可能要下载 Python / 装依赖，给足 3 分钟
  for (let i = 0; i < 360; i++) {
    await new Promise((r) => setTimeout(r, 500));
    if (await probeBackend()) return true;
    if (backendProc && backendProc.exitCode !== null) {
      reportBackendFailure(exitInfo || `启动脚本已退出（退出码 ${backendProc.exitCode}），但服务未就绪`);
      return false;
    }
  }
  reportBackendFailure('等待 3 分钟后，服务仍未在 17860 端口就绪');
  return false;
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1600,
    height: 900,
    minWidth: 1024,
    minHeight: 680,
    frame: false,
    show: false,
    icon: path.join(__dirname, 'app.ico'),
    backgroundColor: '#f5f7fb',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  // 先加载本地 boot 页：窗口立即可见，后端在后台慢慢起，不再有空档黑屏
  appPageLoaded = false;
  mainWindow.loadURL(BOOT_PAGE);
  // F5 / Ctrl+R 强制刷新：不能在输入事件回调里同步 loadURL，否则渲染进程会在
  // 事件派发过程中被换掉，窗口容易黑屏；延迟到事件结束再 reloadIgnoringCache。
  mainWindow.webContents.on('before-input-event', (event, input) => {
    const isRefresh = input.key === 'F5' || ((input.control || input.meta) && input.key.toLowerCase() === 'r');
    if (isRefresh && input.type === 'keyDown') {
      event.preventDefault();
      if (!appPageLoaded) return;   // 还在启动中，忽略刷新
      setImmediate(forceReload);
    }
  });
  mainWindow.once('ready-to-show', () => mainWindow.show());

  mainWindow.on('maximize', () => mainWindow.webContents.send('win:maximized-change', true));
  mainWindow.on('unmaximize', () => mainWindow.webContents.send('win:maximized-change', false));
  mainWindow.webContents.on('did-fail-load', (_e, code, desc) => {
    console.error('页面加载失败:', code, desc);
    // -3 = ERR_ABORTED（主动取消），无需重试；boot 页失败也不重试
    if (code === -3 || !appPageLoaded) return;
    if (reloadRetryCount++ < 2) setTimeout(() => { lastReloadAt = 0; forceReload(); }, 800);
  });
  mainWindow.webContents.on('render-process-gone', (_e, details) => {
    console.error('渲染进程退出:', details && details.reason);
    // boot 阶段不处理；真实页面阶段重建整个窗口，避免黑屏卡死
    if (!appPageLoaded || rendererRecovering) return;
    setTimeout(recoverRenderer, 500);
  });
  mainWindow.webContents.on('did-finish-load', () => {
    reloadRetryCount = 0;
    // 边界：后端极快失败时 boot 页可能尚未加载完，事件丢失；此处补发一次
    if (backendFailed && !appPageLoaded && lastFailInfo) {
      mainWindow.webContents.send('backend:failed', lastFailInfo);
    }
  });
}

/* 后端就绪后切到真实前端；前端自带全局 bootLoading 遮罩，用户无感衔接 */
function showAppPage() {
  if (!mainWindow || mainWindow.isDestroyed() || appPageLoaded) return;
  appPageLoaded = true;
  const url = 'http://127.0.0.1:17860/?appmode=1&_=' + Date.now();
  mainWindow.loadURL(url);
}

const gotLock = app.requestSingleInstanceLock();
if (!gotLock) {
  app.quit();
} else {
  app.on('second-instance', () => {
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.focus();
    }
  });

  app.whenReady().then(() => {
    // 1) 立即建窗显示 boot 页 —— 双击后界面立刻出现，不等后端
    createWindow();
    // 2) 后端在后台启动；就绪后轮询切换（ensureBackend 自身会等最多 3 分钟）
    ensureBackend().then((ok) => {
      if (ok) { showAppPage(); return; }
      if (!backendFailed) reportBackendFailure('中台服务未在 17860 端口就绪');
      // 兜底：bootstrap 失败也持续探测，一旦后端被其他方式拉起就自动进入
      const timer = setInterval(async () => {
        if (!mainWindow || mainWindow.isDestroyed()) { clearInterval(timer); return; }
        if (await probeBackend()) { clearInterval(timer); backendFailed = false; showAppPage(); }
      }, 1500);
    });
  });

  app.on('window-all-closed', () => app.quit());
}

// 强制刷新（供 preload / 其他内部调用）：与 F5 共用同一入口，避免黑屏
ipcMain.on('win:reload', () => {
  lastReloadAt = 0;
  forceReload();
});

ipcMain.on('win:minimize', () => { if (mainWindow) mainWindow.minimize(); });
ipcMain.on('win:maximize', () => {
  if (!mainWindow) return;
  if (mainWindow.isMaximized()) mainWindow.unmaximize();
  else mainWindow.maximize();
});
ipcMain.on('win:close', () => { if (mainWindow) mainWindow.close(); });
ipcMain.handle('win:is-maximized', () => !!(mainWindow && mainWindow.isMaximized()));
ipcMain.on('win:set-background', (_e, color) => {
  if (mainWindow && /^#[0-9a-fA-F]{6}$/.test(color)) mainWindow.setBackgroundColor(color);
});
ipcMain.on('win:devtools', () => { if (mainWindow) mainWindow.webContents.toggleDevTools(); });

/* 启动失败诊断：打开后端日志文件 / 重新启动后端 */
ipcMain.on('boot:open-log', () => {
  shell.openPath(BACKEND_LOG).catch((e) => console.error('打开日志失败:', e.message));
});
ipcMain.on('boot:retry', async () => {
  if (!mainWindow || mainWindow.isDestroyed()) return;
  backendFailed = false;
  lastFailInfo = null;
  mainWindow.webContents.send('backend:retrying');
  // 先探测：后端可能已被其他方式拉起
  if (await probeBackend()) { showAppPage(); return; }
  const ok = await ensureBackend();
  if (ok && mainWindow && !mainWindow.isDestroyed()) {
    backendFailed = false;
    showAppPage();
  }
});

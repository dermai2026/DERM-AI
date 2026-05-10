const { app, BrowserWindow, shell } = require("electron");
const path = require("path");
const { spawn } = require("child_process");
const kill = require("tree-kill");
const fs = require("fs");

const logPath = path.join(app.getPath('userData'), 'app.log');
const log = (msg) => fs.appendFileSync(logPath, `${new Date().toISOString()} - ${msg}\n`);

log('App starting...');
app.setAsDefaultProtocolClient('dermaid');

let backend;
let mainWindow;

function handleDeepLink(url) {
  if (!url || !mainWindow) return;
  log('Handling deep link: ' + url);
  mainWindow.focus();

  // Wait for the page to be fully ready before dispatching
  if (mainWindow.webContents.isLoading()) {
    mainWindow.webContents.once('did-finish-load', () => {
      mainWindow.webContents.executeJavaScript(
        `window.dispatchEvent(new CustomEvent('oauth-callback', { detail: ${JSON.stringify(url)} }))`
      );
    });
  } else {
    mainWindow.webContents.executeJavaScript(
      `window.dispatchEvent(new CustomEvent('oauth-callback', { detail: ${JSON.stringify(url)} }))`
    );
  }
}

const gotTheLock = app.requestSingleInstanceLock();
log('Got single instance lock: ' + gotTheLock);

if (!gotTheLock) {
  log('Another instance running, quitting');
  app.quit();
} else {
  app.on('second-instance', (event, commandLine) => {
    log('Second instance args: ' + commandLine.join(' '));
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.focus();
    }
    const url = commandLine.find(arg => arg.startsWith('dermaid://'));
    if (url) handleDeepLink(url);
  });

  function createWindow() {
    log('Creating window...');
    mainWindow = new BrowserWindow({
      width: 1920,
      height: 1080,
      show: false,
      webPreferences: {
        contextIsolation: true,
        nodeIntegration: false
      }
    });

    const indexPath = path.join(app.getAppPath(), "dist", "index.html");
    log('Loading file: ' + indexPath);
    mainWindow.loadFile(indexPath);

    mainWindow.webContents.on('did-finish-load', () => {
      log('Page loaded, showing window');
      mainWindow.show();
      mainWindow.focus();
    });

    mainWindow.webContents.on('did-fail-load', (event, code, desc) => {
      log('Failed to load: ' + code + ' ' + desc);
    });

    mainWindow.webContents.on('render-process-gone', (event, details) => {
      log('Renderer crashed: ' + JSON.stringify(details));
    });

    mainWindow.webContents.on('will-navigate', (event, url) => {
      if (!url.startsWith('file://')) {
        event.preventDefault();
        shell.openExternal(url);
      }
    });

    mainWindow.on('closed', () => { mainWindow = null; });
  }

  app.whenReady().then(() => {
    try {
      const backendPath = app.isPackaged
        ? path.join(process.resourcesPath, "backend", "app.exe")
        : path.join(__dirname, "../backend/dist/app/app.exe");

      log('Backend path: ' + backendPath);
      log('Backend exists: ' + fs.existsSync(backendPath));

      backend = spawn(backendPath, [], {
        detached: false,
        stdio: ["ignore", "pipe", "pipe"]
      });

      backend.stdout?.on("data", data => log(`Backend: ${data}`));
      backend.stderr?.on("data", data => log(`Backend Error: ${data}`));
      backend.on("exit", code => log(`Backend exited: ${code}`));
      backend.on("error", err => log(`Backend spawn error: ${err.message}`));
    } catch (err) {
      log('ERROR spawning backend: ' + err.message);
    }

    createWindow();

    app.on('open-url', (event, url) => {
      event.preventDefault();
      handleDeepLink(url);
    });
  }).catch(err => {
    log('ERROR in whenReady: ' + err.message);
  });

  app.on("will-quit", () => {
    if (backend?.pid) kill(backend.pid);
  });

  process.on('uncaughtException', (err) => {
    log('Uncaught exception: ' + err.message + '\n' + err.stack);
  });
}
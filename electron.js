const { app, BrowserWindow } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

let backendProcess;

function createWindow() {
    const win = new BrowserWindow({
        width: 1920,
        height: 1080,
    });

    win.loadFile('dist/index.html');
}

app.whenReady().then(() => {

    backendProcess = spawn(
        path.join(__dirname, 'backend/app.exe'),
        [],
        {
            detached: true
        }
    );

    createWindow();
});

app.on('will-quit', () => {
    if (backendProcess) {
        backendProcess.kill();
    }
});
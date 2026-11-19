const fs = require('fs');
const path = require('path');

const LOG_FILE = path.join(process.env.HOME || process.env.USERPROFILE, '.hermes', 'logs', 'agent.log');

function monitorLogs(onActivity) {
  if (!fs.existsSync(LOG_FILE)) return;
  
  fs.watchFile(LOG_FILE, { interval: 1000 }, (curr, prev) => {
    if (curr.mtime > prev.mtime) {
      const data = fs.readFileSync(LOG_FILE, 'utf8');
      const lines = data.split('\n').filter(l => l.trim());
      const lastLine = lines[lines.length - 1];
      onActivity(lastLine);
    }
  });
}

module.exports = { monitorLogs };

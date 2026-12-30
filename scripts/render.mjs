#!/usr/bin/env node
/**
 * Zero-dependency parallel headless Chrome (CDP) -> FFmpeg video renderer (v2).
 * Supports --aspect 16:9 | 9:16 | 1:1 or explicit --width/--height.
 * Requires Node.js v22+ (built-in fetch + WebSocket), google-chrome/chromium, and ffmpeg.
 *
 * Usage:
 *   node render.mjs --html scene.html --out out.mp4 [--audio audio.wav] \
 *     [--aspect 16:9|9:16|1:1] [--duration 30] [--fps 24] [--workers 4]
 *   node render.mjs --html scene.html --duration 30 --contact-sheet sheet.jpg [--frames 9]
 */
import { spawn, execSync } from 'node:child_process';
import { mkdtempSync, mkdirSync, rmSync, writeFileSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const ASPECT_PRESETS = {
  '16:9': { width: 1280, height: 720 },
  '9:16': { width: 720, height: 1280 },
  '1:1': { width: 720, height: 720 },
};

function parseArgs(argv) {
  const args = { duration: 30, fps: 24, aspect: '16:9', workers: 4, quality: 94, frames: 9 };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    if (k.startsWith('--')) {
      const key = k.slice(2);
      const val = argv[i + 1];
      if (val && !val.startsWith('--')) {
        args[key] = val;
        i++;
      } else {
        args[key] = true;
      }
    }
  }
  return args;
}

function findChrome() {
  for (const bin of ['google-chrome', 'chromium', 'chromium-browser']) {
    try {
      execSync(`which ${bin}`, { stdio: 'ignore' });
      return bin;
    } catch {}
  }
  throw new Error('No headless Chrome/Chromium binary found in PATH');
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function waitForCDP(port) {
  for (let i = 0; i < 60; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      const list = await res.json();
      const page = list.find((t) => t.type === 'page' && t.webSocketDebuggerUrl);
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await sleep(150);
  }
  throw new Error(`Chrome CDP on port ${port} failed to start`);
}

class CDPClient {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.id = 0;
    this.pending = new Map();
    this.ready = new Promise((resolve, reject) => {
      this.ws.addEventListener('open', resolve);
      this.ws.addEventListener('error', reject);
    });
    this.ws.addEventListener('message', (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message));
        else resolve(msg.result);
      }
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  close() {
    this.ws.close();
  }
}

async function waitForPageAndFonts(cdp) {
  for (let i = 0; i < 60; i++) {
    try {
      const r = await cdp.send('Runtime.evaluate', {
        expression: `location.href !== 'about:blank' && document.readyState === 'complete'`,
        returnByValue: true,
      });
      if (r.result?.value === true) break;
    } catch {}
    await sleep(100);
  }
  await cdp.send('Runtime.evaluate', {
    expression: `document.fonts && document.fonts.ready ? Promise.race([document.fonts.ready.then(() => true), new Promise((r) => setTimeout(() => r(false), 4000))]) : Promise.resolve(true)`,
    awaitPromise: true,
    returnByValue: true,
  });
  await sleep(200);
}

function formatEvalException(res) {
  if (!res || !res.exceptionDetails) return null;
  const ex = res.exceptionDetails;
  return ex.exception?.description || ex.text || JSON.stringify(ex);
}

async function renderChunk(chromeBin, htmlUrl, cfg, workerIdx, startFrame, endFrame, outChunk) {
  const basePort = 9300 + ((process.pid % 400) * 10);
  const port = basePort + workerIdx;
  const profileDir = mkdtempSync(join(tmpdir(), `noslop-w${workerIdx}-`));
  const chrome = spawn(
    chromeBin,
    [
      '--headless=new',
      `--remote-debugging-port=${port}`,
      `--user-data-dir=${profileDir}`,
      `--window-size=${cfg.width},${cfg.height}`,
      '--hide-scrollbars',
      '--no-first-run',
      '--no-default-browser-check',
      '--disable-background-timer-throttling',
      '--disable-renderer-backgrounding',
      '--disable-dev-shm-usage',
      '--allow-file-access-from-files',
      'about:blank',
    ],
    { stdio: 'ignore' }
  );

  let cdp;
  try {
    const wsUrl = await waitForCDP(port);
    cdp = new CDPClient(wsUrl);
    await cdp.ready;
    await cdp.send('Page.enable');
    await cdp.send('Runtime.enable');
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: cfg.width,
      height: cfg.height,
      deviceScaleFactor: 1,
      mobile: false,
    });
    await cdp.send('Page.navigate', { url: htmlUrl });
    await waitForPageAndFonts(cdp);

    const check = await cdp.send('Runtime.evaluate', {
      expression: 'typeof window.renderAt',
      returnByValue: true,
    });
    const checkErr = formatEvalException(check);
    if (checkErr) {
      throw new Error(`Scene initialization error: ${checkErr}`);
    }
    if (check.result?.value !== 'function') {
      throw new Error('Scene HTML must expose window.renderAt(t)');
    }

    const ffmpeg = spawn(
      'ffmpeg',
      [
        '-y',
        '-f', 'image2pipe',
        '-vcodec', 'mjpeg',
        '-r', String(cfg.fps),
        '-i', '-',
        '-c:v', 'libx264',
        '-preset', 'veryfast',
        '-crf', '18',
        '-pix_fmt', 'yuv420p',
        outChunk,
      ],
      { stdio: ['pipe', 'ignore', 'pipe'] }
    );
    let ffErr = '';
    ffmpeg.stderr.on('data', (d) => { ffErr += d.toString(); });
    const ffDone = new Promise((resolve, reject) => {
      ffmpeg.on('close', (code) => {
        if (code === 0) resolve();
        else reject(new Error(`Worker ${workerIdx} ffmpeg exited ${code}: ${ffErr.slice(-300)}`));
      });
    });

    const count = endFrame - startFrame;
    for (let i = 0; i < count; i++) {
      const f = startFrame + i;
      const sec = (f / cfg.fps).toFixed(4);
      const evalRes = await cdp.send('Runtime.evaluate', { expression: `window.renderAt(${sec})` });
      const evalErr = formatEvalException(evalRes);
      if (evalErr) {
        throw new Error(`window.renderAt(${sec}) failed at frame ${f}: ${evalErr}`);
      }
      const { data } = await cdp.send('Page.captureScreenshot', {
        format: 'jpeg',
        quality: cfg.quality,
        fromSurface: true,
      });
      const buf = Buffer.from(data, 'base64');
      if (!ffmpeg.stdin.write(buf)) {
        await new Promise((r) => ffmpeg.stdin.once('drain', r));
      }
      if ((i + 1) % 120 === 0 || i === count - 1) {
        console.log(`  [W${workerIdx}] ${i + 1}/${count} frames`);
      }
    }
    ffmpeg.stdin.end();
    await ffDone;
  } finally {
    if (cdp) cdp.close();
    chrome.kill('SIGKILL');
    rmSync(profileDir, { recursive: true, force: true });
  }
}

async function renderContactSheet(chromeBin, htmlUrl, cfg, outPath, frameCount) {
  const n = Math.max(1, Math.floor(frameCount));
  const cols = Math.ceil(Math.sqrt(n));
  const rows = Math.ceil(n / cols);
  const basePort = 9300 + ((process.pid % 400) * 10);
  const port = basePort;
  const profileDir = mkdtempSync(join(tmpdir(), 'noslop-cs-prof-'));
  const frameDir = mkdtempSync(join(tmpdir(), 'noslop-cs-frames-'));

  const chrome = spawn(
    chromeBin,
    [
      '--headless=new',
      `--remote-debugging-port=${port}`,
      `--user-data-dir=${profileDir}`,
      `--window-size=${cfg.width},${cfg.height}`,
      '--hide-scrollbars',
      '--no-first-run',
      '--no-default-browser-check',
      '--disable-background-timer-throttling',
      '--disable-renderer-backgrounding',
      '--disable-dev-shm-usage',
      '--allow-file-access-from-files',
      'about:blank',
    ],
    { stdio: 'ignore' }
  );

  let cdp;
  try {
    const wsUrl = await waitForCDP(port);
    cdp = new CDPClient(wsUrl);
    await cdp.ready;
    await cdp.send('Page.enable');
    await cdp.send('Runtime.enable');
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: cfg.width,
      height: cfg.height,
      deviceScaleFactor: 1,
      mobile: false,
    });
    await cdp.send('Page.navigate', { url: htmlUrl });
    await waitForPageAndFonts(cdp);

    const check = await cdp.send('Runtime.evaluate', {
      expression: 'typeof window.renderAt',
      returnByValue: true,
    });
    const checkErr = formatEvalException(check);
    if (checkErr) {
      throw new Error(`Scene initialization error: ${checkErr}`);
    }
    if (check.result?.value !== 'function') {
      throw new Error('Scene HTML must expose window.renderAt(t)');
    }

    const fontSize = Math.max(20, Math.round(cfg.width * 0.032));
    const padY = Math.round(fontSize * 0.25);
    const padX = Math.round(fontSize * 0.48);
    await cdp.send('Runtime.evaluate', {
      expression: `(() => {
        const el = document.createElement('div');
        el.id = '__noslop_cs_stamp__';
        el.style.cssText = 'position:fixed;left:16px;bottom:16px;z-index:2147483647;' +
          'background:rgba(10,10,10,0.92);color:#C8FF00;border:2px solid #C8FF00;' +
          'font-family:monospace;font-weight:900;font-size:${fontSize}px;line-height:1;' +
          'padding:${padY}px ${padX}px;letter-spacing:0.04em;pointer-events:none;';
        document.body.appendChild(el);
      })()`,
    });

    for (let i = 0; i < n; i++) {
      const t = n === 1 ? 0 : (i * cfg.duration) / (n - 1);
      const tLabel = `t=${t.toFixed(2)}s`;
      const evalRes = await cdp.send('Runtime.evaluate', {
        expression: `window.renderAt(${t.toFixed(4)}); document.getElementById('__noslop_cs_stamp__').textContent = ${JSON.stringify(tLabel)};`,
      });
      const evalErr = formatEvalException(evalRes);
      if (evalErr) {
        throw new Error(`window.renderAt(${t.toFixed(4)}) failed on contact-sheet frame ${i}: ${evalErr}`);
      }
      const { data } = await cdp.send('Page.captureScreenshot', {
        format: 'jpeg',
        quality: cfg.quality,
        fromSurface: true,
      });
      const frameFile = join(frameDir, `frame_${String(i).padStart(3, '0')}.jpg`);
      writeFileSync(frameFile, Buffer.from(data, 'base64'));
    }

    mkdirSync(dirname(outPath), { recursive: true });
    const tileW = Math.min(cfg.width, 640);
    const vf = `scale=${tileW}:-1,tile=${cols}x${rows}:padding=8:margin=8:color=0x111111`;

    await new Promise((resolve, reject) => {
      const ff = spawn(
        'ffmpeg',
        [
          '-y',
          '-i', join(frameDir, 'frame_%03d.jpg'),
          '-vf', vf,
          '-frames:v', '1',
          '-q:v', '2',
          outPath,
        ],
        { stdio: ['ignore', 'ignore', 'pipe'] }
      );
      let err = '';
      ff.stderr.on('data', (d) => { err += d.toString(); });
      ff.on('close', (code) => {
        if (code === 0) resolve();
        else reject(new Error(`ffmpeg contact-sheet tile failed (${code}): ${err.slice(-300)}`));
      });
    });
  } finally {
    if (cdp) cdp.close();
    chrome.kill('SIGKILL');
    rmSync(profileDir, { recursive: true, force: true });
    rmSync(frameDir, { recursive: true, force: true });
  }
}

async function main() {
  const raw = parseArgs(process.argv);
  const contactSheet = raw['contact-sheet'] ? resolve(raw['contact-sheet']) : null;
  if (!raw.html || (!raw.out && !contactSheet)) {
    console.error('Usage: node render.mjs --html scene.html --out out.mp4 [--audio audio.wav] [--aspect 16:9|9:16|1:1] [--width W] [--height H] [--duration 30] [--fps 24] [--workers 4]');
    console.error('   or: node render.mjs --html scene.html --duration 30 --contact-sheet sheet.jpg [--frames 9] [--aspect 16:9|9:16|1:1]');
    process.exit(1);
  }

  const presetDim = ASPECT_PRESETS[raw.aspect] || ASPECT_PRESETS['16:9'];
  const cfg = {
    html: resolve(raw.html),
    out: raw.out ? resolve(raw.out) : null,
    audio: raw.audio ? resolve(raw.audio) : null,
    duration: Number(raw.duration),
    fps: Number(raw.fps),
    width: raw.width ? Number(raw.width) : presetDim.width,
    height: raw.height ? Number(raw.height) : presetDim.height,
    workers: Math.max(1, Number(raw.workers)),
    quality: Number(raw.quality),
    frames: Math.max(1, Number(raw.frames)),
  };

  if (!existsSync(cfg.html)) throw new Error(`HTML not found: ${cfg.html}`);
  if (cfg.audio && !existsSync(cfg.audio)) {
    console.error(`Error: Audio file not found: ${cfg.audio}`);
    process.exit(1);
  }
  const chromeBin = findChrome();
  const fileUrl = pathToFileURL(cfg.html);
  fileUrl.searchParams.set('render', '1');
  fileUrl.searchParams.set('w', String(cfg.width));
  fileUrl.searchParams.set('h', String(cfg.height));
  const htmlUrl = fileUrl.href;

  const t0 = Date.now();
  if (contactSheet) {
    console.log(`Rendering ${cfg.frames}-frame contact sheet (${cfg.width}x${cfg.height}, 0..${cfg.duration}s)...`);
    await renderContactSheet(chromeBin, htmlUrl, cfg, contactSheet, cfg.frames);
    console.log(`DONE CONTACT SHEET: ${contactSheet} (${((Date.now() - t0) / 1000).toFixed(1)}s)`);
    if (!cfg.out) return;
  }

  const totalFrames = Math.round(cfg.duration * cfg.fps);
  const chunkDir = mkdtempSync(join(tmpdir(), 'noslop-chunks-'));
  const perWorker = Math.ceil(totalFrames / cfg.workers);
  const chunkFiles = [];
  const tasks = [];

  console.log(`Rendering ${totalFrames} frames (${cfg.width}x${cfg.height} @ ${cfg.fps}fps) with ${cfg.workers} workers...`);
  for (let w = 0; w < cfg.workers; w++) {
    const start = w * perWorker;
    const end = Math.min(totalFrames, start + perWorker);
    if (start >= end) break;
    const chunkPath = join(chunkDir, `chunk_${w}.mp4`);
    chunkFiles.push(chunkPath);
    tasks.push(renderChunk(chromeBin, htmlUrl, cfg, w, start, end, chunkPath));
  }

  await Promise.all(tasks);

  const listPath = join(chunkDir, 'list.txt');
  writeFileSync(listPath, chunkFiles.map((f) => `file '${f}'`).join('\n'));

  mkdirSync(dirname(cfg.out), { recursive: true });
  const ffArgs = ['-y', '-f', 'concat', '-safe', '0', '-i', listPath];
  if (cfg.audio) {
    ffArgs.push('-i', cfg.audio, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest');
  } else {
    ffArgs.push('-c:v', 'copy');
  }
  ffArgs.push('-movflags', '+faststart', cfg.out);

  await new Promise((resolve, reject) => {
    const ff = spawn('ffmpeg', ffArgs, { stdio: ['ignore', 'ignore', 'pipe'] });
    let err = '';
    ff.stderr.on('data', (d) => { err += d.toString(); });
    ff.on('close', (code) => {
      if (code === 0) resolve();
      else reject(new Error(`ffmpeg concat failed (${code}): ${err.slice(-300)}`));
    });
  });

  rmSync(chunkDir, { recursive: true, force: true });
  console.log(`DONE: ${cfg.out} (${((Date.now() - t0) / 1000).toFixed(1)}s)`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});

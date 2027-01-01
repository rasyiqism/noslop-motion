#!/usr/bin/env node
/**
 * Zero-dependency parallel headless Chrome (CDP) -> FFmpeg video renderer (v3).
 * Supports --aspect 16:9 | 9:16 | 1:1 or explicit --width/--height,
 * --read-check [--strict], --post-grain <0..25>, and post-render blackdetect QA.
 * Requires Node.js v22+ (built-in fetch + WebSocket), google-chrome/chromium, and ffmpeg.
 *
 * Usage:
 *   node render.mjs --html scene.html --out out.mp4 [--audio audio.wav] \
 *     [--aspect 16:9|9:16|1:1] [--duration 30] [--fps 24] [--workers 4] \
 *     [--post-grain 0..25] [--allow-black]
 *   node render.mjs --html scene.html --duration 30 --contact-sheet sheet.jpg [--frames auto|N] [--segment-sec auto|0|S]
 *   node render.mjs --html scene.html --duration 30 --read-check [--strict] [--aspect 16:9|9:16]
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

const BOOL_FLAGS = new Set(['read-check', 'strict', 'allow-black']);

function parseArgs(argv) {
  const args = {
    duration: 30,
    fps: 24,
    aspect: '16:9',
    workers: 4,
    quality: 94,
    frames: 'auto',
    'segment-sec': 'auto',
    'post-grain': 0,
  };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    if (k.startsWith('--')) {
      const key = k.slice(2);
      if (BOOL_FLAGS.has(key)) {
        args[key] = true;
        continue;
      }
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

    const chunkFfArgs = [
      '-y',
      '-f', 'image2pipe',
      '-vcodec', 'mjpeg',
      '-r', String(cfg.fps),
      '-i', '-',
    ];
    if (cfg.postGrain > 0) {
      chunkFfArgs.push('-vf', `noise=alls=${cfg.postGrain}:allf=t`);
    }
    chunkFfArgs.push(
      '-c:v', 'libx264',
      '-preset', 'veryfast',
      '-crf', '18',
    );
    if (cfg.postGrain > 0) {
      chunkFfArgs.push('-tune', 'grain');
    }
    chunkFfArgs.push('-pix_fmt', 'yuv420p', outChunk);

    const ffmpeg = spawn('ffmpeg', chunkFfArgs, { stdio: ['pipe', 'ignore', 'pipe'] });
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

function autoFramesForDuration(duration) {
  if (duration <= 30) return 9;
  if (duration <= 90) return 12;
  if (duration <= 180) return 16;
  if (duration <= 300) return 20;
  return 24;
}

function chooseGrid(n) {
  const presets = {
    9: [3, 3],
    12: [4, 3],
    16: [4, 4],
    20: [5, 4],
    24: [6, 4],
  };
  if (presets[n]) return presets[n];
  const cols = Math.ceil(Math.sqrt(n));
  const rows = Math.ceil(n / cols);
  return [cols, rows];
}

function resolveFrameCount(rawFrames, duration) {
  if (rawFrames === undefined || rawFrames === null || String(rawFrames).toLowerCase() === 'auto') {
    return autoFramesForDuration(duration);
  }
  const parsed = Number(rawFrames);
  if (!Number.isFinite(parsed) || parsed < 1) {
    throw new Error(`Invalid --frames value: ${rawFrames} (use "auto" or integer >= 1)`);
  }
  return Math.max(1, Math.min(36, Math.round(parsed)));
}

function resolveSegments(duration, rawSegmentSec) {
  const s = String(rawSegmentSec ?? 'auto').trim().toLowerCase();
  let segSec = 0;
  if (s === 'auto') {
    segSec = duration > 180 ? 120 : 0;
  } else {
    const parsed = Number(s);
    if (!Number.isFinite(parsed) || parsed < 0) {
      throw new Error(`Invalid --segment-sec value: ${rawSegmentSec} (use "auto", 0, or seconds > 0)`);
    }
    segSec = parsed;
  }
  if (segSec <= 0 || duration <= segSec + 1e-6) {
    return [[0, duration]];
  }
  const parts = Math.max(2, Math.ceil(duration / segSec));
  const out = [];
  for (let i = 0; i < parts; i++) {
    const t0 = (i * duration) / parts;
    const t1 = ((i + 1) * duration) / parts;
    out.push([t0, t1]);
  }
  return out;
}

function sheetPathForPart(outPath, partIdx, totalParts) {
  if (totalParts <= 1) return outPath;
  const dot = outPath.lastIndexOf('.');
  const slash = Math.max(outPath.lastIndexOf('/'), outPath.lastIndexOf('\\'));
  if (dot > slash) {
    return `${outPath.slice(0, dot)}_p${partIdx + 1}${outPath.slice(dot)}`;
  }
  return `${outPath}_p${partIdx + 1}.jpg`;
}

async function renderContactSheet(chromeBin, htmlUrl, cfg, outPath, frameCount, tStart = 0, tEnd = cfg.duration) {
  const n = Math.max(1, Math.floor(frameCount));
  const [cols, rows] = chooseGrid(n);
  const span = Math.max(0, tEnd - tStart);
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
      const t = n === 1 ? tStart : tStart + (i * span) / (n - 1);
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
    const tileW = cols <= 3 ? Math.min(cfg.width, 640) : Math.min(cfg.width, 460);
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

async function runReadCheck(chromeBin, htmlUrl, cfg) {
  const step = 0.5;
  const sampleTimes = [];
  for (let t = 0; t <= cfg.duration + 1e-6; t += step) {
    const clamped = Math.min(cfg.duration, Number(t.toFixed(4)));
    if (sampleTimes.length === 0 || clamped > sampleTimes[sampleTimes.length - 1] + 1e-6) {
      sampleTimes.push(clamped);
    }
  }

  const basePort = 9300 + ((process.pid % 400) * 10);
  const port = basePort + 9;
  const profileDir = mkdtempSync(join(tmpdir(), 'noslop-rc-prof-'));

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

  const probeExpr = `(() => {
    const W = ${cfg.width};
    const H = ${cfg.height};
    const root = document.getElementById('stage') || document.getElementById('stage-wrap') || document.body;
    if (!root) return [];

    const SKIP_TAGS = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'TITLE', 'DEFS', 'HEAD', 'META', 'LINK']);
    const SKIP_IDS = new Set(['preview-ui', '__noslop_cs_stamp__']);
    const rootRect = root.getBoundingClientRect();

    function isHiddenByStyle(el) {
      let cur = el;
      let op = 1;
      while (cur && cur.nodeType === 1) {
        if (SKIP_TAGS.has(cur.tagName.toUpperCase()) || SKIP_IDS.has(cur.id)) return true;
        const cs = getComputedStyle(cur);
        if (cs.display === 'none' || cs.visibility === 'hidden' || cs.visibility === 'collapse') return true;
        const o = parseFloat(cs.opacity);
        if (!Number.isNaN(o)) op *= o;
        if (op < 0.05) return true;
        if (cs.clipPath && /^(inset\\(100%|circle\\(0(px|%)?\\b)/i.test(cs.clipPath.trim())) return true;
        cur = cur.parentElement;
      }
      return false;
    }

    function isMaskedOutByInnerOverflow(el, rect) {
      let l = rect.left, t = rect.top, r = rect.right, b = rect.bottom;
      let cur = el.parentElement;
      while (cur && cur !== root && cur !== document.body && cur !== document.documentElement) {
        const cs = getComputedStyle(cur);
        const ovX = cs.overflowX;
        const ovY = cs.overflowY;
        if (ovX === 'hidden' || ovX === 'clip' || ovY === 'hidden' || ovY === 'clip') {
          const pr = cur.getBoundingClientRect();
          const coversStage = pr.width >= W * 0.95 && pr.height >= H * 0.95;
          if (!coversStage) {
            if (ovX === 'hidden' || ovX === 'clip') {
              l = Math.max(l, pr.left);
              r = Math.min(r, pr.right);
            }
            if (ovY === 'hidden' || ovY === 'clip') {
              t = Math.max(t, pr.top);
              b = Math.min(b, pr.bottom);
            }
            if (r - l < 1 || b - t < 1) return true;
          }
        }
        cur = cur.parentElement;
      }
      return false;
    }

    function hasBlockElementChild(el) {
      const parentDisp = getComputedStyle(el).display;
      const isFlexOrGrid = parentDisp.includes('flex') || parentDisp.includes('grid');
      for (const ch of el.children) {
        const tag = ch.tagName.toUpperCase();
        if (SKIP_TAGS.has(tag) || tag === 'BR' || tag === 'WBR' || SKIP_IDS.has(ch.id)) continue;
        if (isFlexOrGrid) return true;
        const cDisp = getComputedStyle(ch).display;
        if (cDisp !== 'inline' && cDisp !== 'contents') {
          return true;
        }
      }
      return false;
    }

    function getVisibleText(el) {
      let txt = '';
      for (const node of el.childNodes) {
        if (node.nodeType === 3) {
          txt += node.nodeValue || '';
        } else if (node.nodeType === 1) {
          const tag = node.tagName.toUpperCase();
          if (SKIP_TAGS.has(tag) || SKIP_IDS.has(node.id)) continue;
          if (tag === 'BR') { txt += ' '; continue; }
          if (isHiddenByStyle(node)) continue;
          txt += ' ' + getVisibleText(node);
        }
      }
      return txt.replace(/\\s+/g, ' ').trim();
    }

    const claimed = new Set();
    const out = [];
    const all = [root, ...root.querySelectorAll('*')];

    for (const el of all) {
      const tag = el.tagName.toUpperCase();
      if (SKIP_TAGS.has(tag) || SKIP_IDS.has(el.id)) continue;

      let anc = el.parentElement;
      let alreadyClaimed = false;
      while (anc) {
        if (claimed.has(anc)) { alreadyClaimed = true; break; }
        anc = anc.parentElement;
      }
      if (alreadyClaimed) continue;

      const isSvgText = el instanceof SVGElement && tag === 'TEXT';
      if (!isSvgText && hasBlockElementChild(el)) continue;
      if (isHiddenByStyle(el)) continue;

      const rawText = isSvgText
        ? (el.textContent || '').replace(/\\s+/g, ' ').trim()
        : getVisibleText(el);
      if (!rawText) continue;

      const rect = el.getBoundingClientRect();
      if (rect.width < 1 || rect.height < 1) continue;
      if (isMaskedOutByInnerOverflow(el, rect)) continue;

      // Must intersect viewport to be visibly rendered on frame
      if (rect.right <= 0 || rect.left >= W || rect.bottom <= 0 || rect.top >= H) continue;

      claimed.add(el);
      const words = rawText.split(/\\s+/).filter(Boolean).length;
      const bleed = Boolean(el.closest('[data-bleed="1"]'));
      out.push({
        id: el.id || '',
        text: rawText,
        words,
        bleed,
        left: Math.round(rect.left * 10) / 10,
        top: Math.round(rect.top * 10) / 10,
        right: Math.round(rect.right * 10) / 10,
        bottom: Math.round(rect.bottom * 10) / 10,
      });
    }
    return out;
  })()`;

  let cdp;
  const clipMap = new Map();
  const safeZoneMap = new Map();
  const textPresence = new Map(); // normText -> { text, words, indices: number[] }
  const isPortrait = cfg.height > cfg.width;
  const safeBottomPx = Math.round(360 * (cfg.height / 1920));
  const safeRightPx = Math.round(150 * (cfg.width / 1080));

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
    if (checkErr) throw new Error(`Scene initialization error: ${checkErr}`);
    if (check.result?.value !== 'function') throw new Error('Scene HTML must expose window.renderAt(t)');

    for (let sIdx = 0; sIdx < sampleTimes.length; sIdx++) {
      const t = sampleTimes[sIdx];
      const rEval = await cdp.send('Runtime.evaluate', { expression: `window.renderAt(${t.toFixed(4)})` });
      const rErr = formatEvalException(rEval);
      if (rErr) throw new Error(`window.renderAt(${t.toFixed(4)}) failed during --read-check: ${rErr}`);

      const probeRes = await cdp.send('Runtime.evaluate', { expression: probeExpr, returnByValue: true });
      const pErr = formatEvalException(probeRes);
      if (pErr) throw new Error(`DOM probe failed at t=${t.toFixed(2)}s: ${pErr}`);

      const blocks = Array.isArray(probeRes.result?.value) ? probeRes.result.value : [];
      const seenAtT = new Set();

      for (const b of blocks) {
        const normKey = b.text.toLowerCase();
        // Normalize changing digits (timecodes, frame counters) when tracking continuous read duration
        const readKey = normKey.replace(/\d+(?:[.,:]\d+)*/g, '#');
        if (!seenAtT.has(readKey)) {
          seenAtT.add(readKey);
          if (!textPresence.has(readKey)) {
            textPresence.set(readKey, { text: b.text, words: b.words, indices: [] });
          }
          textPresence.get(readKey).indices.push(sIdx);
        }

        if (b.bleed) continue;

        // (a) Viewport clipping (> 6px outside [0, width] x [0, height])
        const overL = Math.max(0, -b.left);
        const overT = Math.max(0, -b.top);
        const overR = Math.max(0, b.right - cfg.width);
        const overB = Math.max(0, b.bottom - cfg.height);
        const maxOver = Math.max(overL, overT, overR, overB);
        if (maxOver > 6) {
          const edges = [];
          if (overL > 6) edges.push(`left:-${overL.toFixed(0)}px`);
          if (overT > 6) edges.push(`top:-${overT.toFixed(0)}px`);
          if (overR > 6) edges.push(`right:+${overR.toFixed(0)}px`);
          if (overB > 6) edges.push(`bottom:+${overB.toFixed(0)}px`);
          const prev = clipMap.get(normKey);
          if (!prev || maxOver > prev.maxOver) {
            clipMap.set(normKey, { t, text: b.text, id: b.id, maxOver, edges, rect: [b.left, b.top, b.right, b.bottom] });
          }
        }

        // (b) 9:16 Safe-Zone check when height > width (bottom 360px or right 150px at 1080x1920)
        if (isPortrait) {
          const botOver = b.bottom - (cfg.height - safeBottomPx);
          const rightOver = b.right - (cfg.width - safeRightPx);
          if (botOver > 0 || rightOver > 0) {
            const zones = [];
            if (botOver > 0) zones.push(`bottom +${botOver.toFixed(0)}px into ${safeBottomPx}px dead zone`);
            if (rightOver > 0) zones.push(`right +${rightOver.toFixed(0)}px into ${safeRightPx}px dead zone`);
            const sev = Math.max(botOver, rightOver);
            const prev = safeZoneMap.get(normKey);
            if (!prev || sev > prev.sev) {
              safeZoneMap.set(normKey, { t, text: b.text, id: b.id, sev, zones });
            }
          }
        }
      }
    }
  } finally {
    if (cdp) cdp.close();
    chrome.kill('SIGKILL');
    rmSync(profileDir, { recursive: true, force: true });
  }

  // (c) Reading speed check: >= 5-word blocks disappearing faster than 4.2 words/sec
  const speedViolations = [];
  for (const entry of textPresence.values()) {
    if (entry.words < 5) continue;
    const runs = [];
    let runStart = entry.indices[0];
    let runEnd = entry.indices[0];
    for (let i = 1; i < entry.indices.length; i++) {
      if (entry.indices[i] === runEnd + 1) {
        runEnd = entry.indices[i];
      } else {
        runs.push([runStart, runEnd]);
        runStart = entry.indices[i];
        runEnd = entry.indices[i];
      }
    }
    runs.push([runStart, runEnd]);

    for (const [rStart, rEnd] of runs) {
      const sampleCount = rEnd - rStart + 1;
      const tStart = sampleTimes[rStart];
      const tEnd = Math.min(cfg.duration, sampleTimes[rEnd] + step);
      const visDur = Math.max(step, tEnd - tStart);
      const wps = entry.words / visDur;
      // Check blocks that disappear before end (or pop in too briefly at the end of a multi-second scene)
      const disappeared = rEnd < sampleTimes.length - 1;
      if (wps > 4.2 && (disappeared || sampleCount < sampleTimes.length)) {
        speedViolations.push({
          tStart,
          tEnd,
          visDur,
          words: entry.words,
          wps,
          text: entry.text,
        });
      }
    }
  }

  const clipList = Array.from(clipMap.values());
  const safeList = Array.from(safeZoneMap.values());
  const snippet = (s) => (s.length > 56 ? `${s.slice(0, 53)}...` : s);

  for (const v of clipList) {
    const idTag = v.id ? ` (#${v.id})` : '';
    console.log(
      `[READCHECK] CLIPPING t=${v.t.toFixed(2)}s${idTag}: "${snippet(v.text)}" extends outside ${cfg.width}x${cfg.height} (${v.edges.join(', ')}; add data-bleed="1" if intentional)`
    );
  }
  for (const v of safeList) {
    const idTag = v.id ? ` (#${v.id})` : '';
    console.log(
      `[READCHECK] SAFE-ZONE (9:16) t=${v.t.toFixed(2)}s${idTag}: "${snippet(v.text)}" overlaps ${v.zones.join(' & ')} (add data-bleed="1" if decorative)`
    );
  }
  for (const v of speedViolations) {
    console.log(
      `[READCHECK] READ-SPEED t=${v.tStart.toFixed(2)}s..${v.tEnd.toFixed(2)}s: "${snippet(v.text)}" (${v.words} words in ${v.visDur.toFixed(2)}s = ${v.wps.toFixed(1)} wps > 4.2 wps)`
    );
  }

  const totalViolations = clipList.length + safeList.length + speedViolations.length;
  console.log(
    `[READCHECK] Summary: ${sampleTimes.length} samples (0..${cfg.duration}s @ ${step}s), ` +
    `${clipList.length} clipping, ${safeList.length} safe-zone, ${speedViolations.length} read-speed violation(s)`
  );
  return { ok: totalViolations === 0, totalViolations };
}

async function runBlackDetect(mp4Path, allowBlack) {
  if (allowBlack) {
    console.log('[QA] blackdetect: skipped (--allow-black)');
    return [];
  }
  const stderr = await new Promise((resolve, reject) => {
    const ff = spawn(
      'ffmpeg',
      ['-v', 'info', '-i', mp4Path, '-vf', 'blackdetect=d=0.25:pix_th=0.01', '-an', '-f', 'null', '-'],
      { stdio: ['ignore', 'ignore', 'pipe'] }
    );
    let err = '';
    ff.stderr.on('data', (d) => { err += d.toString(); });
    ff.on('close', (code) => {
      if (code === 0) resolve(err);
      else reject(new Error(`ffmpeg blackdetect failed (${code}): ${err.slice(-300)}`));
    });
  });

  const segments = [];
  const rx = /black_start:([0-9.]+)\s+black_end:([0-9.]+)\s+black_duration:([0-9.]+)/g;
  let m;
  while ((m = rx.exec(stderr)) !== null) {
    segments.push({
      start: Number(m[1]),
      end: Number(m[2]),
      duration: Number(m[3]),
    });
  }

  if (segments.length === 0) {
    console.log('[QA] blackdetect: 0 unintended black segments');
  } else {
    console.warn(`[QA] WARN blackdetect: ${segments.length} black segment(s) >= 0.25s detected (pass --allow-black if intentional):`);
    for (const seg of segments) {
      console.warn(`  - black_start=${seg.start.toFixed(2)}s black_end=${seg.end.toFixed(2)}s duration=${seg.duration.toFixed(2)}s`);
    }
  }
  return segments;
}

async function main() {
  const raw = parseArgs(process.argv);
  const contactSheet = raw['contact-sheet'] ? resolve(raw['contact-sheet']) : null;
  const readCheck = Boolean(raw['read-check']);
  if (!raw.html || (!raw.out && !contactSheet && !readCheck)) {
    console.error('Usage: node render.mjs --html scene.html --out out.mp4 [--audio audio.wav] [--aspect 16:9|9:16|1:1] [--width W] [--height H] [--duration 30] [--fps 24] [--workers 4] [--post-grain 0..25] [--allow-black]');
    console.error('   or: node render.mjs --html scene.html --duration 30 --contact-sheet sheet.jpg [--frames 9] [--aspect 16:9|9:16|1:1]');
    console.error('   or: node render.mjs --html scene.html --duration 30 --read-check [--strict] [--aspect 16:9|9:16|1:1]');
    process.exit(1);
  }

  const rawGrain = Number(raw['post-grain']);
  if (!Number.isFinite(rawGrain) || rawGrain < 0 || rawGrain > 25) {
    console.error(`Error: --post-grain must be a number in 0..25 (got ${raw['post-grain']})`);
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
    framesRaw: raw.frames,
    frames: resolveFrameCount(raw.frames, Number(raw.duration)),
    segmentSecRaw: raw['segment-sec'],
    postGrain: Math.round(rawGrain),
    readCheck,
    strict: Boolean(raw.strict),
    allowBlack: Boolean(raw['allow-black']),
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
  if (cfg.readCheck) {
    console.log(`Running --read-check (${cfg.width}x${cfg.height}, 0..${cfg.duration}s)...`);
    const rc = await runReadCheck(chromeBin, htmlUrl, cfg);
    if (!rc.ok && cfg.strict) {
      console.error(`[READCHECK] FAIL (--strict): ${rc.totalViolations} violation(s) found.`);
      process.exit(1);
    }
    if (!cfg.out && !contactSheet) return;
  }

  if (contactSheet) {
    const segs = resolveSegments(cfg.duration, cfg.segmentSecRaw);
    for (let s = 0; s < segs.length; s++) {
      const [t0Seg, t1Seg] = segs[s];
      const segDur = Math.max(0, t1Seg - t0Seg);
      const nFrames = resolveFrameCount(cfg.framesRaw, segDur);
      const [cols, rows] = chooseGrid(nFrames);
      const step = nFrames > 1 ? (segDur / (nFrames - 1)) : segDur;
      const partPath = sheetPathForPart(contactSheet, s, segs.length);
      const partNote = segs.length > 1 ? ` [part ${s + 1}/${segs.length}]` : '';
      console.log(`Rendering ${nFrames}-frame filmstrip${partNote} (${cols}x${rows}, ~${step.toFixed(1)}s step, ${cfg.width}x${cfg.height}, ${t0Seg.toFixed(1)}..${t1Seg.toFixed(1)}s)...`);
      await renderContactSheet(chromeBin, htmlUrl, cfg, partPath, nFrames, t0Seg, t1Seg);
      console.log(`DONE CONTACT SHEET: ${partPath} (${nFrames} frames, ${cols}x${rows}, ~${step.toFixed(1)}s step, ${((Date.now() - t0) / 1000).toFixed(1)}s)`);
    }
    if (segs.length > 1) {
      console.log(`[contact-sheet] Generated ${segs.length} sheets covering 0..${cfg.duration.toFixed(1)}s.`);
    }
    if (!cfg.out) return;
  }

  const totalFrames = Math.round(cfg.duration * cfg.fps);
  const chunkDir = mkdtempSync(join(tmpdir(), 'noslop-chunks-'));
  const perWorker = Math.ceil(totalFrames / cfg.workers);
  const chunkFiles = [];
  const tasks = [];

  const grainNote = cfg.postGrain > 0 ? `, post-grain=${cfg.postGrain}` : '';
  console.log(`Rendering ${totalFrames} frames (${cfg.width}x${cfg.height} @ ${cfg.fps}fps${grainNote}) with ${cfg.workers} workers...`);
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
  await runBlackDetect(cfg.out, cfg.allowBlack);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});

/*
  Ppomo Playtest (PComp, Nov 24) — a small version of the Winter Show piece

  Stand in front of the camera and squeeze the soft Ppomo:
    first squeeze      -> a Ppomo drops onto your head and stays there as you move
    while you squeeze  -> it squishes (harder = more)
    every squeeze      -> it puffs up a little more: cheeks, then belly, then butt
    stop squeezing     -> the air slowly leaks out, so you squeeze again
    fully puffed       -> hearts, then it lets the air out and you can fill it again
    walk away / stop   -> it floats away and the screen waits for the next person
  The squeeze is measured as an AMOUNT (pressure above resting x time), not a count.
  Every squeeze is logged with date, time, amount and peak pressure (S saves a CSV).

  Light on purpose, for an old laptop: the 3D Ppomo is pre-rendered into 24 pictures (sprites/),
  the camera runs at 640x480, and face detection (MediaPipe Face Detector) runs about 10 times a second.

  Run with VS Code Live Server or Netlify (Bluetooth, Web Serial and the camera need https or localhost). Use Chrome.
  Sensor: wireless Ppomo (XIAO, ppomo_squeeze_ble) over Bluetooth, or any board running ppomo_squeeze_amount /
  ppomo_squeeze_ble over USB. Both send one number per line, hPa above resting, 50 per second.
  Sound comes from the computer (sound.js, made in the browser). Browsers only allow it after one click or key
  press on the page, so click the screen once after opening it.
  Playtest feedback (Nov 24) used here: sound for every step, a bigger Ppomo that grows as you squeeze,
  and no chart at the bottom of the playing screen (it is in the debug view, D).
  Keys (for me): B Bluetooth  C USB  Z re-zero  S save CSV  D debug  F fullscreen  R reset  M sound on/off  [ ] volume
                 - = fill faster/slower   , . squeeze threshold lower/higher (shown and remembered in D)
                 hold SPACE = fake squeeze
  Dec 5: BMP280 sensor (reads up to ~+90 hPa above room pressure) and a squeaker in the belly: a squeeze is a short
  spike, every squeeze gives at least one puff step, and the dip below zero after letting go is ignored.
  Written with help from Claude.
*/
import { FilesetResolver, FaceDetector } from 'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/vision_bundle.mjs';
import { createSound } from './sound.js';

// ---------- settings to tune ----------
const RESTING = 1.0;        // hPa below which the squishy counts as untouched (same as the Arduino)
let PRESS_ON = 3.0;         // a squeeze starts above this (hPa)              live: , and .
const PRESS_OFF = 1.5;      // and ends below this
let AMOUNT_FULL = 60;       // hPa·s of squeezing to puff Ppomo all the way     live: - and = (lower = fills faster)
const MIN_STEP = 1 / 12;    // every squeeze puffs at least one step, even a short one. With a squeaker in the belly the
                            // air escapes, so a squeeze is a short spike (small hPa·s) and would hardly fill Ppomo.
// the live values (keys above) are remembered in this browser
try { const t = JSON.parse(localStorage.getItem('ppomo-tune') || '{}'); if (t.on) PRESS_ON = t.on; if (t.full) AMOUNT_FULL = t.full; } catch (e) {}
function saveTune() { try { localStorage.setItem('ppomo-tune', JSON.stringify({ on: PRESS_ON, full: AMOUNT_FULL })); } catch (e) {} }
const LEAK_AFTER = 3000;    // ms without squeezing before air starts leaking out
const LEAK_PER_SEC = 0.06;  // how much puff leaks per second (1 = full)
const END_AFTER = 15000;    // ms without squeezing before Ppomo floats away
const NO_FACE_END = 8000;   // ms without a face before Ppomo floats away
const FRAMES = 24;          // sprites/puff-00.png ... puff-23.png
const SIZE_ON_HEAD = 2.1;   // Ppomo width compared to the face width (playtest: "make Ppomo bigger")
const GROW = 0.7;           // fully puffed, Ppomo is this much bigger again (1 + 0.7 = 1.7x): it grows as you squeeze
const DETECT_EVERY = 100;   // ms between face detections

// ---------- page ----------
const canvas = document.getElementById('view');
const ctx = canvas.getContext('2d');
const video = document.getElementById('cam');
const hint = document.getElementById('hint');
const connectBtn = document.getElementById('connect');
const soundNote = document.getElementById('sound');
const sound = createSound();
window.ppomoSound = sound;                     // for checking in the browser console
let lastStep = 0, leaking = false, bump = 0;  // last puff step heard, whether air is leaking, and a little bounce per step
const STEPS = 12;                              // one "blop" for every 1/12 of a full puff

const sprites = [];
for (let i = 0; i < FRAMES; i++) {
  const img = new Image();
  img.src = `sprites/puff-${String(i).padStart(2, '0')}.png`;
  sprites.push(img);
}

// ---------- state ----------
let delta = 0, maxSeen = 30, lastSample = 0, lastPress = null;
let fakeOn = false, fake = 0;
let pressing = false, press = null;         // the squeeze in progress: { start, amount, peak }
let state = 'idle';                          // idle -> session -> leaving -> idle
let session = { start: 0, last: 0, squeezes: [] };
let puff = 0, shownPuff = 0;                 // 0..1, shownPuff follows puff smoothly
let fullUntil = 0;                           // celebrating until this time
let squish = 0;
let face = null, lastFaceAt = -1e9;          // face box in canvas pixels, smoothed
let pp = { x: 0, y: 0, w: 0, angle: 0, drop: 0, vy: 0, alpha: 1 };   // where Ppomo is drawn
let hearts = [], puffs = [];
let log = [];
let debug = false, fps = 0;
let detector = null, lastDetect = 0;

// ---------- camera + face detector ----------
async function startCamera() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480, facingMode: 'user' }, audio: false });
    video.srcObject = stream;
    await video.play();
  } catch (e) {
    console.log('camera error', e);
  }
}

async function startDetector() {
  const files = await FilesetResolver.forVisionTasks('https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm');
  const options = (delegate) => ({
    baseOptions: {
      modelAssetPath: 'https://storage.googleapis.com/mediapipe-models/face_detector/blaze_face_short_range/float16/1/blaze_face_short_range.tflite',
      delegate,
    },
    runningMode: 'VIDEO',
    minDetectionConfidence: 0.5,
  });
  try { detector = await FaceDetector.createFromOptions(files, options('GPU')); }
  catch (e) { detector = await FaceDetector.createFromOptions(files, options('CPU')); }   // old laptops
}

// the video is drawn mirrored and fitted inside the screen (nothing cut off); this maps a video pixel to the canvas
function videoToCanvas(x, y) {
  const vw = video.videoWidth, vh = video.videoHeight;
  const k = Math.min(canvas.width / vw, canvas.height / vh);
  const ox = (canvas.width - vw * k) / 2, oy = (canvas.height - vh * k) / 2;
  return { x: canvas.width - (ox + x * k), y: oy + y * k, k };
}

function detectFace(now) {
  if (!detector || video.readyState < 2 || now - lastDetect < DETECT_EVERY) return;
  lastDetect = now;
  let res;
  try { res = detector.detectForVideo(video, now); } catch (e) { return; }
  const d = res.detections && res.detections[0];
  if (!d) return;
  const b = d.boundingBox;
  const a = videoToCanvas(b.originX, b.originY), c = videoToCanvas(b.originX + b.width, b.originY + b.height);
  // head roll from the two eyes (keypoints are 0..1 of the video size)
  let angle = 0;
  if (d.keypoints && d.keypoints.length >= 2) {
    const e1 = videoToCanvas(d.keypoints[0].x * video.videoWidth, d.keypoints[0].y * video.videoHeight);
    const e2 = videoToCanvas(d.keypoints[1].x * video.videoWidth, d.keypoints[1].y * video.videoHeight);
    angle = Math.atan2(e2.y - e1.y, e2.x - e1.x);
    if (angle > Math.PI / 2) angle -= Math.PI; else if (angle < -Math.PI / 2) angle += Math.PI;
  }
  const box = { x: Math.min(a.x, c.x), y: a.y, w: Math.abs(c.x - a.x), h: c.y - a.y, angle };
  face = face ? {
    x: lerp(face.x, box.x, 0.5), y: lerp(face.y, box.y, 0.5), w: lerp(face.w, box.w, 0.5),
    h: lerp(face.h, box.h, 0.5), angle: lerp(face.angle, box.angle, 0.4),
  } : box;
  lastFaceAt = now;
}

// ---------- sensor: one number per line, over Bluetooth (wireless Ppomo) or USB (Web Serial) ----------
let lineBuf = '';
function feed(text) {                                   // both connections end up here
  lineBuf += text;
  let i;
  while ((i = lineBuf.indexOf('\n')) >= 0) {
    const v = Number(lineBuf.slice(0, i).trim());
    lineBuf = lineBuf.slice(i + 1);
    if (!Number.isNaN(v) && !fakeOn && fake === 0) sample(zeroed(v));
  }
}

// Re-zero on this side. Pushing the face plug into the sealed body squeezes the air inside, so after closing
// Ppomo the board reads a steady few hPa (or more) even when nobody touches it. A real squeeze rises and falls;
// a closed body just sits there. So: if the reading stays flat for STUCK_MS it becomes the new zero.
// It also follows slow drift while resting, and Z zeroes by hand.
// Below zero is NOT taken as a new zero at once: with a squeaker (or a leaky face) the air goes out while you
// squeeze, so just after you let go the reading dips below zero and then comes back as air leaks in again. Taking
// the dip as zero made that return look like a new squeeze. A dip that stays (flat for STUCK_MS) still becomes zero.
const STUCK_MS = 6000, FLAT_HPA = 0.6;
let base = 0, flatSince = 0, flatRef = 0, zeroNext = true;
function zeroed(raw) {
  const now = performance.now();
  if (zeroNext) { base = raw; zeroNext = false; flatSince = now; flatRef = raw; }
  if (Math.abs(raw - flatRef) > FLAT_HPA) { flatRef = raw; flatSince = now; }
  else if (now - flatSince > STUCK_MS && Math.abs(raw - base) > PRESS_OFF) base = raw;   // stuck high (or low): new zero
  let v = raw - base;
  if (v >= 0 && v < RESTING) base += (raw - base) * 0.01; // follow slow upward drift only while resting
  return Math.max(0, v);                                  // a dip below zero counts as resting
}
function showConnect(show) { connectBtn.hidden = !show; usbBtn.hidden = !show || !('serial' in navigator); }

async function connectSensor(port) {                   // USB
  try {
    port = port || await navigator.serial.requestPort();
    await port.open({ baudRate: 115200 });
    showConnect(false);
    const reader = port.readable.pipeThrough(new TextDecoderStream()).getReader();
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      feed(value);
    }
  } catch (e) {
    console.log('serial', e);
  }
  showConnect(true);
}

const NUS = '6e400001-b5a3-f393-e0a9-e50e24dcca9e';     // Nordic UART service (the XIAO's BLEUart)
const NUS_TX = '6e400003-b5a3-f393-e0a9-e50e24dcca9e';  // the board sends its lines on this one
let bleDevice = null;
async function connectBluetooth() {
  try {
    if (!bleDevice) {
      bleDevice = await navigator.bluetooth.requestDevice({ filters: [{ name: 'Ppomo' }, { services: [NUS] }], optionalServices: [NUS] });
      bleDevice.addEventListener('gattserverdisconnected', () => { showConnect(true); setTimeout(reconnectBluetooth, 1000); });
    }
    const server = await bleDevice.gatt.connect();
    const tx = await (await server.getPrimaryService(NUS)).getCharacteristic(NUS_TX);
    const dec = new TextDecoder();
    tx.addEventListener('characteristicvaluechanged', (e) => feed(dec.decode(e.target.value)));
    await tx.startNotifications();
    showConnect(false);
  } catch (e) {
    console.log('bluetooth', e);
    showConnect(true);
  }
}
async function reconnectBluetooth() {                    // Ppomo went out of range or was switched off: try again
  if (!bleDevice || bleDevice.gatt.connected) return;
  try { await connectBluetooth(); } catch (e) { setTimeout(reconnectBluetooth, 3000); }
  if (!bleDevice.gatt.connected) setTimeout(reconnectBluetooth, 3000);
}

const usbBtn = document.getElementById('usb');
if ('bluetooth' in navigator) {
  connectBtn.textContent = 'Connect Ppomo (Bluetooth)';
  connectBtn.addEventListener('click', () => connectBluetooth());
} else {
  connectBtn.textContent = 'Use Chrome for the sensor';
}
if ('serial' in navigator) {
  navigator.serial.getPorts().then((ports) => { if (ports[0]) connectSensor(ports[0]); });   // a port Chrome already allowed
  navigator.serial.addEventListener('connect', (e) => connectSensor(e.target));
  usbBtn.addEventListener('click', () => connectSensor());
} else {
  usbBtn.hidden = true;
}
addEventListener('pointerdown', () => sound.unlock());   // any click on the page turns sound on

// one pressure reading (hPa above resting)
function sample(v) {
  const now = performance.now();
  const dt = lastSample ? Math.min((now - lastSample) / 1000, 0.1) : 0.02;
  lastSample = now;
  delta = v;
  maxSeen = Math.max(maxSeen, v);

  if (!pressing && v > PRESS_ON) {
    pressing = true;
    press = { start: now, amount: 0, peak: 0, puffAtStart: puff };
    if (state !== 'session') startSession(now);
    sound.squish(Math.min(1, v / 20));
    leaking = false;
  }
  if (pressing) {
    const add = Math.max(0, v - RESTING) * dt;
    press.amount += add;
    press.peak = Math.max(press.peak, v);
    if (now > fullUntil) puff = Math.min(1, puff + add / AMOUNT_FULL);
    const step = Math.floor(puff * STEPS);
    if (step > lastStep && now > fullUntil) { sound.bubble(puff); bump = 1; }
    lastStep = step;
    session.last = now;
    if (puff >= 1 && now > fullUntil) celebrate(now);
    if (v < PRESS_OFF) endPress(now);
  }
}

function endPress(now) {
  pressing = false;
  if (press && now > fullUntil && puff < press.puffAtStart + MIN_STEP) {   // a short spike still gives one step
    puff = Math.min(1, press.puffAtStart + MIN_STEP);
    const step = Math.floor(puff * STEPS);
    if (step > lastStep) { sound.bubble(puff); bump = 1; }
    lastStep = step;
    if (puff >= 1) celebrate(now);
  }
  if (press) lastPress = { amount: press.amount, peak: press.peak };
  if (press && press.amount > 0.05) {
    session.squeezes.push({ t: press.start - session.start, amount: press.amount });
    addLog(press);
    sound.release(Math.min(1, press.amount / (AMOUNT_FULL * 0.3)));
    for (let i = 0; i < 3; i++) puffs.push({ x: pp.x + rand(-0.3, 0.3) * pp.w, y: pp.y - pp.w * 0.35, r: 4, a: 0.8 });
  }
  press = null;
}

// ---------- session ----------
function startSession(now) {
  state = 'session';
  session = { start: now, last: now, squeezes: [] };
  puff = 0; shownPuff = 0; lastStep = 0;
  pp.drop = -1; pp.vy = 0; pp.alpha = 1;           // drops in from above
}

function celebrate(now) {
  fullUntil = now + 3000;
  sound.full();
  for (let i = 0; i < 18; i++) hearts.push({ x: pp.x + rand(-0.5, 0.5) * pp.w, y: pp.y - pp.w * 0.4, vx: rand(-1.5, 1.5), vy: rand(-4, -1.5), a: 1 });
  setTimeout(() => { puff = 0; lastStep = 0; sound.deflate(1.4); }, 3000);   // then it lets all the air out and you can fill it again
}

function update(now, dt) {
  if (fakeOn || fake > 0) {                       // SPACE pretends to squeeze
    fake = fakeOn ? Math.min(fake + 120 * dt, 40) : Math.max(fake - 300 * dt, 0);
    sample(fake);
  } else if (now - lastSample > 200) {
    sample(0);                                    // no sensor data: resting
  }

  if (state === 'session') {
    const quiet = now - session.last;
    if (!pressing && quiet > LEAK_AFTER && now > fullUntil && puff > 0) {
      if (!leaking) { sound.leak(); leaking = true; }
      puff = Math.max(0, puff - LEAK_PER_SEC * dt);
      lastStep = Math.floor(puff * STEPS);
    }
    const faceGone = now - lastFaceAt > NO_FACE_END && lastFaceAt > session.start;
    if (!pressing && (quiet > END_AFTER || faceGone)) { state = 'leaving'; pp.vy = -1; sound.leave(); }
  } else if (state === 'leaving') {
    pp.alpha -= 0.6 * dt;
    if (pp.alpha <= 0) { state = 'idle'; puff = 0; }
  }

  shownPuff += (puff - shownPuff) * Math.min(1, dt * 6);
  bump = Math.max(0, bump - dt * 5);
  squish += ((pressing ? Math.min(1, delta / (maxSeen * 0.8)) : 0) - squish) * Math.min(1, dt * 14);

  // where Ppomo sits: on the head if a face was seen recently, otherwise in the middle of the screen
  const haveFace = face && now - lastFaceAt < 1500;
  const target = haveFace
    ? { x: face.x + face.w / 2, y: face.y - face.h * 0.28, w: face.w * SIZE_ON_HEAD, angle: face.angle }
    : { x: canvas.width / 2, y: canvas.height * 0.62, w: Math.min(canvas.width, canvas.height) * 0.42, angle: 0 };
  // not enough room above the head (the person is close to the top of the picture):
  // first make Ppomo smaller (down to 70% of the face width), and only then let it sit lower
  const RATIO = 0.72 * 1.25;                       // sprite height / width, with room for puffing
  if (haveFace) target.w = Math.max(face.w * 0.7, Math.min(target.w, (target.y - 10) / RATIO));
  target.y = Math.max(target.y, target.w * RATIO + 10);
  const k = pp.w === 0 ? 1 : Math.min(1, dt * 10);
  pp.x = lerp(pp.x, target.x, k); pp.y = lerp(pp.y, target.y, k);
  pp.w = lerp(pp.w, target.w, k); pp.angle = lerp(pp.angle, target.angle, k);
  // the drop: falls from above with a small bounce
  if (state === 'session' && pp.drop < 0) { pp.vy += 6 * dt; pp.drop = Math.min(0, pp.drop + pp.vy * dt); if (pp.drop === 0) { pp.vy = 0; squish = 0.8; sound.land(); } }
  if (state === 'leaving') pp.drop -= 0.6 * dt;
}

// ---------- drawing ----------
function draw(now) {
  const W = canvas.width, H = canvas.height;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = '#2b2833';
  ctx.fillRect(0, 0, W, H);
  if (video.readyState >= 2) {                     // the camera, mirrored, fitted inside the screen
    const vw = video.videoWidth, vh = video.videoHeight, k = Math.min(W / vw, H / vh);
    ctx.save();
    ctx.translate(W, 0); ctx.scale(-1, 1);
    ctx.drawImage(video, (W - vw * k) / 2, (H - vh * k) / 2, vw * k, vh * k);
    ctx.restore();
  }
  if (state !== 'idle') drawPpomo(now);
  drawParticles();
  if (debug && state === 'session') drawTimeline(now);   // playtest: the bottom chart confused people, so it is for me only (D)
  if (debug) drawDebug(now);

  const haveFace = face && now - lastFaceAt < 1500;
  hint.innerHTML = state === 'idle'
    ? (haveFace ? 'Squeeze Ppomo<small>whenever you feel FOMO</small>' : 'Step in front of the camera<small>and squeeze Ppomo</small>')
    : '';
  // a quiet note for whoever sets up the screen: sound needs one click first
  const msg = !sound.running() ? 'Click anywhere to turn on sound' : sound.muted ? 'Sound off (M)' : '';
  if (soundNote.textContent !== msg) soundNote.textContent = msg;
}

function drawPpomo(now) {
  const img = sprites[Math.round(shownPuff * (FRAMES - 1))];
  if (!img.complete || !img.naturalWidth) return;
  const ar = img.naturalHeight / img.naturalWidth;
  // it grows with the air inside, but never past the top of the screen
  const room = (pp.y + pp.drop * canvas.height - 8) / (ar * 1.1);
  const w = Math.max(pp.w, Math.min(pp.w * (1 + GROW * shownPuff), room)), h = w * ar;
  const happy = now < fullUntil ? Math.sin(now / 90) * 0.05 : 0;
  const pop = Math.sin(bump * Math.PI) * 0.07;     // the little bounce on each puff step
  const sx = 1 + 0.16 * squish + happy + pop, sy = 1 - 0.2 * squish - happy + pop;
  ctx.save();
  ctx.globalAlpha = Math.max(0, pp.alpha);
  ctx.translate(pp.x, pp.y + pp.drop * canvas.height);
  ctx.rotate(pp.angle);
  ctx.scale(sx, sy);
  ctx.drawImage(img, -w / 2, -h, w, h);            // anchored at the bottom middle (where it touches the head)
  ctx.restore();
}

function drawParticles() {
  ctx.textAlign = 'center';
  for (const p of hearts) {
    p.x += p.vx; p.y += p.vy; p.vy += 0.05; p.a -= 0.012;
    ctx.globalAlpha = Math.max(0, p.a);
    ctx.fillStyle = '#F29AB2';
    ctx.font = `${Math.round(pp.w * (1 + GROW * shownPuff) * 0.12)}px system-ui`;
    ctx.fillText('♥', p.x, p.y);
  }
  for (const p of puffs) {                           // little air puffs when you let go
    p.y -= 0.8; p.r += 0.6; p.a -= 0.025;
    ctx.globalAlpha = Math.max(0, p.a);
    ctx.fillStyle = '#ffffff';
    ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2); ctx.fill();
  }
  ctx.globalAlpha = 1;
  hearts = hearts.filter((p) => p.a > 0);
  puffs = puffs.filter((p) => p.a > 0);
}

// the record, shown quietly at the bottom: when you squeezed and how much (this session)
function drawTimeline(now) {
  const W = canvas.width, H = canvas.height;
  const x0 = W * 0.2, x1 = W * 0.8, y = H - 28, hMax = 46;
  const span = Math.max(30000, now - session.start);
  ctx.fillStyle = 'rgba(30,28,36,0.45)';
  roundRect(x0 - 14, y - hMax - 30, x1 - x0 + 28, hMax + 44, 12); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.lineWidth = 1;
  ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke();
  const all = session.squeezes.concat(pressing && press ? [{ t: press.start - session.start, amount: press.amount }] : []);
  const maxA = Math.max(10, ...all.map((s) => s.amount));
  ctx.fillStyle = '#F7B5C6';
  for (const s of all) {
    const h = Math.max(3, (s.amount / maxA) * hMax);
    ctx.fillRect(x0 + (s.t / span) * (x1 - x0) - 2, y - h, 4, h);
  }
  ctx.fillStyle = '#fff'; ctx.font = '13px system-ui'; ctx.textAlign = 'left';
  ctx.fillText(`your squeezes · ${mmss(now - session.start)}`, x0, y - hMax - 12);
}

function drawDebug(now) {
  ctx.fillStyle = 'rgba(0,0,0,0.6)'; ctx.fillRect(10, 10, 470, 132);
  ctx.fillStyle = '#fff'; ctx.font = '13px monospace'; ctx.textAlign = 'left';
  ctx.fillText(`fps ${fps.toFixed(0)}  detector ${detector ? 'on' : 'loading'}`, 20, 30);
  ctx.fillText(`delta ${delta.toFixed(1)} hPa  zero ${base.toFixed(1)}  ${pressing ? 'PRESSING' : 'resting'}`, 20, 50);
  ctx.fillText(`puff ${(puff * 100).toFixed(0)}%  state ${state}`, 20, 70);
  ctx.fillText(`face ${face && now - lastFaceAt < 1500 ? 'yes' : 'no'}  log ${log.length}`, 20, 90);
  ctx.fillText(`last squeeze ${lastPress ? `${lastPress.amount.toFixed(1)} hPa·s, peak ${lastPress.peak.toFixed(1)} hPa` : '-'}`, 20, 110);
  ctx.fillText(`PRESS_ON ${PRESS_ON.toFixed(1)} (, .)   AMOUNT_FULL ${AMOUNT_FULL} (- =)`, 20, 130);
  if (face && now - lastFaceAt < 1500) {
    ctx.strokeStyle = '#7fd'; ctx.strokeRect(face.x, face.y, face.w, face.h);
  }
}

// ---------- log ----------
function addLog(p) {
  const d = new Date(), two = (v) => String(v).padStart(2, '0');
  log.push({
    date: `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())}`,
    time: `${two(d.getHours())}:${two(d.getMinutes())}:${two(d.getSeconds())}`,
    amount: p.amount.toFixed(2), peak: p.peak.toFixed(1),
  });
}

function saveCsv() {
  const rows = ['date,time,amount_hPa_s,peak_hPa', ...log.map((e) => `${e.date},${e.time},${e.amount},${e.peak}`)];
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([rows.join('\n')], { type: 'text/csv' }));
  a.download = 'ppomo-playtest.csv';
  a.click();
}

// ---------- keys ----------
addEventListener('keydown', (e) => {
  sound.unlock();
  if (e.code === 'Space') { fakeOn = true; e.preventDefault(); return; }
  const k = e.key.toLowerCase();
  if (k === 'c') connectSensor();
  if (k === 'b') connectBluetooth();
  if (k === 's') saveCsv();
  if (k === 'd') debug = !debug;
  if (k === 'z') zeroNext = true;                 // re-zero now (nobody touching Ppomo)
  if (k === 'm') sound.setMuted(!sound.muted);
  if (k === '-') { AMOUNT_FULL = Math.max(5, AMOUNT_FULL - 5); saveTune(); }       // fills faster
  if (k === '=') { AMOUNT_FULL = Math.min(300, AMOUNT_FULL + 5); saveTune(); }     // fills slower
  if (k === ',') { PRESS_ON = Math.max(PRESS_OFF + 0.5, +(PRESS_ON - 0.5).toFixed(1)); saveTune(); }   // lighter squeezes count
  if (k === '.') { PRESS_ON = Math.min(30, +(PRESS_ON + 0.5).toFixed(1)); saveTune(); }
  if (k === '[') sound.setVolume(sound.volume - 0.1);
  if (k === ']') sound.setVolume(sound.volume + 0.1);
  if (k === 'f') { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen(); }
  if (k === 'r') { state = 'idle'; puff = 0; pressing = false; press = null; }
});
addEventListener('keyup', (e) => { if (e.code === 'Space') { fakeOn = false; e.preventDefault(); } });

// ---------- helpers ----------
function lerp(a, b, t) { return a + (b - a) * t; }
function rand(a, b) { return a + Math.random() * (b - a); }
function mmss(ms) { const s = Math.round(ms / 1000); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; }
function roundRect(x, y, w, h, r) {
  ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
}

// the canvas works at most 1280 px wide and the browser scales it up (lighter on an old laptop)
function resize() {
  const k = Math.min(1, 1280 / innerWidth);
  canvas.width = Math.round(innerWidth * k);
  canvas.height = Math.round(innerHeight * k);
}
addEventListener('resize', resize);
resize();

// ---------- loop ----------
let last = performance.now();
function loop(now) {
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;
  fps = lerp(fps, 1 / Math.max(dt, 0.001), 0.05);
  detectFace(now);
  update(now, dt);
  draw(now);
  requestAnimationFrame(loop);
}
startCamera();
startDetector().catch((e) => console.log('face detector failed to load', e));
requestAnimationFrame(loop);

// noprotect
/*
  ICM Final Project (work in progress): Ppomo Web

  What it is
    The web part of Ppomo, my Winter Show piece. Ppomo is a soft silicone creature you squeeze when you feel FOMO
    (the idea: making what scares us cute makes it lighter to carry). In this sketch you stand in front of the
    camera, and a Ppomo sits on top of your head. Every squeeze of the real Ppomo puffs the screen Ppomo up
    (cheeks, then belly, then the whole body). Fully puffed: hearts and a chime, then it lets the air out.
    Stop squeezing and the air slowly leaks out. Walk away and it floats off, waiting for the next person.
    (Class split for the whole Ppomo: PComp = the device, ICM = this web part, Applications = the play idea.)

  How to use
    1. Click anywhere once (browsers only allow sound after a click).
    2. Allow the camera. Stand so your face is in the picture.
    3. Connect the real Ppomo: "Connect Ppomo (Bluetooth)" button (or the "USB" button with a cable). Use Chrome.
    4. Squeeze Ppomo. No device? Hold SPACE to pretend to squeeze.
    Keys (for the operator): B Bluetooth  C USB  Z re-zero  D debug  F fullscreen  S save CSV  R reset
                             M sound on/off  [ ] volume  - = fill faster/slower  , . squeeze threshold
                             hold SPACE = fake squeeze

  The device sends one number per line, about 50 a second: how many hPa the air inside Ppomo is above resting.
  It comes over Web Bluetooth (Nordic UART service, device name "Ppomo") or Web Serial (115200 baud).

  Works now
    * camera + ml5 FaceMesh: Ppomo sits on the head, follows it and tilts with it
    * Bluetooth and USB connection code, re-zeroing, squeeze detection (amount = pressure x time, every squeeze
      gives at least one puff step), Ppomo drawn with p5 shapes (no image files), drop-in, squish, bounce, grow, hearts,
      leak, float away, sounds (Web Audio), debug view, CSV log of every squeeze
  Not yet / not checked
    * Bluetooth and USB inside the p5 web editor's preview: not checked yet (they worked in the stand-alone page)
    * Ppomo on the shoulders (only the head now)
    * screen design (colours, idle screen, speech bubbles), result photo
    * tuning with many people; frame rate on the show laptop

  Credits
    ml5.js FaceMesh (docs.ml5js.org), p5.js reference, MDN Web Bluetooth / Web Serial / Web Audio API,
    The Coding Train FaceMesh video. Ppomo character design is my own.
*/

// ---------- settings to tune ----------
const RESTING = 1.0;        // hPa below which Ppomo counts as untouched (same as the device)
let PRESS_ON = 3.0;         // a squeeze starts above this (hPa)              live: , and .
const PRESS_OFF = 1.5;      // and ends below this
let AMOUNT_FULL = 60;       // hPa·s of squeezing to puff Ppomo all the way     live: - and = (lower = fills faster)
const MIN_STEP = 1 / 12;    // every squeeze puffs at least one step, even a short one (the squeaker lets air out)
try { const t = JSON.parse(localStorage.getItem('ppomo-tune') || '{}'); if (t.on) PRESS_ON = t.on; if (t.full) AMOUNT_FULL = t.full; } catch (e) {}
function saveTune() { try { localStorage.setItem('ppomo-tune', JSON.stringify({ on: PRESS_ON, full: AMOUNT_FULL })); } catch (e) {} }
const LEAK_AFTER = 3000;    // ms without squeezing before air starts leaking out
const LEAK_PER_SEC = 0.06;  // how much puff leaks per second (1 = full)
const END_AFTER = 15000;    // ms without squeezing before Ppomo floats away
const NO_FACE_END = 8000;   // ms without a face before Ppomo floats away
const SIZE_ON_HEAD = 2.1;   // Ppomo width compared to the face width
const GROW = 0.7;           // fully puffed, Ppomo is 1.7x bigger
const STEPS = 12;           // one "blop" for every 1/12 of a full puff
const HEAD_ABOVE = 0.18;    // the top of the head is this much (x face height) above FaceMesh's forehead point

// ---------- state ----------
let cam, faceMesh, faces = [];
let sound;
let connectBtn, usbBtn;
let lastStep = 0, leaking = false, bump = 0;
let delta = 0, maxSeen = 30, lastSample = 0, lastPress = null;
let fakeOn = false, fake = 0;
let pressing = false, press = null;              // the squeeze in progress: { start, amount, peak, puffAtStart }
let state = 'idle';                               // idle -> session -> leaving -> idle
let session = { start: 0, last: 0, squeezes: [] };
let puff = 0, shownPuff = 0;                      // 0..1, shownPuff follows puff smoothly
let fullUntil = 0;
let squish = 0;
let face = null, lastFaceAt = -1e9;               // face box in canvas pixels, smoothed
let pp = { x: 0, y: 0, w: 0, angle: 0, drop: 0, vy: 0, alpha: 1 };
let hearts = [], puffs = [];
let squeezeLog = [];
let debug = false, fps = 0, lastT = 0;

function preload() {
  faceMesh = ml5.faceMesh({ maxFaces: 1, refineLandmarks: false, flipped: false });
}

function setup() {
  createCanvas(windowWidth, windowHeight);
  pixelDensity(1);                                // lighter on an old laptop
  cam = createCapture(VIDEO);
  cam.size(640, 480);
  cam.hide();
  faceMesh.detectStart(cam, (r) => { faces = r; readFace(); });
  sound = createSound();

  connectBtn = createButton('Connect Ppomo (Bluetooth)').id('connect').class('conn');
  usbBtn = createButton('USB').id('usb').class('conn');
  if ('bluetooth' in navigator) connectBtn.mousePressed(() => connectBluetooth());
  else connectBtn.html('Use Chrome for the sensor');
  if ('serial' in navigator) {
    navigator.serial.getPorts().then((ports) => { if (ports[0]) connectSensor(ports[0]); });   // a port Chrome already allowed
    navigator.serial.addEventListener('connect', (e) => connectSensor(e.target));
    usbBtn.mousePressed(() => connectSensor());
  } else usbBtn.hide();
  lastT = performance.now();
}

function windowResized() { resizeCanvas(windowWidth, windowHeight); }

// ---------- face (ml5 FaceMesh) ----------
// the video is drawn mirrored and fitted inside the canvas (nothing cut off); this maps a video pixel to the canvas
function videoToCanvas(x, y) {
  const vw = cam.width, vh = cam.height;
  const k = Math.min(width / vw, height / vh);
  const ox = (width - vw * k) / 2, oy = (height - vh * k) / 2;
  return { x: width - (ox + x * k), y: oy + y * k, k };
}

function readFace() {
  const f = faces[0];
  if (!f || !f.box) return;
  const b = f.box;
  const a = videoToCanvas(b.xMin, b.yMin), c = videoToCanvas(b.xMax, b.yMax);
  // head roll from the outer corners of the two eyes (FaceMesh points 33 and 263)
  const e1 = videoToCanvas(f.keypoints[33].x, f.keypoints[33].y);
  const e2 = videoToCanvas(f.keypoints[263].x, f.keypoints[263].y);
  let angle = Math.atan2(e2.y - e1.y, e2.x - e1.x);
  if (angle > Math.PI / 2) angle -= Math.PI; else if (angle < -Math.PI / 2) angle += Math.PI;
  const box = { x: Math.min(a.x, c.x), y: a.y, w: Math.abs(c.x - a.x), h: c.y - a.y, angle };
  face = face ? {
    x: lerp(face.x, box.x, 0.5), y: lerp(face.y, box.y, 0.5), w: lerp(face.w, box.w, 0.5),
    h: lerp(face.h, box.h, 0.5), angle: lerp(face.angle, box.angle, 0.4),
  } : box;
  lastFaceAt = performance.now();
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

// Re-zero on this side. Closing the sealed body squeezes the air inside, so the device can read a steady few hPa
// even when nobody touches it. A real squeeze rises and falls; a closed body just sits there. So a reading that
// stays flat for STUCK_MS becomes the new zero. It also follows slow drift while resting, and Z zeroes by hand.
// A dip below zero (air coming back in through the squeaker after letting go) counts as resting.
const STUCK_MS = 6000, FLAT_HPA = 0.6;
let base = 0, flatSince = 0, flatRef = 0, zeroNext = true;
function zeroed(raw) {
  const now = performance.now();
  if (zeroNext) { base = raw; zeroNext = false; flatSince = now; flatRef = raw; }
  if (Math.abs(raw - flatRef) > FLAT_HPA) { flatRef = raw; flatSince = now; }
  else if (now - flatSince > STUCK_MS && Math.abs(raw - base) > PRESS_OFF) base = raw;   // stuck high (or low): new zero
  const v = raw - base;
  if (v >= 0 && v < RESTING) base += (raw - base) * 0.01;  // follow slow upward drift only while resting
  return Math.max(0, v);
}
function showConnect(show) {
  if (show) connectBtn.show(); else connectBtn.hide();
  if (show && 'serial' in navigator) usbBtn.show(); else usbBtn.hide();
}

async function connectSensor(port) {                    // USB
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

// ---------- one pressure reading (hPa above resting) ----------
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
    for (let i = 0; i < 3; i++) puffs.push({ x: pp.x + random(-0.3, 0.3) * pp.w, y: pp.y - pp.w * 0.35, r: 4, a: 0.8 });
  }
  press = null;
}

// ---------- session ----------
function startSession(now) {
  state = 'session';
  session = { start: now, last: now, squeezes: [] };
  puff = 0; shownPuff = 0; lastStep = 0;
  pp.drop = -1; pp.vy = 0; pp.alpha = 1;            // drops in from above
}

function celebrate(now) {
  fullUntil = now + 3000;
  sound.full();
  for (let i = 0; i < 18; i++) hearts.push({ x: pp.x + random(-0.5, 0.5) * pp.w, y: pp.y - pp.w * 0.4, vx: random(-1.5, 1.5), vy: random(-4, -1.5), a: 1 });
  setTimeout(() => { puff = 0; lastStep = 0; sound.deflate(1.4); }, 3000);   // then it lets all the air out
}

function update(now, dt) {
  if (fakeOn || fake > 0) {                        // SPACE pretends to squeeze
    fake = fakeOn ? Math.min(fake + 120 * dt, 40) : Math.max(fake - 300 * dt, 0);
    sample(fake);
  } else if (now - lastSample > 200) {
    sample(0);                                     // no sensor data: resting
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
    ? { x: face.x + face.w / 2, y: face.y - face.h * HEAD_ABOVE, w: face.w * SIZE_ON_HEAD, angle: face.angle }
    : { x: width / 2, y: height * 0.62, w: Math.min(width, height) * 0.42, angle: 0 };
  // not enough room above the head: first make Ppomo smaller (down to 70% of the face width), then let it sit lower
  const RATIO = 0.72 * 1.25;                        // Ppomo height / width, with room for puffing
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
function draw() {
  const now = performance.now();
  const dt = Math.min(0.05, (now - lastT) / 1000);
  lastT = now;
  fps = lerp(fps, 1 / Math.max(dt, 0.001), 0.05);
  update(now, dt);

  background('#2b2833');
  if (cam.loadedmetadata || cam.width > 0) {       // the camera, mirrored, fitted inside the canvas
    const vw = cam.width, vh = cam.height, kk = Math.min(width / vw, height / vh);
    push();
    translate(width, 0); scale(-1, 1);
    image(cam, (width - vw * kk) / 2, (height - vh * kk) / 2, vw * kk, vh * kk);
    pop();
  }
  if (state !== 'idle') drawPpomo(now);
  drawParticles();
  if (debug && state === 'session') drawTimeline(now);
  if (debug) drawDebug(now);
  drawHint(now);
}

function drawPpomo(now) {
  const ar = 0.72;                                  // Ppomo height / width
  // it grows with the air inside, but never past the top of the screen
  const room = (pp.y + pp.drop * height - 8) / (ar * 1.1);
  const w = Math.max(pp.w, Math.min(pp.w * (1 + GROW * shownPuff), room)), h = w * ar;
  const happy = now < fullUntil ? Math.sin(now / 90) * 0.05 : 0;
  const popAmt = Math.sin(bump * Math.PI) * 0.07;      // the little bounce on each puff step
  const sx = 1 + 0.16 * squish + happy + popAmt, sy = 1 - 0.2 * squish - happy + popAmt;
  push();
  drawingContext.globalAlpha = Math.max(0, pp.alpha);
  translate(pp.x, pp.y + pp.drop * height);
  rotate(pp.angle);
  scale(sx, sy);
  drawPpomoShape(w, h, shownPuff);                 // anchored at the bottom middle (where it touches the head)
  drawingContext.globalAlpha = 1;
  pop();
}

// Ppomo made of p5 shapes. (0, 0) is the bottom middle. p = how puffed (0..1): cheeks first, then belly, then the whole body
function drawPpomoShape(w, h, p) {
  const cheek = constrain(p * 3, 0, 1), belly = constrain(p * 3 - 1, 0, 1), round = constrain(p * 3 - 2, 0, 1);
  const bw = w * (0.86 + 0.14 * round), bh = h * (0.9 + 0.1 * round);
  noStroke();
  fill('#E89AAF');                                  // feet
  ellipse(-w * 0.2, -h * 0.05, w * 0.22, h * 0.13);
  ellipse(w * 0.2, -h * 0.05, w * 0.22, h * 0.13);
  fill('#F7B5C6');                                  // body
  ellipse(0, -bh / 2, bw, bh);
  ellipse(-bw * 0.3, -bh * 0.9, w * 0.2, h * 0.22); // ears
  ellipse(bw * 0.3, -bh * 0.9, w * 0.2, h * 0.22);
  fill('#FAC6D3');                                  // belly
  ellipse(0, -h * 0.24, w * (0.42 + 0.26 * belly), h * (0.26 + 0.18 * belly));
  fill('#FFF6EC');                                  // face plate
  ellipse(0, -h * 0.62, w * 0.5, h * 0.36);
  fill(242, 154, 178, 150 + 100 * cheek);           // cheeks
  ellipse(-w * 0.16, -h * 0.55, w * (0.07 + 0.07 * cheek), h * (0.05 + 0.05 * cheek));
  ellipse(w * 0.16, -h * 0.55, w * (0.07 + 0.07 * cheek), h * (0.05 + 0.05 * cheek));
  fill('#3C3A46');                                  // eyes and nose
  ellipse(-w * 0.1, -h * 0.66, w * 0.045, h * 0.075);
  ellipse(w * 0.1, -h * 0.66, w * 0.045, h * 0.075);
  ellipse(0, -h * 0.6, w * 0.025, h * 0.02);
  noFill(); stroke('#3C3A46'); strokeWeight(Math.max(1.5, w * 0.012));   // the "w" mouth
  arc(-w * 0.022, -h * 0.57, w * 0.044, h * 0.05, 0, PI);
  arc(w * 0.022, -h * 0.57, w * 0.044, h * 0.05, 0, PI);
}

function drawParticles() {
  push();
  textAlign(CENTER, BASELINE);
  noStroke();
  for (const p of hearts) {
    p.x += p.vx; p.y += p.vy; p.vy += 0.05; p.a -= 0.012;
    fill(242, 154, 178, Math.max(0, p.a) * 255);
    textSize(Math.max(8, Math.round(pp.w * (1 + GROW * shownPuff) * 0.12)));
    text('♥', p.x, p.y);
  }
  for (const p of puffs) {                          // little air puffs when you let go
    p.y -= 0.8; p.r += 0.6; p.a -= 0.025;
    fill(255, Math.max(0, p.a) * 255);
    circle(p.x, p.y, p.r * 2);
  }
  pop();
  hearts = hearts.filter((p) => p.a > 0);
  puffs = puffs.filter((p) => p.a > 0);
}

function drawHint(now) {
  const haveFace = face && now - lastFaceAt < 1500;
  push();
  noStroke(); textAlign(CENTER, TOP);
  drawingContext.shadowColor = 'rgba(0,0,0,0.45)'; drawingContext.shadowBlur = 12;
  if (state === 'idle') {
    const big = constrain(width * 0.04, 22, 48);
    fill(255); textStyle(BOLD); textSize(big);
    text(haveFace ? 'Squeeze Ppomo' : 'Step in front of the camera', width / 2, height * 0.05);
    textStyle(NORMAL); textSize(big * 0.45);
    text(haveFace ? 'whenever you feel FOMO' : 'and squeeze Ppomo', width / 2, height * 0.05 + big * 1.3);
  }
  // a quiet note for whoever sets up the screen: sound needs one click first
  const msg = !sound.running() ? 'Click anywhere to turn on sound' : sound.muted ? 'Sound off (M)' : '';
  if (msg) { textAlign(LEFT, BOTTOM); textSize(14); fill(255, 220); text(msg, 16, height - 16); }
  pop();
}

// the record (debug view only: the bottom chart confused playtesters): when you squeezed and how much
function drawTimeline(now) {
  const x0 = width * 0.2, x1 = width * 0.8, y = height - 28, hMax = 46;
  const span = Math.max(30000, now - session.start);
  push();
  noStroke(); fill(30, 28, 36, 115);
  rect(x0 - 14, y - hMax - 30, x1 - x0 + 28, hMax + 44, 12);
  stroke(255, 128); strokeWeight(1); line(x0, y, x1, y);
  const all = session.squeezes.concat(pressing && press ? [{ t: press.start - session.start, amount: press.amount }] : []);
  const maxA = Math.max(10, ...all.map((s) => s.amount));
  noStroke(); fill('#F7B5C6');
  for (const s of all) {
    const hh = Math.max(3, (s.amount / maxA) * hMax);
    rect(x0 + (s.t / span) * (x1 - x0) - 2, y - hh, 4, hh);
  }
  fill(255); textSize(13); textAlign(LEFT, BASELINE);
  text(`your squeezes · ${mmss(now - session.start)}`, x0, y - hMax - 12);
  pop();
}

function drawDebug(now) {
  push();
  noStroke(); fill(0, 153); rect(10, 10, 470, 132);
  fill(255); textFont('monospace'); textSize(13); textAlign(LEFT, BASELINE);
  text(`fps ${fps.toFixed(0)}  facemesh ${faces.length ? 'face' : 'no face'}`, 20, 30);
  text(`delta ${delta.toFixed(1)} hPa  zero ${base.toFixed(1)}  ${pressing ? 'PRESSING' : 'resting'}`, 20, 50);
  text(`puff ${(puff * 100).toFixed(0)}%  state ${state}`, 20, 70);
  text(`face ${face && now - lastFaceAt < 1500 ? 'yes' : 'no'}  log ${squeezeLog.length}`, 20, 90);
  text(`last squeeze ${lastPress ? `${lastPress.amount.toFixed(1)} hPa·s, peak ${lastPress.peak.toFixed(1)} hPa` : '-'}`, 20, 110);
  text(`PRESS_ON ${PRESS_ON.toFixed(1)} (, .)   AMOUNT_FULL ${AMOUNT_FULL} (- =)`, 20, 130);
  if (face && now - lastFaceAt < 1500) { noFill(); stroke(119, 255, 221); rect(face.x, face.y, face.w, face.h); }
  pop();
}

// ---------- log ----------
function addLog(p) {
  const d = new Date(), two = (v) => String(v).padStart(2, '0');
  squeezeLog.push({
    date: `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())}`,
    time: `${two(d.getHours())}:${two(d.getMinutes())}:${two(d.getSeconds())}`,
    amount: p.amount.toFixed(2), peak: p.peak.toFixed(1),
  });
}

function saveCsv() {
  const rows = ['date,time,amount_hPa_s,peak_hPa', ...squeezeLog.map((e) => `${e.date},${e.time},${e.amount},${e.peak}`)];
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([rows.join('\n')], { type: 'text/csv' }));
  a.download = 'ppomo-log.csv';
  a.click();
}

// ---------- mouse + keys ----------
function mousePressed() { sound.unlock(); }          // any click turns sound on

function keyPressed() {
  sound.unlock();
  if (key === ' ') { fakeOn = true; return false; }
  const k = key.toLowerCase();
  if (k === 'c') connectSensor();
  if (k === 'b') connectBluetooth();
  if (k === 's') saveCsv();
  if (k === 'd') debug = !debug;
  if (k === 'z') zeroNext = true;                  // re-zero now (nobody touching Ppomo)
  if (k === 'm') sound.setMuted(!sound.muted);
  if (k === '-') { AMOUNT_FULL = Math.max(5, AMOUNT_FULL - 5); saveTune(); }       // fills faster
  if (k === '=') { AMOUNT_FULL = Math.min(300, AMOUNT_FULL + 5); saveTune(); }     // fills slower
  if (k === ',') { PRESS_ON = Math.max(PRESS_OFF + 0.5, +(PRESS_ON - 0.5).toFixed(1)); saveTune(); }
  if (k === '.') { PRESS_ON = Math.min(30, +(PRESS_ON + 0.5).toFixed(1)); saveTune(); }
  if (k === '[') sound.setVolume(sound.volume - 0.1);
  if (k === ']') sound.setVolume(sound.volume + 0.1);
  if (k === 'f') fullscreen(!fullscreen());
  if (k === 'r') { state = 'idle'; puff = 0; pressing = false; press = null; }
}
function keyReleased() { if (key === ' ') { fakeOn = false; return false; } }

// ---------- helpers ----------
function mmss(ms) { const s = Math.round(ms / 1000); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; }

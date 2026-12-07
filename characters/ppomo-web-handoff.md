# Ppomo web: handoff brief (for redesigning the playtest web page)

## 1. What Ppomo is (short)
Ppomo is a soft, squishy creature for kids (a physical computing project, final crit **Tue Dec 8**, then a Winter Show Dec 18–19).
- **Body:** cast silicone (Ecoflex 00-30, pink), hollow and sealed, with a small squeaker in the belly.
- **Face module:** a 3D-printed plug in the face. It holds a Seeed XIAO nRF52840 (Bluetooth), a small LiPo battery and a BMP280 pressure sensor. When you squeeze Ppomo, the air pressure inside rises; the board sends that pressure to the computer over Bluetooth.
- **The screen (this web page):** a webcam "mirror". When someone squeezes the real Ppomo, a 3D Ppomo drops onto **their head** on screen. Every squeeze puffs it up (cheeks → belly → butt), with sounds. Fully puffed → hearts and a chime, then it lets the air out. Stop squeezing → it slowly leaks; walk away → it floats off and waits for the next person.
- Tagline used now: **"Squeeze Ppomo — whenever you feel FOMO"**.

## 2. How the page works (do not break this)
- Plain static site: `index.html`, `style.css`, `main.js` (ES module), `sound.js`, `sprites/puff-00.png … puff-23.png`. No build step. Runs in **Chrome** on an old laptop; served from Netlify (https) or localhost (Web Bluetooth, Web Serial and the camera need https or localhost).
- **Sensor input:** one number per line = hPa above resting, about 50 lines/s. Via **Web Bluetooth** (Nordic UART service, device name "Ppomo") or **Web Serial** (115200 baud). All data goes through `feed()` → `zeroed()` → `sample(v)`.
- **Face tracking:** MediaPipe Tasks Vision `FaceDetector` (blaze_face_short_range) from jsdelivr/Google storage, ~10 detections/s, camera 640×480, drawn mirrored onto a full-screen `<canvas id="view">` (canvas max 1280 px wide for speed).
- **Ppomo drawing:** pre-rendered sprites (417×297 PNG, transparent), frame = puff level 0..1 → 24 frames. Anchored at bottom-middle on top of the head (`drawPpomo`). Squish/bounce/grow are canvas scales.
- **State machine:** `idle` → (first squeeze) `session` → (15 s quiet or no face 8 s) `leaving` → `idle`.
- **Sound:** `sound.js`, all made with Web Audio (no files). Functions: `squish, bubble(p), release, land, full, deflate, leak, leave`. Needs one click/key first (`sound.unlock()`).
- **Keys (operator only):** B Bluetooth · C USB · Z re-zero · D debug panel · F fullscreen · S save CSV · R reset · M mute · [ ] volume · - = fill faster/slower · , . squeeze threshold · **hold SPACE = fake squeeze** (use this to test without hardware).

### Must keep working exactly as now
- Everything in the "sensor" section (`feed`, `zeroed`, `connectBluetooth`, `reconnectBluetooth`, `connectSensor`), `sample`, `endPress`, `celebrate` timing, the tuning values and the keys.
- Face detection + mirrored video mapping (`videoToCanvas`).
- Light on CPU: no heavy libraries, no live 3D, no big videos. Keep 60 fps on an old laptop. Google Fonts are fine (the page already needs internet).
- Text on screen in **English**.

## 3. What to build now (visual redesign — proposed direction, adjust freely)
Goal: someone walking by understands "squeeze it" at once; every squeeze feels cute and clear; filling it up feels like a reward.
1. **One look:** pastel colors matching the pink silicone body and cream face (e.g. pink `#F7B5C6`, deep pink `#F29AB2`, cream `#FFF6EC`, dark text `#3C3A46`). Rounded friendly font (e.g. Fredoka or Baloo 2 from Google Fonts). The camera image sits inside a **rounded frame**; the area outside the frame is a soft pastel background (no black bars).
2. **Idle / attract screen (nobody playing):** a big Ppomo (use a sprite) gently bobbing in the middle, a speech bubble "Squeeze me!" and a small looping "hand squeezing" icon or animation. When a face is seen: "Squeeze Ppomo" + "whenever you feel FOMO".
3. **While squeezing:** a short speech bubble next to Ppomo that changes with puff level (e.g. "puff!" → "more!" → "almost!"). Replace the white circle "air puffs" with nicer sparkly bubbles. (Optional, only if it stays simple: a tiny 12-dot puff meter above Ppomo. The old bottom chart confused playtesters and must stay hidden.)
4. **Fully puffed:** drawn hearts + stars burst (not the `♥` text glyph), big "Ppomo is full!" text for the 3 s celebration.
5. **Operator UI:** connect buttons and the "click to turn on sound" note small, rounded, in a corner; they still hide when connected.
Check: hold SPACE to fake squeezes and walk through idle → session → full → leaving. Check fullscreen (F) at 1280×720 and 1920×1080.

## 4. Final 3D model (for a live three.js Ppomo with real squash)
The current page uses **pre-rendered sprites** of an older model (v6 concept). The final, as-built Ppomo is the cast silicone body with the **v5.1 face plate** (classic face: small dot eyes, little nose, "w" mouth; cream plate with a 2 mm rounded rim over the pink silicone). Files are in `ppomo-final-3d/`:

| File | What |
|---|---|
| `ppomo-final-light.glb` | **use this on the web**: ~47k triangles, 0.85 MB. 3 meshes/materials: `body` (pink #F7B5C6), `faceplate` (cream #FFF6EC), `features` (dark #3C3A46) |
| `ppomo-final.glb` | full resolution (~216k triangles, 3.9 MB), same 3 parts |
| `ppomo-final-body.stl`, `-faceplate.stl`, `-features.stl` | same parts in **mm**, body frame (z up, face toward −y) |
| `ppomo-final-preview.png` | how the light GLB looks in three.js (front, 3/4) |
| `make_ppomo_final_3d.py` | the script that made them |
| `ppomo-v6.html` | the old concept model page (three.js, SDF). Reference only: it shows where the **puff regions** are (cheek pouches at the lower sides of the face, belly underneath, two butt lobes at the rear) and the order cheeks → belly → butt |

GLB frame: **metres, y up, the face looks toward +z**, bottom at y = 0. Size 74.8 mm wide (x), 52.2 mm tall (y), ~112 mm long (z) — scale it up in the scene. Body mesh is watertight; the face plate sits on the front (its rim is ~2 mm proud of the silicone).

### Ideas for live squash (replace the sprites)
- Load `ppomo-final-light.glb` with `GLTFLoader`; put it on the head with the same anchor as `drawPpomo` (bottom-middle on top of the face box). Use a transparent three.js canvas over the video, or draw the video as a texture.
- **Squish while squeezing:** vertex shader (or CPU per frame on ~30k vertices) that squashes y and bulges x/z, strength = `squish` (0..1, already computed in `update`), with a spring (overshoot/wobble) on release. Keep the face plate + features rigid-ish (move them with the body surface but don't stretch them much).
- **Puff = inflation by region:** push vertices outward along their normals with weights from soft spheres at the cheeks, belly, butt; driven by `shownPuff` (0..1) in the same order the sprites used (cheeks first, then belly, then butt). Also the whole body can grow (`GROW`).
- Jiggle on each puff step (`bump`), on landing, and the 3 s celebration wobble (`fullUntil`).
- Keep it fast on an old laptop: one light GLB, `MeshStandardMaterial` or `MeshToonMaterial`, no shadows or a cheap blob shadow, devicePixelRatio capped at 1–1.5. Fall back to the sprites if WebGL fails.

## 5. Firmware on the board (already uploaded and working — do NOT change it)
Board: Seeed XIAO nRF52840 + BMP280, battery powered, **wireless**. The page talks to it over **Web Bluetooth**; USB is only a backup.
- **Bluetooth:** device name `Ppomo`, Nordic UART Service `6e400001-b5a3-f393-e0a9-e50e24dcca9e`, data on TX characteristic `6e400003-b5a3-f393-e0a9-e50e24dcca9e` (notifications).
- **USB (backup):** Web Serial, **115200 baud**.
- **Format (both):** one number per line, text, e.g. `0.0\n`, `12.4\n`. It is **hPa ABOVE resting pressure** (already zeroed on the board), **not** absolute pressure (not `1015.2`). No labels. About **50 lines per second**. Typical squeeze: 3–40 hPa; a very hard squeeze stops near +90 (sensor limit).
- A squeaker in the belly lets air out, so a squeeze is a **short spike** and the value dips a little below 0 after letting go. `zeroed()`, `sample()` and `endPress()` in main.js already handle all of this — reuse them as they are.

```cpp
/*
  Ppomo squeeze amount, WIRELESS, BMP280 version (Seeed XIAO nRF52840 / nRF52840 Plus + Adafruit BMP280)

  Same as ppomo_squeeze_ble, but the pressure sensor is a BMP280 instead of the MPRLS. The BMP280 has no air
  port: the whole board sits in Ppomo's air (just behind the face module's cap, on short wires).
  It reads up to 1100 hPa, so about +90 hPa above normal air: a very hard squeeze stops there (no damage).

  Same numbers as the wired version: one line = how hard Ppomo is squeezed, in hPa above resting air
  ("12.4"), 50 times a second. They go out two ways at once:
    * Bluetooth: the board shows up as "Ppomo" (Nordic UART service). The playtest page connects with the
      "Bluetooth" button (Chrome).
    * USB: the same lines on the USB serial port, so the page's "USB" button and the Serial Monitor work too.

  Wiring (4 wires; leave the BMP280's other pins empty):
    BMP280 VIN -> 3V3   GND -> GND   SDI (SDA) -> D4   SCK (SCL) -> D5
    (with a STEMMA QT cable: red -> 3V3, black -> GND, blue -> D4, yellow -> D5)
  Battery: red -> BAT+, black -> BAT- (pads under the XIAO). It charges whenever USB-C is plugged in.

  Arduino IDE setup (once):
    1. File > Preferences > Additional boards manager URLs:
         https://files.seeedstudio.com/arduino/package_seeeduino_boards_index.json
    2. Boards Manager: install "Seeed nRF52 Boards" (NOT the "mbed-enabled" one: that one has no Bluefruit).
    3. Tools > Board: "Seeed XIAO nRF52840 Plus" if it is listed, otherwise "Seeed XIAO nRF52840".
    4. Library Manager: install "Adafruit BMP280 Library" (say yes to its extra libraries).
  Uploading: if the port disappears, double-tap the tiny reset button; the board shows up as a USB drive and
  the upload goes through.

  Don't squeeze Ppomo for the first second after power on: it learns the resting pressure.
  LED: blue blinks while waiting for Bluetooth, steady blue when connected; red = squeezed;
       fast red blinking = sensor not found (check the 4 wires).
  Written with help from Claude.
*/
#include <bluefruit.h>
#include <Wire.h>
#include <Adafruit_BMP280.h>

Adafruit_BMP280 bmp;              // I2C

// one reading in hPa (the library gives pascals)
float readHPa() { return bmp.readPressure() / 100.0; }
BLEUart bleuart;

const unsigned long PERIOD = 20;  // ms between readings (50 per second)
const float RESTING = 1.0;        // hPa: below this Ppomo counts as untouched
const float DRIFT = 0.01;         // how fast the resting value follows slow changes (warm hands, weather)

float rest = 0;
unsigned long nextRead = 0;

// the XIAO's LEDs are lit when the pin is LOW
void led(int pin, bool on) { digitalWrite(pin, on ? LOW : HIGH); }

void setup() {
  Serial.begin(115200);
  pinMode(LED_RED, OUTPUT); pinMode(LED_BLUE, OUTPUT); pinMode(LED_GREEN, OUTPUT);
  led(LED_RED, false); led(LED_BLUE, false); led(LED_GREEN, false);

  // Adafruit boards answer at 0x77, many cheap boards at 0x76: try both
  if (!bmp.begin(0x77) && !bmp.begin(0x76)) {
    while (true) {
      Serial.println("BMP280 not found. Check VIN->3V3, GND->GND, SDI->D4, SCK->D5");
      led(LED_RED, true); delay(100); led(LED_RED, false); delay(100);
    }
  }
  // fast and smooth enough for 50 readings a second: x8 pressure oversampling, light filter, no pause
  bmp.setSampling(Adafruit_BMP280::MODE_NORMAL, Adafruit_BMP280::SAMPLING_X1, Adafruit_BMP280::SAMPLING_X8,
                  Adafruit_BMP280::FILTER_X2, Adafruit_BMP280::STANDBY_MS_1);
  delay(100);
  float sum = 0;                  // learn the resting pressure (about 1 second)
  for (int i = 0; i < 20; i++) { sum += readHPa(); delay(50); }
  rest = sum / 20;

  Bluefruit.begin();
  Bluefruit.setTxPower(4);
  Bluefruit.setName("Ppomo");
  Bluefruit.autoConnLed(true);    // blue LED: blinking = waiting, on = connected
  bleuart.begin();
  Bluefruit.Advertising.addFlags(BLE_GAP_ADV_FLAGS_LE_ONLY_GENERAL_DISC_MODE);
  Bluefruit.Advertising.addTxPower();
  Bluefruit.Advertising.addService(bleuart);
  Bluefruit.ScanResponse.addName();
  Bluefruit.Advertising.restartOnDisconnect(true);
  Bluefruit.Advertising.setInterval(32, 244);
  Bluefruit.Advertising.setFastTimeout(30);
  Bluefruit.Advertising.start(0);  // advertise forever
}

void loop() {
  if (millis() < nextRead) return;
  nextRead = millis() + PERIOD;

  float hPa = readHPa();
  if (isnan(hPa)) return;
  float delta = hPa - rest;
  if (delta < RESTING) rest += (hPa - rest) * DRIFT;   // only follow drift while nobody squeezes
  led(LED_RED, delta > RESTING);

  String line = String(delta, 1) + "\n";
  Serial.print(line);
  if (Bluefruit.connected()) bleuart.print(line);
}
```

## 6. Current code (complete)

### playtest/index.html
```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Ppomo Playtest</title>
    <link rel="stylesheet" href="style.css" />
  </head>
  <body>
    <canvas id="view"></canvas>
    <div id="hint"></div>
    <button id="connect" type="button">Connect Ppomo (Bluetooth)</button>
    <button id="usb" type="button">USB</button>
    <div id="sound"></div>
    <video id="cam" playsinline muted></video>
    <script type="module" src="main.js"></script>
  </body>
</html>
```

### playtest/style.css
```css
html, body { margin: 0; height: 100%; overflow: hidden; background: #2b2833; font-family: system-ui, sans-serif; }
#view { position: fixed; inset: 0; width: 100vw; height: 100vh; display: block; }
#cam { display: none; }
#hint { position: fixed; left: 0; right: 0; top: 5vh; text-align: center; color: #fff; pointer-events: none;
        font-size: clamp(22px, 4vw, 48px); font-weight: 600; text-shadow: 0 2px 12px rgba(0,0,0,.45); transition: opacity .4s; }
#hint small { display: block; font-size: .45em; font-weight: 400; opacity: .9; margin-top: .4em; }
#connect { position: fixed; right: 16px; bottom: 16px; font: inherit; padding: 8px 16px; border-radius: 999px;
           border: 1px solid #ffffff55; background: #ffffffdd; color: #3C3A46; cursor: pointer; }
#usb { position: fixed; right: 16px; bottom: 60px; font: inherit; font-size: 12px; padding: 4px 12px; border-radius: 999px;
       border: 1px solid #ffffff55; background: #ffffff99; color: #3C3A46; cursor: pointer; }
#sound { position: fixed; left: 16px; bottom: 16px; color: #fff; font-size: 14px; opacity: .85; pointer-events: none; text-shadow: 0 1px 6px rgba(0,0,0,.5); }
```

### playtest/main.js
```javascript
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
```

### playtest/sound.js
```javascript
/*
  Ppomo sounds, made in the browser with Web Audio (no sound files, nothing to download).

    squish(s)     the moment you start squeezing: a soft wet squelch (s = 0..1, how hard)
    bubble(p)     while you keep squeezing, a little "blop" each time Ppomo puffs up a step; it climbs a
                  pentatonic scale as Ppomo fills (p = 0..1)
    release(a)    letting go: a low "bloop", deeper after a bigger squeeze (a = 0..1)
    land()        Ppomo landing on your head: a soft thump
    full()        fully puffed: a short sparkly chime
    deflate(sec)  after the chime, the air goes out: a falling "pffff" and whistle
    leak()        air starts leaking because nobody squeezes: a tiny hiss
    leave()       Ppomo floats away: three soft falling notes

  Browsers only allow sound after a click or key press on the page, so call unlock() from one.
  Written with help from Claude.
*/
const SCALE = [523.3, 587.3, 659.3, 784.0, 880.0, 1046.5, 1174.7, 1318.5, 1568.0, 1760.0, 2093.0, 2349.3];

export function createSound() {
  let ctx = null, master = null, noise = null;
  let muted = false, volume = 0.8;
  const log = [];

  function setup() {
    if (ctx) return;
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    const comp = ctx.createDynamicsCompressor();          // keeps loud moments from clipping
    master = ctx.createGain();
    master.gain.value = muted ? 0 : volume;
    master.connect(comp).connect(ctx.destination);
    noise = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);   // one second of white noise, reused
    const d = noise.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  }

  function unlock() {
    try { setup(); if (ctx.state === 'suspended') ctx.resume(); } catch (e) { /* no audio on this machine */ }
  }

  const running = () => !!ctx && ctx.state === 'running';

  // ---- building blocks ----
  function env(g, t, peak, attack, decay) {
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(peak, t + attack);
    g.gain.exponentialRampToValueAtTime(0.0001, t + attack + decay);
  }

  function tone({ type = 'sine', f0, f1 = f0, glide = 0.1, peak = 0.2, attack = 0.005, decay = 0.2, delay = 0 }) {
    const t = ctx.currentTime + delay;
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = type;
    o.frequency.setValueAtTime(f0, t);
    o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + glide);
    env(g, t, peak, attack, decay);
    o.connect(g).connect(master);
    o.start(t); o.stop(t + attack + decay + 0.05);
  }

  function hiss({ filter = 'bandpass', f0, f1 = f0, q = 1, peak = 0.2, attack = 0.01, decay = 0.2, delay = 0 }) {
    const t = ctx.currentTime + delay;
    const s = ctx.createBufferSource(), bf = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = noise; s.loop = true;
    bf.type = filter; bf.Q.value = q;
    bf.frequency.setValueAtTime(f0, t);
    bf.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + attack + decay);
    env(g, t, peak, attack, decay);
    s.connect(bf).connect(g).connect(master);
    s.start(t, Math.random() * 0.5); s.stop(t + attack + decay + 0.05);
  }

  function play(name, fn) {
    log.push(name);
    if (log.length > 50) log.shift();
    if (!running() || muted) return;
    try { fn(); } catch (e) { /* ignore a bad note rather than stop the page */ }
  }

  // ---- the sounds ----
  const squish = (s = 0.6) => play('squish', () => {
    hiss({ f0: 900, f1: 260, q: 2.5, peak: 0.18 + 0.22 * s, attack: 0.01, decay: 0.16 });
    tone({ f0: 240, f1: 110, glide: 0.12, peak: 0.12 + 0.12 * s, decay: 0.14 });
  });

  const bubble = (p = 0) => play('bubble', () => {
    const f = SCALE[Math.min(SCALE.length - 1, Math.floor(p * SCALE.length))];
    tone({ f0: f * 0.7, f1: f * 1.15, glide: 0.06, peak: 0.16, attack: 0.004, decay: 0.13 });
  });

  const release = (a = 0.5) => play('release', () => {
    const f = 300 - 150 * Math.min(1, a);
    tone({ f0: f, f1: f * 0.55, glide: 0.2, peak: 0.22 + 0.1 * a, decay: 0.22 });
    hiss({ filter: 'lowpass', f0: 1400, f1: 400, peak: 0.07, decay: 0.16 });
  });

  const land = () => play('land', () => {
    tone({ f0: 150, f1: 60, glide: 0.14, peak: 0.35, decay: 0.16 });
    hiss({ filter: 'lowpass', f0: 600, f1: 200, peak: 0.1, decay: 0.08 });
  });

  const full = () => play('full', () => {
    [523.3, 659.3, 784.0, 1046.5].forEach((f, i) => tone({ type: 'triangle', f0: f, peak: 0.18, decay: 0.4, delay: i * 0.09 }));
    for (let i = 0; i < 6; i++) tone({ f0: 2000 + Math.random() * 1600, peak: 0.05, decay: 0.12, delay: 0.35 + i * 0.07 });
  });

  const deflate = (sec = 1.4) => play('deflate', () => {
    hiss({ filter: 'lowpass', f0: 3200, f1: 250, q: 0.7, peak: 0.22, attack: 0.05, decay: sec });
    tone({ f0: 900, f1: 220, glide: sec, peak: 0.06, attack: 0.05, decay: sec });
  });

  const leak = () => play('leak', () => {
    hiss({ f0: 2500, f1: 1500, q: 0.8, peak: 0.06, attack: 0.05, decay: 0.5 });
  });

  const leave = () => play('leave', () => {
    [784.0, 659.3, 523.3].forEach((f, i) => tone({ f0: f, peak: 0.12, decay: 0.35, delay: i * 0.16 }));
  });

  function setMuted(m) { muted = m; if (master) master.gain.value = muted ? 0 : volume; }
  function setVolume(v) { volume = Math.max(0, Math.min(1, v)); if (master && !muted) master.gain.value = volume; }

  return {
    unlock, running, squish, bubble, release, land, full, deflate, leak, leave,
    setMuted, setVolume, get muted() { return muted; }, get volume() { return volume; }, log,
  };
}
```

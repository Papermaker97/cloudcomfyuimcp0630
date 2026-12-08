# PComp Final: Ppomo, a Squeezable Companion for Your FOMO

> Draft v2 for the Notion page (not published yet).
> `[image: ...]` marks a photo. `[TO FILL]` marks what only the author can add.

[image: ppomo-final-2026-12-07.jpg — The finished Ppomo: a clear pink silicone body with the cream face module.]
[video: demo — squeezing the physical Ppomo puffs up the Ppomo on your head until it is full.]

## 0. Project Summary

Ppomo is a squishy silicone companion that makes FOMO touchable. When you stand in front of the screen, a jelly-like Ppomo sits on top of your head. When you squeeze the physical Ppomo, the one on your head puffs up a little more with every squeeze. When it is full, you can keep a photo card of you and your Ppomo.

The body is a hollow silicone cast, so the whole body works as one air bag. A squeeze anywhere raises the air pressure inside. A pressure sensor in the face module reads it, and a small Bluetooth board sends it to the screen. The face module is the face, the plug that seals the body, and the case for the electronics. You pull it out to charge it.

**Phases:** concept → sensing → playtest → casting the body → going wireless → face module → Bluetooth code → screen → testing.

## 1. Concept: Making FOMO Touchable

I started this project because I kept feeling FOMO: moving from Korea to New York, from art to tech, and from my twenties to my thirties. While preparing a magazine project about FOMO, I found one idea I wanted to keep: **making a frightening thing cute makes it easier to hold.**

Squeezing Ppomo is handing your FOMO over to it. The Ppomo on your head puffs up as it takes more, and when it is full, you keep the card.

Three rules shaped Ppomo:

- **Ppomo holds your FOMO for you.** It does not "eat" FOMO. If it did, it would go hungry on calm days, and calm days should be good days too.
- **It does not diagnose.** The sensor records a squeeze, its time and its pressure. It never says what you feel or why.
- **It never gets sick, sad or angry.** Not squeezing it is also fine.

I want Ppomo to grow into a character beyond this class. The photo card links to a Ppomo Instagram account, where a 2D Ppomo reacts to photos I take in New York.

[image: final-product-model.jpg — about 74 × 110 × 52 mm, a hollow silicone body with the face module in front.]

## 2. How It Works

**Squeeze → air pressure in the hollow body → BMP280 sensor → XIAO nRF52840 → Bluetooth → the Ppomo on your head puffs up**

[image: ppomo-system-diagram.png]

## 3. Sensing: Why Air Pressure, Not an FSR

| Tried | Result |
| --- | --- |
| FSR, then flex sensor | Worked on the bench (FSR: 0 at rest, 142–214 when squeezed). But a soft body does not pass force to one small spot reliably. |
| Button skeleton: a printed skeleton with clicker buttons inside | After many versions, I saw that I had chosen the mechanism first and wrapped the form around it. |
| Three pressure sensors lent by Tom | The MPX2102 is too weak without an amplifier. The MPXV parts are made for 5 V. The MPRLS worked on the first try. |

Air pressure needed a rubber bulb, a tube and sealed joints for every unit. Then I found that store-bought squishy toys are cast hollow. If Ppomo is cast hollow, the body itself is the bulb, and a squeeze anywhere on it raises the pressure.

## 4. Playtest (Nov 24): Why It Needed a Real Body

I tested with a store-bought plush, a rubber bulb and the MPRLS.

[video: playtest in class, Nov 24]
[image: playtest-plush-shopping.jpg] [image: playtest-bulb-tube.jpg]

| Feedback | What I changed |
| --- | --- |
| "I wish it had sound." | The screen makes a sound on every squeeze. Later the body got a real squeaker (section 5). |
| "Ppomo should grow with it." | The Ppomo on your head puffs up and grows. |
| "What is the UI at the bottom?" | Debug numbers are hidden from the playing screen. |

It still felt like a plush toy, not Ppomo, and bulb + tube + glue meant three places to leak. So I started casting the real body.

## 5. Casting the Body: Why It Is Clear Pink, With a Squeaker

The body is cast in Ecoflex 00-30 in a printed two-part mold, with a core that makes the air space inside. I cast it three times, and each cast answered a question the last one raised.

[image: mold-assembly-steps.jpg]

**Cast 1, clear (Nov 27).** It came out in one piece, hollow and clear. But the open bottom of the mold left an outline on the belly, and the post holding the core left a 10 mm hole. The face opening came out as a tunnel about 15 mm long, so the face module is designed to the real cast, not the CAD file.

[image: demold-body.jpg]

**Cast 2, cyan, with a bottom lid (Dec 4).** I printed a lid to close the bottom and get a clean belly with no hole. The belly got worse instead: a thin film around the lid's edge, print lines stamped into the silicone, and leaks at the seams. It also showed something I did not expect. With no hole at all, the sealed body came back to its shape slowly after a squeeze, held back by the air inside. So the body needs a small hole. But if the hole is too big, the pressure leaks away and the sensor cannot read the squeeze.

[image: mold-lid.jpg] [image: cast-blue-demold.jpg]

**Why a squeaker.** A squeaker lets a little air out only when you squeeze, so the body can breathe without losing the squeeze. It also makes a real sound in your hands, which answers the playtest feedback. I took it from a doll whose sound I liked. In Cast 3 I drove a screw into the core's post socket, so the cast came out with a threaded hole that grips the squeaker better than a plain hole. The trade-off: a long, steady squeeze no longer builds up pressure, so Ppomo is pumped up with short squeezes.

[image: squeaker-source-toy.jpg]

**Why clear pink.** For Cast 2 the only pink pigment I found was a hot pink that would need white too, so I bought one color, cyan. It came out so strong that the body lost its clear look. I asked someone from my target audience, a Gen Z woman from China. She said the clear look was the pretty one, and that Ppomo should be pink like the one on the screen. For the pink, the staff at an art store recommended Mixol, a universal tint. It contains water and alcohol, which can stop silicone from curing, so I tested a small cup first. It set in about an hour, and I used only a tiny amount in the real cast. That gave the clear, glowing pink.

**Cast 3, pink, the final (Dec 5).** Open bottom with the screw, mold release sprayed only once so the surface would not be oily like Cast 2, slightly more part A than part B to make it less sticky, and enough silicone this time.

[image: pigment-test.jpg] [image: three-casts.jpg — clear, cyan and the final pink.]

## 6. Going Wireless

The first face plug had a hole under the mouth for four wires. I did not want a hole in the face, so everything moved inside the plug and went wireless.

| Part | Why |
| --- | --- |
| Seeed XIAO nRF52840 Plus | 21 × 17.8 mm, Bluetooth, built-in LiPo charging. The Nano 33 IoT is 45 mm long and has no charger. |
| EEMB LP401730 LiPo, 3.7 V 150 mAh | 31 × 17.5 × 4.3 mm, with a protection circuit. |
| BMP280 pressure sensor | Small, 3.3 V, I2C. It has no air port, so the whole board sits in Ppomo's air inside the module. It reads up to about +90 hPa above normal air, more than a squeeze. (The MPRLS was borrowed and went back.) |

[image: ppomo-wiring.png — Wiring.]
[image: soldering-station.jpg]

The XIAO has half-round pads, not pins, so it does not connect by sitting on a breadboard. I soldered four wires.

**Code and CAD** (written with help from Claude; Bluetooth is explained in section 8):

- Firmware: https://github.com/Papermaker97/cloudcomfyuimcp0630/tree/claude/sleepy-hawking-24znix/characters/ppomo-sensor-mprls/squeeze-amount-ble/ppomo_squeeze_ble_bmp280
- Screen page: https://github.com/Papermaker97/cloudcomfyuimcp0630/tree/claude/sleepy-hawking-24znix/characters/ppomo-show/kiosk
- Mold and face module CAD scripts: https://github.com/Papermaker97/cloudcomfyuimcp0630/tree/claude/sleepy-hawking-24znix/characters/ppomo-mold

## 7. The Face Module: Why the Face Looks Like This

The face is the one place nobody squeezes, so it became the opening. The face module is the face, the plug that seals the body, and the case for the electronics. You pull it out to charge it, like earbuds.

- **The original face.** I tried new faces with big eyes and a triangle mouth. They did not read as Ppomo, so I kept the dot eyes, nose and "w" mouth.
- **No rails inside.** Rails to slide the board in hit its soldered pins, so the parts sit loose inside and only the USB-C end is held.
- **A straight taper.** The plug is shaped like a wine cork. A bulge in the middle added no room and lifted the silicone at the edge.
- **Easy to open for kids.** Kids should not have to pull the thin silicone. A rim on the face plate covers the silicone edge, and a fingernail notch under the chin, hidden from the front, lets you pry it out.

[image: face-module-v5-front.png] [image: face-module-v5-inside.png]

**What the hands found.** A snap tab on the back cap broke, because it bent more than printed layers can take. And the module slowly crept out of the body, even with the squeaker: a hard squeeze pushes on its back with up to about 9 N, and only friction held it. A thin lock ring that catches behind the opening's lip helped. A second, domed back cap gave longer snaps and breathing holes for the sensor, but put the USB-C port deep inside, and its extra room could not hold anything.

[image: face-cap-v6.png] [image: lock-ring.png]

**The final module: the skull.** The ring, the shell and the cap were three parts doing one job. For the final, they become one hard, rounded shell shaped like a skull. Ppomo's soft silicone body is the flesh, and the skull sits inside it.

- **The face is the cork.** The cute face on the front is the head of the plug. Its rim covers the silicone edge and stops at the same depth every time. A fingernail notch under the rim lets anyone lift it out.
- **It seals and locks.** It closes the body's opening so no air leaks. A lock just behind the opening's lip keeps the air pressure from pushing it out when you squeeze.
- **A deep cup and a lid.** The front is a deep cup for the BMP280, the XIAO, the battery and their wires. The back of the head is a lid that clicks shut and opens again for repairs.
- **Breathing holes and charging.** Holes in the back of the head let the sensor feel the air inside the body. The USB-C port sits at the surface of the back of the head: pull the face out and plug it in.
- **One brain, many bodies.** The same skull can go into different bodies and faces, so Ppomo can grow into a series of characters.

[image: skull-module-v10.png]

**[TO FILL]** Whether the printed skull fits the body and stops the creep, with a photo.

## 8. Bluetooth: How the Code Works

The face module has no wire coming out, so the numbers travel over Bluetooth Low Energy (BLE). The idea is to make BLE behave like a serial cable: the board prints one line of text 50 times a second, and the web page reads those lines.

**The message.** Each line is one number and a newline: how many hPa the air inside Ppomo is above resting, for example `12.4\n`. Text, not binary, so I can read it in the Arduino Serial Monitor, and the page can use the same code for Bluetooth and for a USB cable.

**The "serial cable" over BLE: Nordic UART Service (NUS).** BLE does not have a serial port. It has *services* that contain *characteristics* (small values with an ID). NUS is a common convention that fakes a serial port with two characteristics:

| | UUID | Direction |
| --- | --- | --- |
| NUS service | `6e400001-b5a3-f393-e0a9-e50e24dcca9e` | |
| TX characteristic | `6e400003-b5a3-f393-e0a9-e50e24dcca9e` | board → page, by *notifications* |
| RX characteristic | `6e400002-b5a3-f393-e0a9-e50e24dcca9e` | page → board (not used) |

The Adafruit Bluefruit library (included in the Seeed nRF52 board package) has NUS built in as `BLEUart`, so the board can `print()` to it like `Serial`.

### Board side (Arduino, XIAO nRF52840)

```c++
#include <bluefruit.h>
#include <Wire.h>
#include <Adafruit_BMP280.h>

Adafruit_BMP280 bmp;
BLEUart bleuart;                  // Nordic UART Service

void setup() {
  Serial.begin(115200);
  bmp.begin(0x77) || bmp.begin(0x76);          // Adafruit boards use 0x77, many others 0x76
  // ... learn the resting pressure: average 20 readings over about 1 second -> rest

  Bluefruit.begin();
  Bluefruit.setName("Ppomo");                  // the page looks for this name
  bleuart.begin();
  Bluefruit.Advertising.addFlags(BLE_GAP_ADV_FLAGS_LE_ONLY_GENERAL_DISC_MODE);
  Bluefruit.Advertising.addService(bleuart);   // say "I have NUS" in the advertisement
  Bluefruit.ScanResponse.addName();            // and send the name when scanned
  Bluefruit.Advertising.restartOnDisconnect(true);  // after a disconnect, become findable again
  Bluefruit.Advertising.start(0);              // advertise forever
}

void loop() {                                  // every 20 ms
  float hPa = bmp.readPressure() / 100.0;      // the library gives pascals
  float delta = hPa - rest;                    // how far above resting air
  if (delta < 1.0) rest += (hPa - rest) * 0.01;  // follow slow drift (warm hands, weather) only while untouched
  String line = String(delta, 1) + "\n";
  Serial.print(line);                          // USB
  if (Bluefruit.connected()) bleuart.print(line);  // Bluetooth
}
```

- *Advertising* is how a BLE device says "I am here". The page finds the board by its name, `Ppomo`, and needs the NUS service in the advertisement to be allowed to use it.
- The board sends the **difference** from resting air, not the raw pressure (about 1013 hPa, which changes with the weather). So the page does not need to know the weather.
- The blue LED blinks while waiting and stays on when connected (`Bluefruit.autoConnLed(true)`). The red LED is on while squeezed. Both helped a lot when I could not see the screen.

### Browser side (Web Bluetooth, Chrome)

```js
const NUS_SERVICE = '6e400001-b5a3-f393-e0a9-e50e24dcca9e';
const NUS_TX_CHAR = '6e400003-b5a3-f393-e0a9-e50e24dcca9e';

async function connectBLE() {                       // must run from a button click
  const device = await navigator.bluetooth.requestDevice({
    filters: [{ name: 'Ppomo' }],                   // Chrome shows a picker with only Ppomo
    optionalServices: [NUS_SERVICE],                // without this, Chrome blocks the service
  });
  device.addEventListener('gattserverdisconnected', () => setTimeout(() => attachBLE(device), 1500));
  await attachBLE(device);
}

async function attachBLE(device) {
  const server = await device.gatt.connect();
  const service = await server.getPrimaryService(NUS_SERVICE);
  const tx = await service.getCharacteristic(NUS_TX_CHAR);
  await tx.startNotifications();                    // "tell me every time the board prints"
  const decoder = new TextDecoder();
  tx.addEventListener('characteristicvaluechanged', (e) => feed(decoder.decode(e.target.value)));
}

let lineBuf = '';
function feed(chunk) {                              // chunks are not lines: glue them, then split
  lineBuf += chunk;
  const lines = lineBuf.split(/\r?\n/);
  lineBuf = lines.pop() || '';                      // keep the unfinished part for next time
  for (const line of lines) {
    const num = parseFloat(line);
    if (Number.isFinite(num)) sample(rezero(num));
  }
}
```

- **Why `feed()` keeps a buffer.** One BLE notification can carry as little as 20 bytes, so a line can arrive cut in half (`12.` then `4\n`). Parsing each chunk on its own gives wrong numbers. Glue the chunks, split at newlines, and keep the last unfinished piece.
- **Rules of Web Bluetooth.** It works in Chrome (not Safari), only on an `https://` page or `localhost`, and `requestDevice()` must be started by a user click. The visitor never sees this: the operator clicks "Bluetooth" once before the show.
- **Reconnecting.** If the connection drops, the page tries to connect to the same device again after 1.5 s, without the picker. The board starts advertising again on its own.
- **USB as a backup.** The same lines also go out on USB. A "USB" button uses Web Serial (`navigator.serial`, 115200 baud) and sends the text to the same `feed()`.

### From numbers to squeezes (on the page)

```js
// a squeeze starts above 3.0 hPa and ends below 1.5 hPa
// while squeezing: amount += (hPa - 1.0) * dt   (pressure x time)
// Ppomo is full at 60 hPa·s; every squeeze gives at least 1/12
```

- **Pressure × time,** so a long, gentle hug counts as much as a quick, hard squeeze.
- **Two thresholds** (3.0 to start, 1.5 to end) so a reading near the line does not flicker on and off.
- **A minimum step,** because the squeaker lets air out and a short squeeze has little pressure × time.
- **Re-zero on the page too.** When the face module is pushed in, it squeezes the sealed body a little, so the board reads a steady few hPa with nobody touching it. A real squeeze rises and falls; this offset stays flat. If a reading stays flat for 6 seconds, the page takes it as the new zero.

### Setup problems I hit

- **Board package.** Install "Seeed nRF52 Boards", not "Seeed nRF52 mbed-enabled Boards": only the first includes the Bluefruit library.
- **Old macOS.** My laptop's macOS was too old for the upload tool, so I used one of ITP's Macs.
- **Build stopped at a `python` step.** On that Mac the build failed while making a UF2 file, which the USB upload does not need. Commenting out the line `recipe.objcopy.uf2.pattern=` in the board package's `platform.txt` fixed it.
- **Upload port disappears.** Double-tap the reset button; the board shows up as a USB drive and the upload goes through.
- **Do not squeeze at power-on.** The board learns resting air in the first second.

## 9. The Screen: Why It Looks Like This

- **A jelly Ppomo with a curved bottom.** The physical Ppomo has a flat bottom, but a head is round, so the on-screen Ppomo has an arched bottom that sits on the head.
- **It starts small** and grows with every squeeze, so it never outgrows the screen.
- **An arcade-style layout.** For the show the monitor stands upright with a webcam on top. The webcam made people too big for an upright screen, so the camera became a window inside an arcade-style frame.
- **QR codes** on the card: one to save it, one to follow Ppomo on Instagram.

[image: kiosk-screens.png]

## 10. Testing

- **Playtest, Nov 24.** See section 4.
- **Real-setup test, Dec 7,** with the upright monitor and webcam: Ppomo sat on the forehead, so I changed how the top of the head is found. The on-screen buttons were too small, so they now scale. When someone stood close, the top of the head left the frame, so Ppomo now slides down over the forehead.
- **Final presentation, Dec 8.** **[TO FILL]**

## 11. What I Learned

- **Check it in your hands.** The bottom lid and the domed cap both looked right on screen and failed in my hands. The slow return of the sealed body only showed up in a real cast.
- **Ask the people it is for.** I liked the cyan. My audience wanted clear pink.
- **Test a risky material small first.** One cup of Mixol told me it would cure before I risked the final cast.
- **One form should do several jobs.** The body is the air bag. The face is the plug, the seal and the case. Each time I gave a function its own part, it got complicated: the button skeleton, then ring + shell + cap.

## 12. Next: Winter Show (Dec 18–19)

- [ ] Fit and test the skull face module
- [ ] A fabric cover
- [ ] Tuning on the sealed body with the squeaker
- [ ] Booth: a table against the wall, the upright screen with the webcam, a floor mark for where to stand

## 13. References

- Air-pressure sensing before me: the Martin Vigorimeter (grip strength as the air pressure in a squeezed bulb); TakkTile (barometer chips under rubber as touch sensors, Harvard).
- Smooth-On Ecoflex 00-30, Silc Pig and Ease Release 200 technical sheets.
- Adafruit BMP280 and MPRLS guides; Seeed XIAO nRF52840 wiki; Adafruit Bluefruit nRF52 (BLEUart) library.
- MDN, Web Bluetooth API and Web Audio API; MediaPipe Face Detector; three.js.
- Tom Igoe's lessons and office hours.
- Claude (Anthropic): help with the firmware, the screen page, the CAD scripts, and editing this page.

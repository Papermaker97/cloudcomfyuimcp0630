# PComp Final: Ppomo, a Squeezable Companion for Your FOMO

> Draft for the Notion page. Not published yet.
> `[image: ...]` marks where an existing or new photo goes. `[TO FILL]` marks what only the author can add.

[image: the finished Ppomo, pink body with the face module]
[video: demo, squeezing Ppomo puffs up the Ppomo on your head]

## 0. Project Summary

Ppomo is a squishy silicone companion that makes FOMO touchable. When you stand in front of the screen, a jelly-like Ppomo sits on top of your head. When you squeeze the physical Ppomo, the one on your head puffs up a little more with every squeeze. When it is full, you can keep a photo card of you and your Ppomo.

The body is a hollow silicone cast, so the whole body works as one air bag. A squeeze anywhere raises the air pressure inside. A pressure sensor in the face module reads it, and a small Bluetooth board sends it to the screen. The face module is the face, the plug that seals the body, and the case for the electronics. You pull it out to charge it.

Ppomo does not diagnose anything. It only records that you squeezed and how hard, and it holds your FOMO for you.

**Phases:** sensing a squeeze → playtest → casting the body → going wireless → the face module → sound → the screen → testing.

## 1. Concept: Making FOMO Touchable

I started this project because I kept feeling FOMO: moving from Korea to New York, from art to tech, and from my twenties to my thirties. While preparing a magazine project about FOMO, I found one idea I wanted to keep:

> **Making a frightening thing cute makes it easier to hold.**

Three rules shaped Ppomo:

- **Ppomo holds your FOMO for you.** It does not "eat" FOMO. If it did, it would go hungry on calm days, and calm days should be good days too.
- **It does not diagnose.** The sensor records a squeeze, its time and its pressure. It never says what you feel or why.
- **It never gets sick, sad or angry.** Not squeezing it is also fine.

I want Ppomo to grow into a character beyond this class. The screen links to a Ppomo Instagram account, where a 2D Ppomo reacts to photos I take in New York.

[image: final product model]

## 2. Phase 1: Sensing a Squeeze

- **FSR, then flex sensor.** They worked on the bench, but a soft body does not pass force to one small spot reliably.
- **Button skeleton.** A printed skeleton with clicker buttons inside. After many versions I learned that I had chosen the mechanism first and wrapped the form around it.
- **Three borrowed pressure sensors.** Tom lent me an MPRLS, an MPX2102ASX and an MPXV-series part. The MPX2102 is too weak without an amplifier, and the MPXV parts are made for 5 V. The MPRLS worked on the first try.
- **Back to air pressure.** I had left air pressure because every unit would need a bulb, a tube and sealed joints. Researching molding changed that: **the body itself can be the bulb.** Cast it hollow, and the space inside is the air pocket.

## 3. Phase 2: Playtest (Nov 24)

I tested with a store-bought plush, a rubber bulb and the MPRLS.

[video: playtest] [image: plush] [image: bulb and tube]

| Feedback | What I changed |
| --- | --- |
| "I wish it had sound." | The screen makes a sound on every squeeze, and later the body got a real squeaker (Phase 6). |
| "Ppomo should grow with it." | The Ppomo on your head puffs up and grows. |
| "What is the UI at the bottom?" | Debug numbers are hidden from the playing screen. |

The biggest lesson: it still felt like a plush toy, not Ppomo, and bulb + tube + glue meant three places to leak. So I started casting the real body.

## 4. Phase 3: Casting the Body

**The mold.** The body is cast in Ecoflex 00-30. The mold has two printed halves, a core that makes the air space inside, and a bridge with a post that keeps the core from floating.

[image: mold assembly steps]

I cast the body three times. Each cast fixed what the one before taught me.

**Cast 1: clear (Nov 27).** I poured into the open bottom of the mold, with the bridge post holding the core. It cured in 4 hours and came out clean, in one piece and hollow. But the belly showed the outline of the open bottom, the bridge post left a 10 mm hole, and there were bubbles and a seam line. The face opening also came out as a tunnel about 15 mm long, so I designed the face module to the real cast, not the CAD file.

[image: pouring] [image: first cast]

**Cast 2: cyan, with a bottom lid (Dec 4).**
- *What changed:* to close the belly hole and clean up the belly, I printed a bottom lid with a raised patch to form the belly, one pour hole and vents over the feet. No bridge post, so no hole. For color I bought one pigment. The pink I found was a hot pink, and softening it would mean buying white too, so to buy only one I chose cyan.
- *What happened:* the lid made the belly worse. The patch did not meet the body exactly, so a thin film and a drop-shaped line formed around it, its print lines were stamped into the belly, and silicone leaked at the seams. The color came out so strong that the body lost its clear look. The surface was oily because I had sprayed too much mold release, and I had poured too little silicone.
- *A surprise:* with no hole at all, the sealed body came back to its shape slowly after a squeeze, because of the air pressure inside. So Ppomo needs a small hole after all. But if the hole is too big, the pressure leaks away and the sensor cannot measure the squeeze. That led to the squeaker (Phase 6).
- *The color decision:* I liked the cyan, and I planned a fabric cover anyway. But when I asked someone from my target audience, a Gen Z woman from China, she said the clear look was the pretty one and that Ppomo should simply be pink, like the Ppomo on the screen.

[image: mold lid] [image: cyan pour with leak] [image: cyan body out of the mold] [image: inside the cyan cast]

**Cast 3: pink, the final (Dec 5).** I treated it as the last cast.
- *Open bottom again, no lid and no bridge.* Instead of the bridge post I drove a screw into the core's old post socket. I thought a threaded hole would seal around the squeaker better than a plain hole.
- *Mold release once,* so the surface would not be oily.
- *A little firmer:* slightly more part A than part B.
- *Very little pigment:* a test cup of Mixol pink set in about an hour, so I added only a tiny amount. That gave the clear, glowing pink.
- *Enough silicone* this time.
- *Hot glue on the mold:* the shop's tapes did not stick well, so I sealed the bottom of the mold with hot glue. That left the mold uneven, so I had to prop it up on both sides.
- *A stronger front:* the silicone at the front of the belly opening is thin and could tear, so I raised the back of the mold a little to make the front thicker. I trimmed it with a knife later. It did not come out pretty.

[image: pigment test] [image: pink pour with the screw] [image: pink body out of the mold] [image: the three casts]

## 5. Phase 4: Going Wireless

The first face plug had a hole under the mouth for four wires. I did not want a hole in the face, so I moved everything inside the plug and went wireless.

| Part | Why |
| --- | --- |
| Seeed XIAO nRF52840 Plus | 21 × 17.8 mm, Bluetooth, built-in LiPo charging. The Nano 33 IoT is 45 mm long and has no charger. |
| EEMB LP401730 LiPo, 3.7 V 150 mAh | 31 × 17.5 × 4.3 mm, with a protection circuit. |
| BMP280 pressure sensor | The MPRLS was borrowed and had to go back. The BMP280 is small, runs on 3.3 V and talks I2C. It has no air port, so the whole board sits in Ppomo's air inside the module. It reads up to about +90 hPa above normal air, more than a squeeze. |

[image: XIAO from Micro Center] [image: soldering station]

- The XIAO has no pins, only half-round pads, so resting it on a breadboard does not connect. I soldered four wires.
- My old macOS could not run the upload tool, and a school Mac stopped at a `python` step. Turning off the UF2 step in the board settings fixed it.

**Wiring:** VIN → 3V3, GND → GND, SDA → D4, SCL → D5. Battery to the BAT+ / BAT− pads under the XIAO.

## 6. Phase 5: The Face Module

The face is the one place nobody squeezes, so it became the opening. The face module is the face, the plug that seals the body, and the case for all the electronics. You pull it out to charge it, like a pair of earbuds.

**Getting the plug right**
- **No rails.** The first versions slid the board in on rails, but the rails hit the soldered pins on the board's edges, so I removed them.
- **The original face.** I tried new faces with big eyes and a triangle mouth. They did not look like Ppomo, so I went back to the original: dot eyes, a nose and a "w" mouth.
- **A straight taper.** A bulge in the middle of the plug added no room and lifted the silicone at the front edge. The plug became a straight taper, like a wine cork: 0.8 mm bigger than the opening at the face and 0.5 mm further in.
- **Easy to open for kids.** Kids should not pull the thin silicone to open it. The face plate has a 2 mm rim that covers the silicone edge, and a hidden fingernail notch under the chin.

[image: face module v5 front] [image: face module v5 inside]

**Problems in the hand**
- **A snap broke.** The tab on the back cap bent about 2.5%, across the print layers. PLA layers only take about 1–1.5%.
- **The module crept out,** even with the squeaker. A hard squeeze pushes on the back of the module with up to about 9 N, and only friction held it. I designed a thin lock ring that catches on the back of the opening's lip.
- **The new cap failed.** I made a domed back cap with longer snaps and breathing holes. But the USB-C port sat deep inside the cap, and the extra room in the dome could not hold anything. It solved the snap and missed the point.

[image: lock ring]

**The skull.** Looking at the ring, the cylinder shell and the dome cap together, I saw the real answer: one rounded shell, like an animal's skull. It is the face, the plug, the case and the protection for the sensor at once, and its inside is round too, so the battery and the sensor use the room. It is widest behind the opening's lip, so the silicone lip holds it against the air pressure without a separate ring. The USB-C port sits at the back surface, so you can plug in right away, like earbuds. The skull also holds the board by its USB-C socket and its far edge, the only clean places on a soldered board.

[image: skull module render]

`[TO FILL]` Which module I used in the final presentation, and whether the printed skull fits the cast.

## 7. Phase 6: Sound

After the playtest feedback, the screen made a sound on every squeeze. Then I bought a doll with a squeaker and liked its sound.

Cast 2 showed that a fully sealed body comes back to its shape slowly, so it needs a small hole, but not one so big that the sensor loses the squeeze. A squeaker solves both: it lets a little air out only when you squeeze, and it makes a real sound in your hands. I also hoped it would lower the pressure that pushes the face module out. It did not stop that: the module still crept out on hard squeezes (Phase 5). The trade-off: a long, steady squeeze no longer builds up pressure. Ppomo is pumped up with short squeezes instead.

I took the squeaker out of the doll and set it into the threaded hole the screw left in the final cast.

[image: the doll's squeaker]

## 8. Phase 7: The Screen

<b>Squeeze → air pressure in the hollow body → BMP280 → XIAO → Bluetooth → the Ppomo on your head puffs up</b>

[image: system diagram]

**Firmware.** The XIAO reads the sensor 50 times a second and sends only one number: how many hPa above resting. It learns the resting pressure in the first second and slowly follows changes in the room, but only while nobody squeezes.

```c++
float hPa = bmp.readPressure() / 100.0;
float delta = hPa - rest;                              // how far above resting air
if (delta < RESTING) rest += (hPa - rest) * DRIFT;     // follow slow drift only while nobody squeezes
Serial.print(String(delta, 1) + "\n");                 // USB
if (Bluefruit.connected()) bleuart.print(String(delta, 1) + "\n");   // Bluetooth, name "Ppomo"
```

**From pressure to squeezes.** The page adds up pressure × time, so a long, slow hug counts as much as a quick, hard squeeze. Every squeeze puffs Ppomo at least one step. With the face plug in, the sealed body reads a small steady offset, so the page re-zeroes itself when a reading stays flat.

| Value | Number |
| --- | --- |
| Squeeze starts / ends | 3.0 / 1.5 hPa |
| Full | 60 hPa·s |
| Minimum step | 1/12 |
| Re-zero | 6 s flat |

**The real setup.** For the show the monitor stands upright with a webcam on top. Testing it on Dec 7 changed a lot:

- Ppomo sat on the forehead, so I changed how the top of the head is found, halved its size and gave it a jelly look.
- The webcam made people too big for an upright screen, so the camera became a window inside an arcade-style layout.
- The buttons inside the camera view were too small, so they now scale with the screen.
- There was no way to keep the photo card, so I added QR codes for the card and for Instagram.
- When someone stood close, Ppomo stopped following and the speech bubble covered it. Now Ppomo slides down over the forehead and the bubble moves below it.

[image: kiosk screens]

## 9. Testing

- **Playtest, Nov 24.** See Phase 2.
- **Real-setup test, Dec 7.** See Phase 7.
- **Final presentation, Dec 8.** `[TO FILL]`

## 10. What I Learned

- **Check it in your hands.** The bottom lid and the domed cap both looked right on screen and failed in my hands.
- **Ask the people it is for.** I liked the cyan. My audience wanted clear pink, and they were right.
- **One form should do several jobs.** The body is the air bag. The face is the plug, the seal and the case. Each time I gave a function its own part, it failed: the button skeleton, the ring + shell + cap. The skull is the same idea as the body.

## 11. Next: Winter Show (Dec 18–19)

- [ ] Fit and test the skull module
- [ ] A fabric cover
- [ ] Tuning on the sealed body with the squeaker
- [ ] Booth: a table against the wall, the upright screen with the webcam, a floor mark for where to stand

## 12. References

- Air-pressure sensing: the Martin Vigorimeter (grip strength as the air pressure in a squeezed bulb); TakkTile (barometer chips under rubber as touch sensors, Harvard).
- Smooth-On Ecoflex 00-30 and Mann Ease Release 200 technical sheets.
- Adafruit BMP280 and MPRLS guides; Seeed XIAO nRF52840 wiki; Adafruit Bluefruit nRF52 (BLEUart) library.
- MDN, Web Bluetooth API and Web Audio API; MediaPipe Face Detector; three.js.
- Tom Igoe's lessons and office hours.

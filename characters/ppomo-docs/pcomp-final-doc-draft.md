# PComp Final: Ppomo, a Squeezable Companion for Your FOMO

> Source text of the Notion page (published Dec 8, 2026).
> `[image: ...]` marks a photo on the page. `[TO FILL]` marks what only the author can add.

[image: ppomo-final-2026-12-07.jpg — The finished Ppomo: a clear pink silicone body with the cream face module.]
[video: demo — squeezing the physical Ppomo puffs up the Ppomo on your head until it is full.]

## 0. Project Summary

Ppomo is a squishy silicone companion that makes FOMO touchable. When you stand in front of the screen, a jelly-like Ppomo sits on top of your head. When you squeeze the physical Ppomo, the one on your head puffs up a little more with every squeeze. When it is full, you can keep a photo card of you and your Ppomo.

The body is a hollow silicone cast, so the whole body works as one air bag. A squeeze anywhere raises the air pressure inside. A pressure sensor in the face module reads it, and a small Bluetooth board sends it to the screen. The face module is the face, the plug that seals the body, and the case for the electronics. You pull it out to charge it.

This page explains why each part is the way it is: why air pressure and not an FSR, why the body is clear pink, why there is a squeaker in the belly, why the face looks like this, and why the screen looks like this. Earlier steps are in "Ppomo Process Log: Modeling History and the Button Skeleton Attempts" and "PComp Week 13: From Playtest to a Cast Silicone Ppomo".

## 1. Concept: Making FOMO Touchable

I started this project because I kept feeling FOMO: moving from Korea to New York, from art to tech, and from my twenties to my thirties. While preparing a magazine project about FOMO, I found one idea I wanted to keep:

> **Making a frightening thing cute makes it easier to hold.**

Three rules shaped Ppomo:

- **Ppomo holds your FOMO for you.** It does not "eat" FOMO. If it did, it would go hungry on calm days, and calm days should be good days too.
- **It does not diagnose.** The sensor records a squeeze, its time and its pressure. It never says what you feel or why.
- **It never gets sick, sad or angry.** Not squeezing it is also fine.

I want Ppomo to grow into a character beyond this class. The photo card on the screen links to a Ppomo Instagram account, where a 2D Ppomo reacts to photos I take in New York.

[image: final-product-model.jpg — about 74 × 110 × 52 mm, a hollow silicone body with the face module in front.]

## 2. How It Works

**Squeeze → air pressure in the hollow body → BMP280 sensor → XIAO nRF52840 → Bluetooth → the Ppomo on your head puffs up**

1. **Squeeze.** You squeeze the silicone body anywhere: top, sides, belly or rump.
2. **Air pressure.** The air inside the hollow body is pressed, and its pressure rises.
3. **Sensor.** A BMP280 pressure sensor inside the face module sits in that air.
4. **Board.** A Seeed XIAO nRF52840 Plus reads the sensor 50 times a second and sends how far the pressure is above resting, in hPa, over Bluetooth.
5. **Screen.** The page adds up how much you squeezed, and the Ppomo on your head puffs up step by step.

[image: ppomo-system-diagram.png]

## 3. Why Air Pressure, Not an FSR

| Tried | Result |
| --- | --- |
| FSR, then flex sensor | Worked on the bench (FSR: 0 at rest, 142–214 when squeezed). But a soft body does not pass force to one small spot reliably. |
| Button skeleton: a printed skeleton with clicker buttons inside | After many versions, I saw that I had chosen the mechanism first and wrapped the form around it. Nothing reached a form I could print, squeeze and trust. |
| Three pressure sensors lent by Tom | The MPX2102 is too weak without an amplifier. The MPXV parts are made for 5 V. The MPRLS worked on the first try. |

**Idea: the body itself is the bulb.** I had left air pressure because every unit would need a rubber bulb, a tube and sealed joints. While researching molding, I found that store-bought squishy toys are cast hollow. So if I cast Ppomo hollow, the body itself is the air bag, and a squeeze anywhere on it raises the pressure. No bulb, no tube.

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

## 5. Why the Body Looks Like This

The body is cast in Ecoflex 00-30. The mold has two printed halves, a core that makes the air space inside, and a part that holds the core in place. I cast it three times. Each cast answered a question the last one raised.

[image: mold-assembly-steps.jpg]

### Cast 1: clear (Nov 27)

I poured into the open bottom of the mold, with a bridge post holding the core. It cured in 4 hours and came out in one piece, hollow and clear.

- The belly showed the outline of the open bottom, and the bridge post left a 10 mm hole.
- The face opening came out as a tunnel about 15 mm long, so the face module is designed to the real cast, not the CAD file.

[image: pouring.jpg] [image: demold-body.jpg]

### Cast 2: cyan, with a bottom lid (Dec 4)

**Hypothesis:** a printed bottom lid would give a clean belly with no hole. The lid has a raised patch that forms the belly, one pour hole and vents over the feet, and no bridge post.

**Result:**

- The belly got worse. The patch did not meet the body exactly, so a thin film and a drop-shaped line formed around it, its print lines were stamped into the belly, and silicone leaked at the seams.
- **A finding I did not expect:** with no hole at all, the sealed body came back to its shape slowly after a squeeze, held back by the air pressure inside. So the body needs a small hole after all. But if the hole is too big, the pressure leaks away and the sensor cannot measure the squeeze.
- The surface came out oily, because I had sprayed a lot of mold release. And I had poured too little silicone.

[image: mold-lid.jpg] [image: cast-blue-pour-leak.jpg]
[image: cast-blue-demold.jpg] [image: cast-blue-inside.jpg]

### Why it is clear pink

- **The pigment.** Platinum silicone should be colored with silicone pigment (Smooth-On Silc Pig). For Cast 2 the pink I found was a hot pink, and softening it would mean buying white too. To buy only one, I chose cyan.
- **Cyan result.** The color came out so strong that the body lost its clear look. I liked it, and I planned a fabric cover anyway.
- **Asking the audience.** I asked someone from my target audience, a Gen Z woman from China. She said the clear look was the pretty one, and that Ppomo should be pink, like the Ppomo on the screen. I changed to clear pink.
- **A cheaper pigment, tested first.** For the pink, the staff at an art store recommended Mixol, a universal tint. It contains water and alcohol, which can stop platinum silicone from curing. So I tested a small cup first: it set in about an hour. Then I used only a tiny amount in the real cast. That gave the clear, glowing pink.

### Why there is a squeaker in the belly

- **Need:** Cast 2 showed the body needs a small hole to come back to its shape, but a big hole loses the pressure.
- **Idea:** a squeaker. I bought a doll with a squeaker and liked its sound. A squeaker lets a little air out only when you squeeze, and it makes a real sound in your hands, which also answers the playtest feedback about sound.
- **Trade-off:** a long, steady squeeze no longer builds up pressure. Ppomo is pumped up with short squeezes instead.
- **Fitting it:** in Cast 3 I drove a screw into the core's old post socket instead of using the bridge post. I expected a threaded hole to seal around the squeaker better than a plain hole. I took the squeaker out of the doll and set it into that hole.
- I also hoped the squeaker would lower the pressure that pushes the face module out. It did not stop that (section 7).

[image: squeaker-source-toy.jpg]

### Cast 3: pink, the final (Dec 5)

Every change came from Cast 2:

- **Open bottom, no lid, no bridge.** The screw holds the core and leaves the hole for the squeaker.
- **Mold release once,** so the surface would not be oily.
- **Slightly more part A than part B.** Ecoflex 00-30 feels a little oily even at 1:1. A study of different mix ratios shows that more A makes it firmer and more B makes it softer and stickier.
- **Enough silicone** this time.
- **Hot glue on the mold.** The shop's tapes did not stick well, so I sealed the bottom of the mold with hot glue, and propped the mold up on both sides to level it.
- **A thicker front.** The silicone at the front of the belly opening is thin and could tear, so I raised the back of the mold a little to make the front thicker. I trimmed it with a knife afterwards.

[image: pigment-test.jpg] [image: cast-pink-pour.jpg]
[image: final-pink-demold.jpg] [image: three-casts.jpg]

## 6. Why Wireless, and Why These Parts

The first face plug had a hole under the mouth for four wires. I did not want a hole in the face, so everything moved inside the plug and went wireless.

| Part | Why |
| --- | --- |
| Seeed XIAO nRF52840 Plus | 21 × 17.8 mm, Bluetooth, built-in LiPo charging. The Nano 33 IoT is 45 mm long and has no charger. |
| EEMB LP401730 LiPo, 3.7 V 150 mAh | 31 × 17.5 × 4.3 mm, with a protection circuit. |
| BMP280 pressure sensor | The MPRLS was borrowed and had to go back. The BMP280 is small, runs on 3.3 V and talks I2C. It has no air port, so the whole board sits in Ppomo's air inside the module. It reads up to 1100 hPa, about +90 hPa above normal air, which is more than a squeeze. |

[image: parts-micro-center.jpg] [image: soldering-station.jpg]

- The XIAO has no pins, only half-round pads, so resting it on a breadboard does not connect. I soldered four wires.
- **Wiring:** VIN → 3V3, GND → GND, SDA → D4, SCL → D5. Battery to the BAT+ / BAT− pads under the XIAO.
- My old macOS could not run the upload tool, and a school Mac stopped at a `python` step. Turning off the UF2 step in the board settings fixed it.

[image: first-try-breadboard.jpg]

## 7. Why the Face Looks Like This

**Idea:** the face is the one place nobody squeezes, so it became the opening. The face module is the face, the plug that seals the body, and the case for the electronics. You pull it out to charge it, like earbuds.

### Shaping the plug

- **The original face.** I tried new faces with big eyes and a triangle mouth. They did not read as Ppomo, so I kept the original: dot eyes, a nose and a "w" mouth.
- **No rails.** The board first slid in on rails, but the rails hit the soldered pins on the board's edges. Everything now sits loose inside, and only the USB-C end needs to be held.
- **A straight taper, no bulge.** A bulge in the middle of the plug added no useful room and lifted the silicone at the front edge. The plug is a straight taper, like a wine cork: 0.8 mm bigger than the opening at the face and 0.5 mm further in.
- **Easy to open for kids.** Kids should not have to pull the thin silicone. The face plate has a 2 mm rim that covers the silicone edge, and a fingernail notch under the chin, hidden from the front. The idea came from the nail notch on the back cap, which already worked well.

[image: face-module-v5-front.png] [image: face-module-v5-inside.png]

### What the hands found

- **A snap broke.** The tab on the back cap bent about 2.5%, across the print layers. PLA layers only take about 1–1.5%.
- **The module crept out,** even with the squeaker. Air pressure pushes on the back of the module with up to about 9 N on a hard squeeze, and only friction held it. **Idea:** an anchor that air pressure cannot push out but a hand can pull. I designed a thin lock ring that catches on the back of the opening's lip.
- **A domed back cap.** I asked for breathing holes for the sensor, a domed back for more room, and a held USB-C port. The new cap had longer snaps and the holes, but the USB-C port sat deep inside it, and the extra room in the dome could not hold anything. It fixed the snap and missed the point.

[image: face-cap-v6.png] [image: lock-ring.png]

### The skull

**Idea:** the ring, the cylinder shell and the domed cap are three parts doing one job. Make them one rounded shell, like an animal's skull.

- It is the face, the plug, the charging port and the protection for the sensor at once, and it gives the squishy toy a skull inside.
- Its inside is round too, so the battery and the sensor use the room.
- It is widest behind the opening's lip, so the silicone lip holds it against the air pressure without a separate ring.
- The USB-C port sits at the back surface, so you can plug in right away, like earbuds.
- A soldered board has only a few clean places to hold: the USB-C socket and the far edge. The skull holds the board exactly there.

[image: skull-module-v7.png]

**[TO FILL]** Which module I used in the final presentation, and whether the printed skull fits the cast and stops the creep.

## 8. Why the Screen Looks Like This

**Firmware.** The XIAO reads the sensor 50 times a second and sends only one number: how many hPa above resting. It learns the resting pressure in the first second and slowly follows changes in the room, but only while nobody squeezes.

```c++
float hPa = bmp.readPressure() / 100.0;
float delta = hPa - rest;                              // how far above resting air
if (delta < RESTING) rest += (hPa - rest) * DRIFT;     // follow slow drift only while nobody squeezes
String line = String(delta, 1) + "\n";
Serial.print(line);                                    // USB
if (Bluefruit.connected()) bleuart.print(line);        // Bluetooth (Nordic UART, name "Ppomo")
```

**From pressure to squeezes.** The page adds up pressure × time, so a long, slow hug counts as much as a quick, hard squeeze. Every squeeze puffs Ppomo at least one step, which also suits the short squeezes the squeaker makes. With the face plug in, the sealed body reads a small steady offset, so the page re-zeroes itself when a reading stays flat.

| Value | Number |
| --- | --- |
| Squeeze starts / ends | 3.0 / 1.5 hPa |
| Full | 60 hPa·s |
| Minimum step | 1/12 |
| Re-zero | 6 s flat |

**Design decisions:**

- **A jelly Ppomo with a curved bottom.** The physical Ppomo has a flat bottom, but a head is round, so the on-screen Ppomo has an arched bottom that sits on the head. It is see-through like jelly, with no outline.
- **It starts small.** It grows with every squeeze, so it starts small and never outgrows the screen.
- **An arcade-style layout.** For the show the monitor stands upright with a webcam on top. The webcam made people too big for an upright screen, so the camera became a window inside an arcade-style layout, after the arcade games I collected as references.
- **QR codes.** There was no way to keep the photo card, so the card has a QR code to save it and another to follow Ppomo on Instagram.

[image: kiosk-screens.png]

## 9. Testing

- **Playtest, Nov 24.** See section 4.
- **Real-setup test, Dec 7.** With the upright monitor and the webcam:
  - Ppomo sat on the forehead, so I changed how the top of the head is found and halved its size.
  - The buttons inside the camera view were too small, so they now scale with the screen.
  - When someone stood close, the top of the head left the frame: Ppomo stopped following and the speech bubble covered it. Now Ppomo slides down over the forehead and the bubble moves below it.
- **Final presentation, Dec 8.** **[TO FILL]** After class.

## 10. What I Learned

- **Check it in your hands.** The bottom lid and the domed cap both looked right on screen and failed in my hands. The slow return of the sealed body only showed up in a real cast.
- **Ask the people it is for.** I liked the cyan. My audience wanted clear pink.
- **Test the risky material small first.** A test cup of Mixol told me it would cure before I risked the final cast.
- **One form should do several jobs.** The body is the air bag. The face is the plug, the seal and the case. Each time I gave a function its own part, it failed: the button skeleton, then the ring + shell + cap. The skull is the same idea as the body.

## 11. Next: Winter Show (Dec 18–19)

- [ ] Fit and test the skull module
- [ ] A fabric cover
- [ ] Tuning on the sealed body with the squeaker
- [ ] Booth: a table against the wall, the upright screen with the webcam, a floor mark for where to stand

## 12. References

- Air-pressure sensing before me: the Martin Vigorimeter (grip strength measured as the air pressure in a squeezed bulb); TakkTile (barometer chips under rubber as touch sensors, Harvard).
- Smooth-On Ecoflex 00-30, Silc Pig and Mann Ease Release 200 technical sheets.
- Adafruit BMP280 and MPRLS guides; Seeed XIAO nRF52840 wiki; Adafruit Bluefruit nRF52 (BLEUart) library.
- MDN, Web Bluetooth API and Web Audio API; MediaPipe Face Detector; three.js.
- Tom Igoe's lessons and office hours.

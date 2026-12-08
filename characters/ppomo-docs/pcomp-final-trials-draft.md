# PComp Final: Trial and Error (draft)

Draft for the Notion page and the blog. Not published yet.
Every line comes from the project log, the commits or the doc source file. Items marked **[CHECK]** need the author's confirmation.

---

## 1. Parts: the sensor, the board and the battery

**Sensing a squeeze**
- FSR, then flex sensor: they worked on the bench, but a soft body does not pass force to one small spot reliably.
- Button skeleton: a printed skeleton with clicker buttons inside. After many versions I learned I had chosen the mechanism first and wrapped the form around it.
- Three borrowed pressure sensors (Nov 9): the MPX2102 is too weak without an amplifier, the MPXV parts are made for 5 V, and the MPRLS worked on the first try.
- Back to air pressure: the body itself can be the bulb.

**Replacing the borrowed sensor**
- The MPRLS had to go back to Tom, so I needed my own.
- I first chose the BMP580 (Dec 2), but it was online only, and I never ordered it.
- Dec 4: two Micro Center pickup orders were cancelled (BMP390 out of stock, BMP388).
- Dec 4: I bought a BMP280 at Micro Center. It reads up to 1100 hPa, about +90 hPa above normal air, which is more than a squeeze.

**Going wireless**
- The wired plug needed a hole under the mouth for four wires. I did not want a hole in the face, so I went wireless.
- Board: XIAO nRF52840 Plus (21 × 17.8 mm, Bluetooth, LiPo charging). The Nano 33 IoT is 45 mm long and has no charger.
- Battery: EEMB 150 mAh LiPo. Micro Center had no small LiPo. The Amazon package arrived in the mailroom the night before class, and I assembled overnight.
- The XIAO has only half-round pads, so resting it on a breadboard does not connect. I soldered four wires.

## 2. Silicone: the body

**First cast (Nov 27), clear**
- Ecoflex 00-30 and Ease Release 200 from Blick. Measured by volume, cured 4 hours. It came out in one piece and hollow.
- Problems: bubbles in the belly, a seam line, a 10 mm hole from the bridge post, and a 15 mm face tunnel.

**The belly and the bottom lid**
- I poured into the whole open bottom, so the outline of the opening showed on the belly. It looked ugly.
- Dec 4: a printed bottom lid with a raised patch to form the belly, one 16 mm pour hole, vents over the feet, no bridge post.
- It made the belly worse: the patch did not meet the body exactly, so a thin film and a drop-shaped line formed, and its print lines were stamped into the belly. Silicone also leaked at the seams.
- Dec 5: I went back to the open bottom and poured a little over the top.

**Color: clear → cyan → pink**
- Silicone needs silicone pigment (Silc Pig). At Blick every Silc Pig color but yellow was sold out.
- Dec 3: at The Compleat Sculptor I wanted pink, but the pink was a hot pink, and softening it would mean buying white too. To buy only one, I chose cyan.
- The cyan cast lost its clear look. I liked it, and I planned a fabric cover anyway.
- I asked someone from my target audience, a Gen Z woman from China. She liked the clear look and said Ppomo should be pink, like the Ppomo on the screen.
- Dec 5: I bought Mixol pink. A test cup set in about an hour.

**The final pink cast**
- I sprayed mold release only once. Before, I had sprayed too much and the cyan body came out oily.
- I mixed slightly more part A than part B to make it a bit firmer. (More B makes it softer and stickier.)
- I added only a tiny amount of pigment. That gave the clear, glowing pink.
- The cyan cast had come out short of silicone, so this time I poured plenty.
- The shop's tapes did not stick well, so I sealed the bottom of the mold with hot glue. That left the mold uneven, so it had to be propped up on both sides anyway.
- The silicone at the front of the belly opening is thin, and I was afraid it would tear. So I raised the back of the mold a little, and the front of the belly opening came out slightly thicker and rounder.
- Later I trimmed it with a knife. It did not come out pretty.

## 3. The face module

- **v1 (Nov 29):** a plug 0.5 mm bigger than the tunnel, with a rear ridge, a sled with two rails, and a hole under the mouth for wires.
- **v2 (Dec 4):** cork-shaped sides, a snap-in cap with the USB-C centred, a pull notch under the mouth.
- **Face candidates (Dec 4):** big round eyes, happy eyes, open smile. v3 used one of them with a separate face plate.
- **v3.1 (Dec 4):** the rails for the XIAO hit the soldered edge pins, so I removed them.
- **v4 (Dec 5):** everything inside the plug, with a USB-C stop so the board does not slide in when a cable is pushed.
- **Back to the original face (Dec 5):** the big eyes and the triangle mouth looked wrong, so I went back to the dot eyes, the nose and the "w" mouth.
- **v5 (Dec 5):** the bulge in the middle added no room and lifted the silicone at the front edge, so the plug became a straight taper (0.8 mm at the face, 0.5 mm behind).
- **Getting it out (Dec 5):** kids must open it easily without pulling the thin silicone. Cheek grips were tried and dropped. The plate got a 2 mm rim over the silicone and a hidden fingernail notch under the chin, like the notch on the back cap.
- **v5 cap (Dec 7):** one snap tab broke. It was 7.2 mm long and bent about 2.5%, across the print layers.
- **The module crept out (Dec 7):** a hard squeeze pushes the module out with up to about 9 N. I designed a lock ring.
- **v6 cap (Dec 7):** a dome back with longer snap tabs and breathing holes. But the USB-C sat deep inside a funnel, and the extra room in the dome could not hold anything.
- **v7 skull (Dec 7, for the Winter Show):** the ring, the cylinder shell and the dome cap become one round skull. Its inside is round too, so the battery and the sensor use the room. The USB-C sits at the surface.

## 4. Sound: the squeaker

- I bought a doll with a squeaker and liked the sound.
- My idea: let a little air out at the bottom through a squeaker. It makes a sound in your hands, it lowers the peak pressure that pushes the face out, and the sensor is sensitive enough not to need all of that pressure.
- The trade-off: a long, steady squeeze no longer builds up. Ppomo is pumped up with short squeezes instead.
- I took the squeaker out of the doll and put it into Ppomo.
- To hold it, I needed a space in the cast. The core's old post socket had been plugged with hot glue, so I drove a screw into it. The screw kept a space open in the cast, and the squeaker sits there.

## 5. Code: firmware and upload

- The firmware learns the resting pressure in the first second and sends only "hPa above resting", 50 times a second, over Bluetooth and USB.
- Dec 4: with the face plug in, the sealed body reads a steady offset, so the page re-zeroes itself (and Z re-zeroes by hand).
- My old macOS could not run the XIAO upload tool. On a school Mac the build stopped at `python`, and that Mac's developer tools were broken. Turning off the UF2 step fixed it.
- Dec 5: a sensor check sketch (I2C scan, chip ID, live pressure) before the real firmware.
- Netlify showed "Page not found" because `index.html` was buried inside folders. Uploading the `playtest` folder itself fixed it.

## 6. The web: the Ppomo on your head

- I rebuilt the screen with a new layout and its own look, different from the physical Ppomo.
- Dec 7 morning: no brown outline, see-through, a curved bottom so it sits on a round head, and a smaller start size so it does not outgrow the monitor.
- Dec 7 at school: Ppomo sat on the forehead, so I moved it up and halved its size, and made it more jelly-like.
- The upright monitor: a borrowed webcam made people too big, so the camera became a window inside an arcade-style layout, like the arcade references.
- The buttons inside the camera view were too small, so they now scale with the screen. The photo card had no way to be saved, so I added QR codes for the card and for Instagram.
- When someone stood close, the top of the head left the frame: Ppomo stopped following and the speech bubble covered it. Now Ppomo slides down and the bubble moves below it.

---

### Notes
- Dec 1 was listed as a user-testing day in the syllabus, but there was no test. I only reported my progress.

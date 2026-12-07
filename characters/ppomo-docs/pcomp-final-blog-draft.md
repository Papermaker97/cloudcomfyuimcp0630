# Ppomo — PComp Final

> **[TO FILL]** Hero photo: the physical Ppomo next to the portrait screen, with someone squeezing it.
> **[TO FILL]** Demo video link.

## 0. Project Summary

Ppomo is a squishy silicone companion that makes FOMO touchable. When you stand in front of the screen, a jelly-like Ppomo sits on top of your head. When you squeeze the physical Ppomo, the one on your head puffs up a little more with every squeeze. When it is full, you can keep a photo card of you and your Ppomo.

Inside, the body is a hollow silicone cast, so the whole body works as one air bag. A squeeze anywhere raises the air pressure. A pressure sensor inside the face module reads it, and a small Bluetooth board sends it to the screen. Ppomo does not diagnose anything. It only records that you squeezed and how hard, and it holds your FOMO for you.

## 1. Concept: Making FOMO Touchable

I started this project because I kept feeling FOMO: moving from Korea to New York, from art to tech, and from my twenties to my thirties. FOMO grows when it mixes with imagination. While I was preparing a magazine project about FOMO, I found one idea I wanted to keep:

**Making a frightening thing cute makes it easier to hold.**

A monster in a movie is scary, but a small figure of the same monster is not. That is not a cure, but it lowers the weight a little.

Three rules shaped Ppomo:

- **Ppomo holds your FOMO for you.** It does not "eat" FOMO. If it ate FOMO, it would go hungry on calm days, and calm days should be good days too.
- **It does not diagnose.** The sensor records a squeeze, its time and its pressure. It never says what you feel or why.
- **It never gets sick, sad or angry.** Not squeezing it is also fine.

The interaction: stand in front of the camera and Ppomo sits on your head. Squeeze the real Ppomo, and the one on your head grows.

## 2. How It Works

> **[TO FILL]** System diagram (update the playtest diagram: BMP280, XIAO, Bluetooth, portrait screen).

1. **Squeeze.** You squeeze the silicone body anywhere: top, sides, belly or rump.
2. **Air pressure.** The body is cast hollow and closed by the face module, so the air inside is pressed and its pressure rises.
3. **Sensor.** A BMP280 pressure sensor sits inside the face module, open to that air through breathing holes in the back cap.
4. **Board.** A Seeed XIAO nRF52840 Plus reads the sensor 50 times a second. It sends how far the pressure is above resting, in hPa, over Bluetooth (and the same numbers over USB).
5. **Screen.** The page counts squeezes and adds up how much you squeezed. The Ppomo on your head puffs up step by step.

## 3. The Road Here

This post covers the final week. The earlier steps are in my [Process Log] and [Week 13] posts. **[TO FILL: links]**

**Choosing how to sense a squeeze**

- **FSR, then flex sensor.** An FSR worked on the bench (0 at rest, 142–214 when squeezed). But a soft body does not pass force to one small spot reliably.
- **Button skeleton.** For a product I wanted wireless sensing, low cost, durability and easy assembly. So I tried a 3D-printed skeleton with clicker buttons inside. After many versions I learned that I chose the mechanism first and wrapped the form around it. Nothing reached a form I could print, squeeze and trust.
- **Three pressure sensors.** Tom lent me an MPRLS, an MPX2102ASX and an MPXV-series part.
  - The MPX2102 signal is too weak without an amplifier.
  - The MPXV parts are made for 5 V.
  - The MPRLS worked on the first try.
- **Back to air pressure.** I had left air pressure because every unit would need a rubber bulb, a tube and sealed joints. Researching molding changed that: **the body itself can be the bulb.** Cast it hollow, and the space inside is the air pocket.

**Playtest (Nov 24)**

I tested with a store-bought plush, a rubber bulb and the MPRLS. The feedback:

1. It would be better if it made sound.
2. People wanted the Ppomo on screen itself to grow.
3. People did not understand the UI at the bottom of the screen.

What I changed:

- I added sound and made the screen Ppomo itself puff up.
- I cleaned up the UI.
- I started casting the real body right away, because a bulb inside a doll does not let people squeeze freely, and bulb + tube + glue means three leak points.

## 4. Building the Body: A Hollow Silicone Cast

The body is cast in Ecoflex 00-30. The mold has four printed parts:

- Two halves, aligned by a tongue and groove and held by four M4 bolts.
- A core that makes the air space inside (a head pocket, a neck and a belly pocket). Its handle comes out through the face opening.
- A bridge with a post that keeps the core from floating.

After 4 hours of curing, the body came out in one piece, hollow.

> **[TO FILL]** Casting photos.

Problems and fixes:

- The bridge post left a 10 mm hole in the belly, so I designed a small belly plug with a barb.
- Bubbles in the belly.
- A seam in the middle.
- The face tunnel came out about 15 mm long, so I designed the face module to the real cast, not the CAD file.

## 5. The Face Module

The face is the one place nobody squeezes, so it became the opening. The face module is a plug that is the face, the seal and the case for all the electronics at once. You can pull it out to charge it, like a pair of earbuds.

**Up to v5**

- Everything is inside the plug: board, battery and sensor. Nothing hangs out of the body.
- A USB-C stop inside the shell keeps the board from sliding in when a cable is pushed in.
- The plug is tapered like a wine cork. It is 0.8 mm bigger than the opening at the face and 0.5 mm bigger further in. It presses hardest at the front edge and comes free as soon as it moves.
- A face plate with the original face (dot eyes, nose, "w" mouth) and a 2 mm rim covers the thin silicone edge. A fingernail notch at the bottom lets you lift it out.

**v6 back cap (final week)**

One of the snap tabs on the v5 cap broke. The tab was 7.2 mm long from its bump to its root and bent 0.85 mm, which is about 2.5% strain. It is printed standing up, so the layers run across the bend, and PLA layers only take about 1–1.5%.

- **Snap tabs.**
  - The new tabs run through slots and grow out of the dome wall, so they are 10.4 mm long.
  - They bend 0.6 mm, with a fillet at the root. That is about 0.8% strain.
  - The bump has a gentle front ramp (about 37°) for an easy push and a click, and a steep back (about 64°) so it holds.
- **Dome back.**
  - The flat back became a rounded cone section, 7 mm deep. The module goes into the silicone pocket nose first, and there is more room inside.
  - Every slope is 48° or less, so it prints on its flat back with no supports.
- **USB-C for kids.**
  - The board's end is held by small clamps on both sides.
  - A rounded tunnel (13.4 × 7.4 mm) with a funnel mouth leads the plug straight into the socket. Put the cable near the hole and push, and it slides in.
  - The board's end rests on the tunnel, so pulling the cable out does not drag the board.
- **Breathing holes.** Four 2.2 mm holes in the back face and two 2.5 mm holes on top, so the sensor reads the body's air.

**Lock ring (final week)**

When I squeezed hard, the face module slowly crept out of the face.

- **Why:** the air pressure pushes on the back of the module, about 880 mm². That is about 3.5 N at 40 hPa, and up to about 9 N on a hard squeeze. Only friction held it.
- **Where the ring sits:** the cast opening is narrow at the face (the lip) and wider behind it. A thin ring glued around the shell sits in that wider pocket.
- **How it holds:**
  - Its steep front face catches on the back of the lip, so air pressure cannot push the module out.
  - Its long back ramp lets the lip stretch over it when the module goes in.
  - Pulling the face plate by hand is much stronger than the air, so it still comes out.
- I made two heights (0.9 and 1.2 mm) to test.

> **[TO FILL]** Photos of the cap and ring, printed and fitted. **[TO FILL]** Does the ring stop the creep? (result)

## 6. Electronics & Firmware

**Parts**

| Part | Why |
| --- | --- |
| Seeed XIAO nRF52840 Plus | 21 × 17.8 mm, Bluetooth, built-in LiPo charging. The Nano 33 IoT was 45 mm long and has no charger. |
| EEMB LP401730 LiPo, 3.7 V 150 mAh | 31 × 17.5 × 4.3 mm, with a protection circuit. Fits behind the board. |
| BMP280 pressure sensor | The MPRLS was borrowed and has to go back. The BMP280 is small, runs on 3.3 V and talks I2C. It has no air port, so the whole board sits in Ppomo's air inside the module. It reads up to 1100 hPa, about +90 hPa above normal air, which is more than a squeeze. |

**Wiring** (4 wires): VIN → 3V3, GND → GND, SDA → D4, SCL → D5. Battery to the BAT+ / BAT− pads under the XIAO.

**Soldering**

- The XIAO has no pins, only half-round pads on its edges, so resting it on a breadboard does not connect. My first try uploaded, but the Serial Monitor stayed empty.
- I soldered four stranded wires (twisted and tinned) and led them upward, so the board lies flat.

**Uploading**

- My old macOS could not run the XIAO upload tool, so I used one of ITP's newer Macs.
- There the build stopped at a `python` step. Turning off the UF2 step in the board package settings fixed it.

**Firmware** (the core of it)

```cpp
float rest = 0;                      // resting pressure, learned at power on

void loop() {
  if (millis() < nextRead) return;
  nextRead = millis() + PERIOD;      // 50 readings a second

  float hPa = bmp.readPressure() / 100.0;
  float delta = hPa - rest;          // how far above resting air
  if (delta < RESTING) rest += (hPa - rest) * DRIFT;   // follow slow drift only while nobody squeezes
  led(LED_RED, delta > RESTING);

  String line = String(delta, 1) + "\n";
  Serial.print(line);                               // USB
  if (Bluefruit.connected()) bleuart.print(line);   // Bluetooth (Nordic UART, name "Ppomo")
}
```

The resting pressure is learned in the first second after power-on, so don't squeeze it then. After that it slowly follows changes in the room, like warm hands or weather, but only while nobody squeezes.

LEDs: blue blinks while waiting for Bluetooth and stays on when connected. Red means squeezed. Fast red blinking means the sensor is not found.

## 7. Device → Screen

The device only sends one number: hPa above resting. The page turns it into squeezes:

| Value | Number | What it does |
| --- | --- | --- |
| Threshold | 3.0 hPa | A squeeze starts above this (adjustable with keys) |
| Release | 1.5 hPa | A squeeze ends below this (the gap stops flicker) |
| Resting | 1.0 hPa | Below this, Ppomo counts as untouched |
| Full | 60 hPa·s | Pressure × time of squeezing that puffs Ppomo all the way |
| Minimum step | 1/12 | Every squeeze puffs at least one step, even a short one |
| Re-zero | 6 s flat | A reading that stays flat this long becomes the new zero |

Pressure × time rewards a long, slow hug as much as a quick hard squeeze.

The screen shows the mirrored camera:

- Ppomo sits on top of your head (face detection).
- It puffs up as the amount grows, and makes sound when you squeeze.
- When it is full, it asks what gave you FOMO today and makes a photo card.

For the final setup the monitor stands upright, with a webcam on top.

## 8. User Testing

**Playtest, Nov 24.** See section 3.

**User test, Dec 1.** **[TO FILL]** Who tried it, what they did, what they said.

**Real-setup test, Dec 7.** **[TO FILL]** What worked and what I changed. Changes I made that day after testing:

- Ppomo sat on the forehead instead of the head, so I changed how the top of the head is found.
- I halved its starting size and gave it a jelly look.
- On the portrait monitor the webcam made people too big, so the camera became a window inside an arcade-style layout.
- The buttons inside the camera view were too small, so they now scale with the screen.
- I added QR codes for the photo card and Instagram.

**Final presentation, Dec 8.** **[TO FILL]**

## 9. Challenges & What I Learned

- **A form should do several jobs.** In the button skeleton every function got its own part. The final design works because the body is the air bag, and the face is the plug, the seal and the case.
- **Test with my hands early.** Everything I checked only on screen failed in my hands. Everything that worked, I had printed and squeezed.
- **Print direction is part of the design.** The snap broke along the layers. The fix was geometry: a longer tab bends less for the same click.
- **Air pressure works both ways.** It senses every squeeze, and it also pushes the module out. The lock ring uses the cast's own shape to hold it.

## 10. Next: Winter Show (Dec 18–19)

- A fabric cover.
- A soap-water leak test of the sealed body.
- Tuning on the sealed body.
- Booth layout: a table against the wall, the upright screen with the webcam, one visitor at a time.

## 11. References

- Clicker references (MakerWorld): Clicking Orb, Clicky Clicker, Click-CLICK, Ultimate Button Clicker, ClickerSwitch.
- Air-pressure sensing before me: the Martin Vigorimeter (grip strength measured as the air pressure in a squeezed bulb); TakkTile (barometer chips under rubber as touch sensors, Harvard).
- Smooth-On Ecoflex 00-30 and Ease Release 200 technical sheets.
- Adafruit BMP280 and MPRLS guides; Seeed XIAO nRF52840 wiki.
- Tom Igoe's lessons and office hours.

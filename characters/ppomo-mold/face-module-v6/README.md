# Ppomo face cap v6

![v6 cap](face-cap-v6.png)

A new back cap for the **unchanged** v5 shell (`../face-module-v5/face-shell-v5.stl`) and the v5.1 face plate.
Made by `../make_face_cap_v6.py`.

| File | Print | Weight |
|---|---|---|
| `face-cap-v6.stl` | as exported: the flat back face on the bed, no supports | ~3.3 g |

PETG is best (it bends without cracking). PLA is OK. Use 4 walls and 0.2 mm layers.

## What changed from the v5 cap

- **Snap tabs**
  - The tabs are 10.4 mm long (v5: 7.2) and grow out of the dome wall through slots, with a fillet at the root.
  - Each tab bends 0.6 mm (v5: 0.85), which is about 0.8 % strain (v5: about 2.5 %).
  - The bump has a gentle front ramp (about 37°) for an easy push and a click. The back face is steep (about 64°), so the cap holds.
- **Dome back**
  - The back is a rounded cone section, 7 mm deep, so the cap goes into the silicone pocket nose first.
  - The back face is 27.8 x 12.6 mm, and every slope is 48° or less.
- **USB-C**
  - The XIAO stays where it is. The shell's stop finger still stops it when a plug is pushed in.
  - Clamps hold the last 1.5 mm of the board's end on both sides: under, beside, and over the outer edge only.
  - A rounded tunnel, 13.4 x 7.4 mm, with a 16.4 x 10.4 mm funnel mouth, leads the plug straight into the socket. The socket is 10.2 mm in from the back face.
  - The board's end rests on the tunnel and the clamps (5.5 mm²), so pulling the cable out does not drag the board back.
- **Breathing holes** for the pressure sensor:
  - 4 x 2.2 mm in the back face.
  - 2 x 2.5 mm on top of the dome.
  - The USB tunnel is open to the inside too.

## Checks (script output)

- The cap is one piece and symmetric.
- No overlap with the shell, the XIAO, its parts, the USB-C socket, the battery or the BMP280.
- With a tab pushed in 0.65 mm, it clears the shell wall.

## Fit test (not verified on the real parts yet)

1. **Cable.** Push your charging cable into the cap alone. The plug's plastic must go 10 mm into the 13.4 x 7.4 tunnel. Slim cables fit (the USB-C spec says ≤ 12.35 x 6.5). A thick braided plug may not fit.
2. **Board.** Slide the cap onto the XIAO's end. The board slot is 0.15 mm loose above and below. If it is tight, scrape it lightly.
3. **Snap.** Push the cap into the shell until it clicks. To take it off, pry at the fingernail notch on top of the shell.
4. **Optional.** For a rock-solid socket, put a small dab of hot glue between the board's far edge and the shell's stop finger. Then the plug forces go into the shell, not the snaps.

Written for the Ppomo project with help from Claude.

# Lock ring (face module creeping out)

Made by `../make_face_lock_ring.py`. It fits the unchanged v5 shell.

| File | Print | Weight |
|---|---|---|
| `lock-ring-0.9.stl` (softer) / `lock-ring-1.2.stl` (stronger) | as exported, thin back edge on the bed, 0.12–0.16 mm layers | ~0.4 g |

- **Why it creeps:** squeezing raises the pressure inside the body. That pushes the module out with about 3.5 N at 40 hPa, and up to about 9 N on a hard squeeze. Only friction holds it.
- **What the ring does:** it sits in the wider pocket just behind the silicone lip, 6.5 mm behind the face.
  - The front face is steep (60°), so the air pressure pushes it against the lip.
  - The back face is a long ramp. Going in, the lip stretches over it.
  - Pulling the face plate by hand stretches the lip over it again.
- **How much it sticks out (half-sizes):**
  - The shell is 20.65 x 11.65 at the ring. The lip is about 20.0 wide.
  - The crest is 21.55 (0.9 ring) or 21.85 (1.2 ring).
- **Fitting:**
  1. Slide the ring onto the shell from the back, before the cap goes on. The steep side faces the face.
  2. It stops by itself where the shell's taper matches its inside.
  3. Glue it there with gel super glue.
- **Test:** start with the 0.9 ring. If the module still creeps on hard squeezes, use the 1.2 ring.
- **Not verified on the real body yet:** the silicone sizes come from the mold model, not from measuring the cast.

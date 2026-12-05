# Ppomo face module v4

![v4](face-module-v4.png)

Everything (XIAO, battery, BMP280) inside the module. No rails. v2 cylinder shape. Face C plate glued on the front.

## Print (PLA or PETG, 4 walls)
| File | How | Weight |
|---|---|---|
| `face-shell-v4.stl` | face up, open back on the bed | ~10 g |
| `face-plate-v4.stl` | standing on its flat bottom edge, **brim on** | ~4 g |
| `face-cap-v4.stl` | flat on its outer face | ~2 g |

## Assemble
1. BMP280 flat on the floor of the shell, **pushed all the way to the front**, chip side up, pin row toward the back.
   A small piece of double-sided tape under it.
2. XIAO: components up, USB-C toward the cap. Its board edge sits against the inside of the cap, socket in the hole.
   **Hot glue** the socket/board edge to the inside of the cap (all around the socket, not on the edge pins).
3. Battery on top of the XIAO (a piece of tape between them).
4. Wires: from the BMP280 pins, around the side of the XIAO (there is ~9 mm free on each side).
5. Slide everything in and click the cap. The stop finger inside the front touches the far end of the XIAO
   (0.4 mm gap), so pushing the USB cable in cannot push the board inside.
6. Super glue (gel) the face plate on the front.

## Check numbers (from the model)
- BMP280 top to XIAO bottom 0.6 mm; battery bottom to the top of the XIAO's parts 0.4 mm.
- Battery 0.5 mm, BMP280 0.3 mm from the walls.
- Under the back half of the XIAO (USB-C end) 8.7 mm is free for the battery wires on its underside.
- Outside: 41.0 x 23.0 at the face, 42.2 x 24.2 mid-tunnel, 42.6 x 24.6 behind it (same as v2).
- Two 2.4 mm air holes in the cap, so the sensor reads the body's air even when the hot glue closes the USB-C gap.

Charge: pull the face out by the mouth, plug USB-C into the back of the module, push it back in.

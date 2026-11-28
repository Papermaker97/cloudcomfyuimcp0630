# Ppomo cover kit: make a sewing pattern for a fabric cover

Ppomo is a small, squishy silicone creature (about 75 x 110 x 52 mm) that lies on its flat bottom. It has two
small ears on the head and four little feet. People squeeze it, and a pressure sensor inside reads the squeeze,
so the cover must be thin and stretchy and must not make the body harder to squeeze.

## Files
| file | what it is |
|---|---|
| `ppomo-body-outer.stl` / `.obj` | the outside of the silicone body, 1:1, in millimetres, watertight, 30k triangles |
| `landmarks.json` | outlines and points on the body (see below) plus measurements |
| `ppomo-cover-preview.png` | the body with the landmarks drawn on it |

## Axes (units: mm)
- **+z is up.** Ppomo sits on its flat bottom at z = 0. The top of the back is at z = 52.2.
- **-y is the front** (the face). The face is at y = -55, the back end at y = +55.
- **x is left and right.** x = 0 is the middle. The body is 74.8 mm wide.

## Landmarks (in `landmarks.json`)
- `face_opening_outline`: a 40 x 22 mm rounded rectangle on the front, centred at x = 0, z = 17.5. A rigid
  printed face module sits flush in it; the face (eyes, nose, mouth) is printed on the module.
- `suggested_cover_opening`: 46 x 28 mm, 3 mm bigger than the face all round. The cover must leave this open.
  The owner pulls the face module out to charge it, so the opening must not shrink over the module.
- `belly_plug`: a printed plug (16 mm round, 1 mm thick) on the bottom near (0, 18, 0). Its position is
  approximate, not measured on the real cast. The bottom must stay reachable.
- `bottom_outline_z0`: the outline of the flat part of the bottom that touches the table.
- `centerline_profile_x0`: the side outline at x = 0. The cast has a thin mould seam here (over the top, down
  the front and the back). This is a good line for the cover's centre seam.
- `measurements`: girths around the body every 10 mm along y, and circumferences every 10 mm in height.

## What the cover must do
1. **Leave the face open** (`suggested_cover_opening`). Finish that edge cleanly, for example with a narrow
   facing or a fold-over binding. Do not use elastic that pulls inward over the face.
2. **Stay thin and stretchy.** Use 4-way stretch knit (spandex jersey) or minky with stretch.
   - Spandex: aim for 0 to 5 % negative ease.
   - Minky: about 2 mm positive ease.
3. **Bottom:** open, with an elastic or drawstring edge that sits just outside `bottom_outline_z0`. Then the
   cover slips on and off and the belly plug stays reachable. A covered bottom is also fine if it is a separate
   piece that opens with a slit or snaps.
4. **Ears and feet:** either cover them with small shaped pieces or darts, or leave holes so they poke through.
   Choose whichever gives fewer, simpler pieces, and say which you chose.
5. **Seam allowance 6 mm** (1/4 in), included on the pattern and marked.

## What to deliver
- A **1:1 printable PDF** on US Letter, with tiling and alignment marks if a piece is bigger than one page.
- A **50 mm test square** on the first page.
- Each piece labelled with its name, how many to cut (and "mirror" if needed), the grainline and the stretch
  direction, notches that match between pieces, the seam allowance line and the cutting line.
- Short **sewing steps**: the order of the seams and how to finish the face opening and the bottom edge.
- A **3D check**: put the flattened pieces back on the body and report the stretch, or a picture of the pieces
  laid on the model, so we can see nothing pulls too much.

## Suggested way to flatten
- Cut the surface along `centerline_profile_x0` (left and right halves are mirror images, so one piece cut twice
  mirrored). Remove the region inside `suggested_cover_opening` and below the bottom outline.
- Add extra cuts or darts where the surface curves too much to lie flat (the head-to-back dip, the ears, the
  feet). Then flatten with a low-distortion method (LSCM or ARAP, for example libigl or xatlas).
- Keep the area distortion under about 5 % in each piece.

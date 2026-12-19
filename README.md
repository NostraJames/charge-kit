# charge-kit

A hinged, single-plate, multi-colour carry case for three chargers: a WHOOP 4.0 slide-on battery
puck, a Garmin Fenix proprietary charging clip, and a Garmin Rally 210 pedal charger adapter, plus a
~2 m cable. Styled as industrial Alien-universe corporate hardware crossed with cyberpunk. The
lettering and hexagon "W" mark are original, not the film logo.

## Status

Scheme A "Nostromo Issue" is chosen and modelled in Blender. Nothing is printed yet, so fit, hinge and
latch are unverified. Pocket sizes are guesses (WHOOP 46 x 45, Fenix clip 35 x 29.6, Rally adapter
25 x 25; puck is 35-43 x 37-42 x 20 mm per spec, the others are not measured): measure the Fenix clip and
Rally adapter and edit `WHOOP`, `FENIX`, `RALLY` at the top of `case.py`.

## Build

Needs Blender (developed with 5.1) and the JetBrains Mono Nerd Font Bold at
`/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Bold.ttf` (edit `FONT` in `case.py`).

```
blender -b --python build.py          # writes print/*.stl and print/charge_kit.3mf
SAVE_BLEND=1 blender -b --python build.py   # also saves charge_kit.blend (git-ignored)
```

| File | What |
| --- | --- |
| `case.py` | All geometry, parametric (1 unit = 1 mm). |
| `build.py` | Builds the case, exports STLs and the coloured 3MF (lid open, print layout). |
| `print/charge_kit.3mf` | Slice this: black (Base, Lid), tan (Lid_Tan), yellow (Lid_Yellow). |
| `print/case_*.stl` | The same parts as separate STLs, plus `case_onecolor.stl`. |
| `mockup/index.html` | The colour-scheme mockup (schemes A-D). |

## Design

130 x 86 mm footprint, 26 mm base + 14 mm lid (40 mm closed). Print-in-place 5-knuckle hinge and flex
latch carried over from `charger-case`. Printed lying open on one A1 plate in black; the tan lettering,
plates and logo and the yellow hazard band are inlaid only in the first 0.6 mm of the lid top, so the AMS
changes colour in just the first three layers. Inside: WHOOP puck pocket, Fenix clip pocket, Rally
adapter pocket, an L-shaped cable bay with a spool post (about 2 m: fold it figure-8 rather than
winding), finger scoops, and pocket labels engraved in the lid ceiling.

The logo is an original hexagon-and-W mark, not the film's.

## Mockup

Open `mockup/index.html` in a browser (three.js bundled). Pick scheme A-D, drag to orbit, wheel to
zoom, slider opens the lid. URL options: `?s=A|B|C|D&lid=0..115&yaw=&pitch=&spin=0&ui=0`.

# Walt Disney's Carolwood Barn - Interactive 3D CAD & Version Comparison

Live Interactive WebGL2 Comparison Viewer: **https://EmitClaw.GitHub.io/walts-carolwood-barn/**

## Overview

Interactive Three.js WebGL2 viewer comparing the watertight 3D-printable CAD milestones for **Walt Disney's 1950 Carolwood Barn** (Holmby Hills / Griffith Park, 9-inch ~1:48 O-scale multi-color Bambu Lab P1S print kit):

- **v6.3 Original Modeler Flat-Pack Baseline**: 68 loose parts, 22 alignment pegs, 9 thick `6.50 mm` wall slabs, chunky `2.09 mm` proud window frames (`4.30 mm` mullions / `1.29 mm` bars), unpierced front bump-out south window, plain white hoist beam, and solid blind cupola walls.
- **v7.0 Peg-Free Thinned Lower-Wall Baseline**: Eliminated all 22 pegs, welded all 9 walls into a single shell (`2.80 mm` lower core, `6.50 mm` upper gables), sealed exterior West peg holes, trued the skewed North gable roof, and opened the front bump-out window.
- **v7.3 See-Through Dark-Core Cupola Edition**: Rebuilt the thin-walled `1.15 mm` white cupola with 12 cut-through arched windows + drop-in Dark Shingle Grey `Cupola_Shadow_Core` (pitch-dark inside without painting) + 2-tier overhanging shake cap, moved the Barn Red pulley hoist beam to the South ridge apex, and added the missing North hayloft door + T-strap hinges.
- **v7.4 True-Scale Thin-Wall & Ultra-Slim Flush Window Edition**: Carved all walls, upper gables (`Z = 0..107.8 mm`), and front bump-out walls to a uniform `1.65 mm` structural core (`-75%` thinner than `6.50 mm` gables), slimmed all 10 windows to `+0.04 mm` flush (`0.94 mm` casing depth, `0.74 mm` borders/mullions, `0.38 x 0.48 mm` Arachne muntins), and rebuilt `Main_Door_Frame` to `0.94 mm` flush.
- **v7.5 Straight-Pyramidal Cupola Roof & Photo-Counted Vertical Batten Edition (Latest)**: Replaced the convex/rounded `47 -> 37.8 deg` cupola roof dome with a crisp straight-sided `~53.4-55.2 deg` 4-sided square pyramid (`15.84 x 15.68 mm` eave tapering to a sharp `0.58 mm` copper apex, with `1` center split + `2` corner hip-shake lap edges on the lower course, `0` center split + `2` corner hip-shake lap edges on the upper course, and `4` smooth flat triangular copper cap faces matching `IMG_2793.JPG` & `IMG_2794.JPG`), and replaced `v6.3`'s over-dense `2.10 mm` fat wall battens (`42` East, `40` North) with exact photo-counted `0.90 mm` `1x2` redwood battens (`30` East, `29` North, `4` left of South door, `5` interior on Bump-Out South, `4` per Bump-Out side, `13` West Rear, `19` West Porch inner) plus grooved flat board doors (`7 + 7` boards on Main Double Barn Doors, `4` boards on Hayloft & Porch doors).

## Local Launch on Windows 11

Double-click `Launch_Local_Viewer_Win11.bat` in `Z:\3D Printing\Walt's Barn\Interactive_3D_Viewer\` to start a local HTTP server on `http://127.0.0.1:8766/index.html`.

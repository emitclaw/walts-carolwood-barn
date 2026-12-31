# Walt Disney's Carolwood Barn - Interactive 3D CAD & Version Comparison

Live Interactive WebGL2 Comparison Viewer: **https://EmitClaw.GitHub.io/walts-carolwood-barn/**

## Overview

Interactive Three.js WebGL2 viewer comparing the watertight 3D-printable CAD milestones for **Walt Disney's 1950 Carolwood Barn** (Holmby Hills / Griffith Park, multi-color Bambu Lab P1S print kit across **True HO Scale 1:87.1** and the prior **9-Inch ~1:50** editions):

- **v6.3 Original Modeler Flat-Pack Baseline**: 68 loose parts, 22 alignment pegs, 9 thick `6.50 mm` wall slabs, chunky `2.09 mm` proud window frames (`4.30 mm` mullions / `1.29 mm` bars), unpierced front bump-out south window, plain white hoist beam, and solid blind cupola walls.
- **v7.0 Peg-Free Thinned Lower-Wall Baseline**: Eliminated all 22 pegs, welded all 9 walls into a single shell (`2.80 mm` lower core, `6.50 mm` upper gables), sealed exterior West peg holes, trued the skewed North gable roof, and opened the front bump-out window.
- **v7.3 See-Through Dark-Core Cupola Edition**: Rebuilt the thin-walled `1.15 mm` white cupola with 12 cut-through arched windows + drop-in Dark Shingle Grey `Cupola_Shadow_Core` (pitch-dark inside without painting) + 2-tier overhanging shake cap, moved the Barn Red pulley hoist beam to the South ridge apex, and added the missing North hayloft door + T-strap hinges.
- **v7.4 True-Scale Thin-Wall & Ultra-Slim Flush Window Edition**: Carved all walls, upper gables (`Z = 0..107.8 mm`), and front bump-out walls to a uniform `1.65 mm` structural core (`-75%` thinner than `6.50 mm` gables), slimmed all 10 windows to `+0.04 mm` flush (`0.94 mm` casing depth, `0.74 mm` borders/mullions, `0.38 x 0.48 mm` Arachne muntins), and rebuilt `Main_Door_Frame` to `0.94 mm` flush.
- **v7.5 Straight-Pyramidal Cupola Roof & Photo-Counted Vertical Batten Edition (9-Inch Scale)**: Replaced the convex/rounded `47 -> 37.8 deg` cupola roof dome with a crisp straight-sided `~53.4-55.2 deg` 4-sided square pyramid and replaced `v6.3`'s over-dense `2.10 mm` fat wall battens (`42` East, `40` North) with exact photo-counted `0.90 mm` `1x2` redwood battens (`30` East, `29` North, `4` left of South door, `5+2` Bump-Out South, `4` per Bump-Out side, `13` West Rear, `19` West Porch inner) plus grooved flat board doors.
- **v7.6 True HO Scale (1:87.1) Google-Earth & Photo-Verified Edition**: Rebuilt the barn in exact **HO scale (`1:87.1`)** matched to Google Earth overhead measurements (`111.90 x 103.70 mm` wider-than-long main roof, `104.90 x 96.70 mm` walls, `117.00 mm` max depth with `24.50 x 13.30 mm` SE dispatcher bump-out, `59.50 mm` ridge, `70.00 mm` centered cupola, `26.20 mm` lean-to eave, `24.50 mm` doorway).
- **v7.8 Print-Hardened & Speed-Optimized HO Scale (1:87.1) Edition (Latest)**: Hardens `v7.6` for zero-failure, fast Bambu Lab P1S printing: restores a 100% dead-planar `306 mm^2` Layer-1 underside on `Small_Front_Roof` (fixing `v7.6`'s `0.0 mm^2` curved underside tilt), upgrades all 10 HO windows to full-nozzle `0.40 mm` muntins with `elefant_foot_compensation = 0` so zero glazing bars drop on Layer 1, gives the upside-down `Cupola_Base` a self-supporting `45 deg` water-table bevel + `3 mm` brim, anchors the `103.7 mm`-tall upright `Main_Roof` with a `6 mm` double-sided `outer_and_inner` brim + `reduce_crossing_wall = 1`, and adds targeted `1.42 mm` build-plate-only normal support under `Corral_Fence`'s horizontal rail spans.

## Local Launch on Windows 11

Double-click `Launch_Local_Viewer_Win11.bat` in `Z:\3D Printing\Walt's Barn\Interactive_3D_Viewer\` to start a local HTTP server on `http://127.0.0.1:8766/index.html`.

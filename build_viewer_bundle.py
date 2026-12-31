#!/opt/homebrew/bin/python3.14
"""
Packs the verified CAD meshes for Walt's Carolwood Barn across four major milestones:
  - v6.3 (Original Modeler Flat-Pack Baseline: 68 parts, 22 pegs, 6.50 mm walls, chunky 2.09 mm proud windows, blind cupola)
  - v7.0 (Peg-Free Thinned Lower-Wall Baseline: 2.80 mm lower walls, 6.50 mm upper gables, pre-photo window trim)
  - v7.3 (See-Through Dark-Core Cupola & 0.55 mm Window Edition: still had 6.50 mm upper gables & 1.95 mm deep window slabs)
  - v7.4 (True-Scale 1.65 mm Uniform Thin-Wall & Ultra-Slim Flush Window Edition: full-height 1.65 mm wall/gable core,
          +0.04 mm flush 0.74 mm window frames with 0.38 x 0.48 mm glazing muntins, rebuilt 0.94 mm flush Main Door Frame)
into a compact gzipped indexed binary bundle (`data/walts-barn-compare.bin.gz`) for 60-FPS Three.js WebGL2 comparison.
"""

import glob
import gzip
import json
import math
import os
import struct
import xml.etree.ElementTree as ET
import zipfile
import numpy as np

BARN_ROOT = "/Users/antigravity/3D Printing/Walt's Barn"
V63_CLEAN_DIR = os.path.join(BARN_ROOT, "Walt's Barn v7.0", "baseline_clean_9in_mm")
V63_RAW_9IN_DIR = os.path.join(
    BARN_ROOT,
    "Walt_s Barn v.6.3",
    "Walt's Barn 3D model - v.6.3-20260726T073504Z-1-001",
    "Walt_s Barn 3D model - v.6.3",
    "Walt_s Barn v.6.3 9in",
)
V70_ASM_DIR = os.path.join(BARN_ROOT, "Walt's Barn v7.0", "meshes_assembled_v7")
V73_ASM_DIR = os.path.join(BARN_ROOT, "Walt's Barn v7.3", "meshes_assembled_v7_3")
V74_ASM_DIR = os.path.join(BARN_ROOT, "Walt's Barn v7.4", "meshes_assembled_v7_4")
V75_ASM_DIR = os.path.join(BARN_ROOT, "Walt's Barn v7.5", "meshes_assembled_v7_5")
V76_ASM_DIR = os.path.join(BARN_ROOT, "Walt's Barn v7.6", "meshes_assembled_v7_6")
V78_ASM_DIR = os.path.join(BARN_ROOT, "Walt's Barn v7.8", "meshes_assembled_v7_8")
V79_ASM_DIR = os.path.join(BARN_ROOT, "Walt's Barn v7.9", "meshes_assembled_v7_9")
V80_ASM_DIR = os.path.join(BARN_ROOT, "Walt's Barn v8.0", "meshes_assembled_v8_0")
V81_ASM_DIR = os.path.join(BARN_ROOT, "Walt's Barn v8.1", "meshes_assembled_v8_1")
V82_ASM_DIR = os.path.join(BARN_ROOT, "Walt's Barn v8.2", "meshes_assembled_v8_2")
V83_ASM_DIR = os.path.join(BARN_ROOT, "Walt's Barn v8.3", "meshes_assembled_v8_3")
V83_3MF_PATH = os.path.join(BARN_ROOT, "Walt's Barn v8.3 (HO Scale 1-87.1) - P1S.3mf")

VIEWER_DIR = os.path.join(BARN_ROOT, "Interactive_3D_Viewer")
DATA_DIR = os.path.join(VIEWER_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

SCALE = 0.01  # 1 Three.js unit = 100 mm


def read_binstl_tris_mm(path, unit_mult=1.0):
    with open(path, "rb") as f:
        raw = f.read()
    ntri = struct.unpack("<I", raw[80:84])[0]
    dt = np.dtype([
        ("n", "<f4", (3,)),
        ("v0", "<f4", (3,)),
        ("v1", "<f4", (3,)),
        ("v2", "<f4", (3,)),
        ("attr", "<u2"),
    ])
    recs = np.frombuffer(raw, dtype=dt, offset=84, count=ntri)
    tris = np.empty((ntri, 3, 3), dtype=np.float32)
    tris[:, 0, :] = recs["v0"] * unit_mult
    tris[:, 1, :] = recs["v1"] * unit_mult
    tris[:, 2, :] = recs["v2"] * unit_mult
    return tris


def merge_stls_to_indexed_three(file_specs):
    blocks = [read_binstl_tris_mm(p, mult) for p, mult in file_specs]
    all_tris = np.concatenate(blocks, axis=0)
    m = len(all_tris)
    pts = np.empty((m * 3, 3), dtype=np.float32)
    for k in range(3):
        pts[k::3, 0] =  all_tris[:, k, 0] * SCALE
        pts[k::3, 1] =  all_tris[:, k, 2] * SCALE
        pts[k::3, 2] = -all_tris[:, k, 1] * SCALE

    q = np.round(pts * 100000.0).astype(np.int64)
    _, uniq_idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    uniq_v = pts[uniq_idx].astype(np.float32)
    idx = inv.astype(np.uint32)
    return uniq_v, idx


def extract_print_plates_from_3mf(tmf_path):
    ns = {
        "m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
        "p": "http://schemas.microsoft.com/3dmanufacturing/production/2015/06",
    }
    plate_tris_mm = {2: [], 3: [], 4: []}
    with zipfile.ZipFile(tmf_path, "r") as z:
        sub_meshes = {}
        for mn in sorted(n for n in z.namelist() if n.startswith("3D/Objects/") and n.endswith(".model")):
            rt_m = ET.fromstring(z.read(mn))
            for ob in rt_m.findall("m:resources/m:object", ns):
                oid = ob.attrib["id"]
                vs = np.array([[float(v.attrib["x"]), float(v.attrib["y"]), float(v.attrib["z"])] for v in ob.findall("m:mesh/m:vertices/m:vertex", ns)], dtype=np.float32)
                ts = np.array([[int(t.attrib["v1"]), int(t.attrib["v2"]), int(t.attrib["v3"])] for t in ob.findall("m:mesh/m:triangles/m:triangle", ns)], dtype=np.int32)
                sub_meshes[("/" + mn, oid)] = (vs, ts)

        rt3 = ET.fromstring(z.read("3D/3dmodel.model"))
        top_comps = {}
        for ob in rt3.findall("m:resources/m:object", ns):
            oid = ob.attrib["id"]
            comps = []
            for c in ob.findall("m:components/m:component", ns):
                tf = [float(x) for x in c.attrib["transform"].split()]
                R = np.array([[tf[0], tf[3], tf[6]], [tf[1], tf[4], tf[7]], [tf[2], tf[5], tf[8]]], dtype=np.float32)
                T = np.array([tf[9], tf[10], tf[11]], dtype=np.float32)
                comps.append((c.attrib["{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path"], c.attrib["objectid"], R, T))
            top_comps[oid] = comps

        build_items = {}
        for it in rt3.findall("m:build/m:item", ns):
            oid = it.attrib["objectid"]
            tf = [float(x) for x in it.attrib["transform"].split()]
            R = np.array([[tf[0], tf[3], tf[6]], [tf[1], tf[4], tf[7]], [tf[2], tf[5], tf[8]]], dtype=np.float32)
            T = np.array([tf[9], tf[10], tf[11]], dtype=np.float32)
            build_items[oid] = (R, T)

        ms = ET.fromstring(z.read("Metadata/model_settings.config"))
        plates = ms.findall("plate")
        gcols = int(math.ceil(math.sqrt(len(plates))))
        for pl in plates:
            pmd = {m.attrib["key"]: m.attrib["value"] for m in pl.findall("metadata")}
            pid = int(pmd["plater_id"])
            if pid not in plate_tris_mm:
                continue
            px0 = ((pid - 1) % gcols) * 307.2
            py0 = -((pid - 1) // gcols) * 307.2
            for ins in pl.findall("model_instance"):
                imd = {m.attrib["key"]: m.attrib["value"] for m in ins.findall("metadata")}
                oid = imd["object_id"]
                Rb, Tb = build_items[oid]
                for pth, sid, Rc, Tc in top_comps[oid]:
                    sv, st = sub_meshes[(pth, sid)]
                    vw = ((sv @ Rc.T) + Tc) @ Rb.T + Tb
                    vp = vw - np.array([px0 + 128.0, py0 + 128.0, 0.0], dtype=np.float32)
                    plate_tris_mm[pid].append(vp[st])

    out = {}
    for pid, blks in plate_tris_mm.items():
        all_t = np.concatenate(blks, axis=0)
        m = len(all_t)
        pts = np.empty((m * 3, 3), dtype=np.float32)
        for k in range(3):
            pts[k::3, 0] =  all_t[:, k, 0] * SCALE
            pts[k::3, 1] =  all_t[:, k, 2] * SCALE
            pts[k::3, 2] = -all_t[:, k, 1] * SCALE
        q = np.round(pts * 100000.0).astype(np.int64)
        _, uniq_idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
        out[f"plate_{pid}"] = (pts[uniq_idx].astype(np.float32), inv.astype(np.uint32))
    return out


def main():
    c63 = lambda fn: (os.path.join(V63_CLEAN_DIR, fn), 1.0)
    v70 = lambda fn: (os.path.join(V70_ASM_DIR, fn), 1.0)
    v73 = lambda fn: (os.path.join(V73_ASM_DIR, fn), 1.0)
    v74 = lambda fn: (os.path.join(V74_ASM_DIR, fn), 1.0)
    v75 = lambda fn: (os.path.join(V75_ASM_DIR, fn), 1.0)
    v76 = lambda fn: (os.path.join(V76_ASM_DIR, fn), 1.0)
    v78 = lambda fn: (os.path.join(V78_ASM_DIR, fn), 1.0)
    v79 = lambda fn: (os.path.join(V79_ASM_DIR, fn), 1.0)
    v80 = lambda fn: (os.path.join(V80_ASM_DIR, fn), 1.0)
    v81 = lambda fn: (os.path.join(V81_ASM_DIR, fn), 1.0)
    v82 = lambda fn: (os.path.join(V82_ASM_DIR, fn), 1.0)
    v83 = lambda fn: (os.path.join(V83_ASM_DIR, fn), 1.0)

    peg_files = sorted(glob.glob(os.path.join(V63_RAW_9IN_DIR, "*Peg*.stl")))
    wall_pegs = [(p, 1000.0) for p in peg_files if "PegPergola" not in os.path.basename(p)]
    cupola_peg = [(p, 1000.0) for p in peg_files if "PegPergola" in os.path.basename(p)]
    assert len(wall_pegs) == 21 and len(cupola_peg) == 1

    v63_walls = [
        c63("WallNorth.stl"), c63("WallEast.stl"), c63("WallSouth.stl"),
        c63("WallWest.001.stl"), c63("WallWest.002.stl"), c63("WallWest.003.stl"),
        c63("WallExtentEast.stl"), c63("WallExtentSouth.stl"), c63("WallExtentWest.stl"),
        c63("Fence_Large_w_Beams.stl"),
    ]
    v63_trim_white = (
        [c63(fn) for fn in sorted(os.listdir(V63_CLEAN_DIR)) if fn.startswith("WindowFrame") or fn.startswith("WindowPane")]
        + [c63("DoorMainFrame.stl"), c63("BeamNorth.stl")]
    )
    v63_roof = [c63("Roof_East.stl"), c63("Roof_West.stl"), c63("Roof_Extent_East.stl")]

    v70_walls = [v70("Walts_Barn_v7_Walls_Shell.stl"), v70("Walts_Barn_v7_Corral_Fence.stl")]
    v70_trim_white = (
        [v70(fn) for fn in sorted(os.listdir(V70_ASM_DIR)) if "_Win_" in fn]
        + [v70("Walts_Barn_v7_Main_Door_Frame.stl"), v70("Walts_Barn_v7_Hoist_Beam.stl")]
    )

    v73_walls = [
        v73("Walts_Barn_v7_3_Walls_Shell.stl"),
        v73("Walts_Barn_v7_3_Corral_Fence.stl"),
        v73("Walts_Barn_v7_3_Hoist_Beam.stl"),
    ]
    v73_trim_white = (
        [v73(fn) for fn in sorted(os.listdir(V73_ASM_DIR)) if "_Win_" in fn]
        + [v73("Walts_Barn_v7_3_Main_Door_Frame.stl")]
    )
    v73_roof = [v73("Walts_Barn_v7_3_Main_Roof.stl"), v73("Walts_Barn_v7_3_Small_Front_Roof.stl")]

    v74_walls = [
        v74("Walts_Barn_v7_4_Walls_Shell.stl"),
        v74("Walts_Barn_v7_4_Corral_Fence.stl"),
        v74("Walts_Barn_v7_4_Hoist_Beam.stl"),
    ]
    v74_trim_white = (
        [v74(fn) for fn in sorted(os.listdir(V74_ASM_DIR)) if "_Win_" in fn]
        + [v74("Walts_Barn_v7_4_Main_Door_Frame.stl")]
    )

    v75_walls = [
        v75("Walts_Barn_v7_5_Walls_Shell.stl"),
        v75("Walts_Barn_v7_5_Corral_Fence.stl"),
        v75("Walts_Barn_v7_5_Hoist_Beam.stl"),
    ]
    v75_trim_white = (
        [v75(fn) for fn in sorted(os.listdir(V75_ASM_DIR)) if "_Win_" in fn]
        + [v75("Walts_Barn_v7_5_Main_Door_Frame.stl")]
    )

    v76_walls = [
        v76("Walts_Barn_v7_6_Walls_Shell.stl"),
        v76("Walts_Barn_v7_6_Corral_Fence.stl"),
        v76("Walts_Barn_v7_6_Hoist_Beam.stl"),
    ]
    v76_trim_white = (
        [v76(fn) for fn in sorted(os.listdir(V76_ASM_DIR)) if "_Win_" in fn]
        + [v76("Walts_Barn_v7_6_Main_Door_Frame.stl")]
    )
    v76_roof = [
        v76("Walts_Barn_v7_6_Main_Roof.stl"),
        v76("Walts_Barn_v7_6_Small_Front_Roof.stl"),
    ]

    v78_walls = [
        v78("Walts_Barn_v7_8_Walls_Shell.stl"),
        v78("Walts_Barn_v7_8_Corral_Fence.stl"),
        v78("Walts_Barn_v7_8_Hoist_Beam.stl"),
    ]
    v78_trim_white = (
        [v78(fn) for fn in sorted(os.listdir(V78_ASM_DIR)) if "_Win_" in fn]
        + [v78("Walts_Barn_v7_8_Main_Door_Frame.stl")]
    )
    v78_roof = [
        v78("Walts_Barn_v7_8_Main_Roof.stl"),
        v78("Walts_Barn_v7_8_Small_Front_Roof.stl"),
    ]

    v79_walls = [
        v79("Walts_Barn_v7_9_Walls_Shell.stl"),
        v79("Walts_Barn_v7_9_Corral_Fence.stl"),
        v79("Walts_Barn_v7_9_Hoist_Beam.stl"),
    ]

    v80_walls = [
        v80("Walts_Barn_v8_0_Walls_Shell.stl"),
        v80("Walts_Barn_v8_0_Corral_Fence.stl"),
        v80("Walts_Barn_v8_0_Hoist_Beam.stl"),
    ]

    v81_walls = [
        v81("Walts_Barn_v8_1_Walls_Shell.stl"),
        v81("Walts_Barn_v8_1_Corral_Fence.stl"),
        v81("Walts_Barn_v8_1_Hoist_Beam.stl"),
    ]
    v81_trim_white = (
        [v81(fn) for fn in sorted(os.listdir(V81_ASM_DIR)) if "_Win_" in fn]
        + [v81("Walts_Barn_v8_1_Main_Door_Frame.stl")]
    )
    v81_roof = [
        v81("Walts_Barn_v8_1_Main_Roof.stl"),
        v81("Walts_Barn_v8_1_Small_Front_Roof.stl"),
    ]

    v82_walls = [
        v82("Walts_Barn_v8_2_Walls_Shell.stl"),
        v82("Walts_Barn_v8_2_Corral_Fence.stl"),
        v82("Walts_Barn_v8_2_Hoist_Beam.stl"),
    ]
    v82_roof = [
        v82("Walts_Barn_v8_2_Main_Roof.stl"),
        v82("Walts_Barn_v8_2_Small_Front_Roof.stl"),
    ]

    v83_walls = [
        v83("Walts_Barn_v8_3_Walls_Shell.stl"),
        v83("Walts_Barn_v8_3_Corral_Fence.stl"),
        v83("Walts_Barn_v8_3_Hoist_Beam.stl"),
    ]
    v83_trim_white = (
        [v83(fn) for fn in sorted(os.listdir(V83_ASM_DIR)) if "_Win_" in fn]
        + [v83("Walts_Barn_v8_3_Main_Door_Frame.stl")]
    )
    v83_roof = [
        v83("Walts_Barn_v8_3_Main_Roof.stl"),
        v83("Walts_Barn_v8_3_Small_Front_Roof.stl"),
    ]

    mesh_groups = {
        # --- v6.3 Original Baseline ---
        "v63_walls_red":         v63_walls,
        "v63_pegs_gold":         wall_pegs,
        "v63_trim_white":        v63_trim_white,
        "v63_roof_grey":         v63_roof,
        "v63_cupola_base_white": [c63("Roof_Pergola.stl")],
        "v63_cupola_peg_gold":   cupola_peg,
        "v63_cupola_cap_grey":   [c63("Roof_PergolaTop.stl")],

        # --- v7.0 Peg-Free Thinned Lower-Wall Baseline (reuses v73_roof_grey) ---
        "v70_walls_red":         v70_walls,
        "v70_trim_white":        v70_trim_white,
        "v70_cupola_base_white": [v70("Walts_Barn_v7_Cupola_Base.stl")],
        "v70_cupola_cap_grey":   [v70("Walts_Barn_v7_Cupola_Roof_Cap.stl")],

        # --- v7.3 See-Through Dark-Core Cupola & 0.55 mm Window Edition ---
        "v73_walls_red":         v73_walls,
        "v73_trim_white":        v73_trim_white,
        "v73_roof_grey":         v73_roof,
        "v73_cupola_base_white": [v73("Walts_Barn_v7_3_Cupola_Base.stl")],
        "v73_cupola_core_dark":  [v73("Walts_Barn_v7_3_Cupola_Shadow_Core.stl")],
        "v73_cupola_cap_grey":   [v73("Walts_Barn_v7_3_Cupola_Roof_Cap.stl")],

        # --- v7.4 True-Scale 1.65 mm Uniform Thin-Wall & Ultra-Slim Flush Window Edition ---
        "v74_walls_red":         v74_walls,
        "v74_trim_white":        v74_trim_white,

        # --- v7.5 Straight-Pyramidal Cupola Roof & Photo-Counted Vertical Batten Edition (9-Inch Scale) ---
        "v75_walls_red":         v75_walls,
        "v75_trim_white":        v75_trim_white,
        "v75_cupola_cap_grey":   [v75("Walts_Barn_v7_5_Cupola_Roof_Cap.stl")],

        # --- v7.6 True HO Scale (1:87.1) Google-Earth & Photo-Verified Edition ---
        "v76_walls_red":         v76_walls,
        "v76_trim_white":        v76_trim_white,
        "v76_roof_grey":         v76_roof,
        "v76_cupola_base_white": [v76("Walts_Barn_v7_6_Cupola_Base.stl")],
        "v76_cupola_core_dark":  [v76("Walts_Barn_v7_6_Cupola_Shadow_Core.stl")],
        "v76_cupola_cap_grey":   [v76("Walts_Barn_v7_6_Cupola_Roof_Cap.stl")],

        # --- v7.8 Print-Hardened True HO Scale (1:87.1) Edition ---
        "v78_walls_red":         v78_walls,
        "v78_trim_white":        v78_trim_white,
        "v78_roof_grey":         v78_roof,
        "v78_cupola_base_white": [v78("Walts_Barn_v7_8_Cupola_Base.stl")],

        # --- v7.9 Easy-Glue & Sealed-Wall Print-Hardened HO Scale (1:87.1) Edition ---
        "v79_walls_red":         v79_walls,
        "v79_cupola_base_white": [v79("Walts_Barn_v7_9_Cupola_Base.stl")],
        "v79_cupola_cap_grey":   [v79("Walts_Barn_v7_9_Cupola_Roof_Cap.stl")],

        # --- v8.0 Support-Calibrated, Beveled-Batten & Vaulted-Cupola HO Scale (1:87.1) Edition ---
        "v80_walls_red":         v80_walls,
        "v80_cupola_cap_grey":   [v80("Walts_Barn_v8_0_Cupola_Roof_Cap.stl")],

        # --- v8.1 Planar Flat-Shake Roofs & Self-Stopping Overlapping Trim HO Scale (1:87.1) Edition ---
        "v81_walls_red":         v81_walls,
        "v81_trim_white":        v81_trim_white,
        "v81_roof_grey":         v81_roof,
        "v81_cupola_base_white": [v81("Walts_Barn_v8_1_Cupola_Base.stl")],

        # --- v8.2 Sculpted-Shingle Straight Sharp-Edged Roofs & Self-Stopping Trim HO Scale (1:87.1) Edition ---
        "v82_walls_red":         v82_walls,
        "v82_roof_grey":         v82_roof,
        "v82_cupola_base_white": [v82("Walts_Barn_v8_2_Cupola_Base.stl")],

        # --- v8.3 Latest Photo-Verified Tall Gable, Square-Pane Windows, Hook-Free Ridge Beam & Sculpted Shingles HO (1:87.1) ---
        "v83_walls_red":         v83_walls,
        "v83_trim_white":        v83_trim_white,
        "v83_roof_grey":         v83_roof,
        "v83_cupola_base_white": [v83("Walts_Barn_v8_3_Cupola_Base.stl")],
        "v83_cupola_core_dark":  [v83("Walts_Barn_v8_3_Cupola_Shadow_Core.stl")],
        "v83_cupola_cap_grey":   [v83("Walts_Barn_v8_3_Cupola_Roof_Cap.stl")],
    }

    compiled = {}
    for key, specs in mesh_groups.items():
        compiled[key] = merge_stls_to_indexed_three(specs)

    plate_meshes = extract_print_plates_from_3mf(V83_3MF_PATH)
    compiled.update(plate_meshes)

    chunks = []
    meshes_meta = {}
    offset = 0
    total_tris = 0

    for key, (verts, idx) in compiled.items():
        vb = verts.tobytes()
        ib = idx.tobytes()
        v_off = offset
        chunks.append(vb)
        offset += len(vb)
        i_off = offset
        chunks.append(ib)
        offset += len(ib)

        nt = len(idx) // 3
        total_tris += nt
        meshes_meta[key] = {
            "v_offset": v_off,
            "v_floats": len(verts) * 3,
            "i_offset": i_off,
            "i_count": len(idx),
            "tris": nt,
        }
        print(f"  Packed {key:24s}: {len(verts):7,d} unique verts | {nt:7,d} tris")

    header = {
        "model": "Walt's Carolwood Barn (1950 Holmby Hills / Griffith Park) - Bambu Lab P1S 3D Print Kit",
        "versions": ["v6.3", "v7.0", "v7.3", "v7.4", "v7.5", "v7.6", "v7.8", "v7.9", "v8.0", "v8.1", "v8.2", "v8.3"],
        "scale_unit_mm": 100.0,
        "meshes": meshes_meta,
    }
    header_bytes = json.dumps(header, separators=(",", ":")).encode("utf-8")
    pad_len = (4 - ((4 + len(header_bytes)) % 4)) % 4
    if pad_len:
        header_bytes += b" " * pad_len

    payload = struct.pack("<I", len(header_bytes)) + header_bytes + b"".join(chunks)
    out_gz = os.path.join(DATA_DIR, "walts-barn-compare.bin.gz")
    with gzip.open(out_gz, "wb", compresslevel=9) as gf:
        gf.write(payload)

    raw_mb = len(payload) / (1024 * 1024)
    gz_mb = os.path.getsize(out_gz) / (1024 * 1024)
    print(f"\nBundle complete: {total_tris:,} triangles | Raw={raw_mb:.2f} MB -> Gzipped={gz_mb:.2f} MB ({out_gz})")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Render the ACTUAL computational mesh of the Ambr250 TARGET case (constant/polyMesh).

Unlike render_target_vessel.py (to-scale geometry drawing), this shows the cells the solver uses:
  * the `walls` patch split geometrically into side wall, floor, baffles (faces on the cardinal planes
    beyond r = 24 mm; createBaffles appended them to `walls`) and the sparge-tube end;
  * `freeSurface` and `sparger` patches;
  * the two MRF cellZones (rotatingZoneLower / Upper) from constant/polyMesh/cellZones;
  * the cells on the y = 0 plane (front faces of the cell layer just behind it, so each cell shows as its
    true quad face), coloured by MRF zone.

Also exports the same pieces as JSON for the interactive viewer (--json PATH).

Usage:  ~/cfdenv/bin/python render_target_mesh.py [--json figures/target_mesh_viewer.json]
Run from the case directory (needs constant/polyMesh; build it with ./Allmesh).
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np
import pyvista as pv

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures"
MM = 1e3


def zone_labels(name):
    text = (HERE / "constant/polyMesh/cellZones").read_text()
    m = re.search(name + r"\s*\{.*?cellLabels\s+List<label>\s*\d*\s*\((.*?)\)", text, re.S)
    return np.array(m.group(1).split(), int) if m else np.array([], int)


def load():
    stub = HERE / "case.foam"
    stub.touch(exist_ok=True)
    r = pv.OpenFOAMReader(str(stub))
    r.set_active_time_value(r.time_values[0])
    m = r.read()
    inner = m["internalMesh"].scale(MM)
    b = {k: m["boundary"][k].scale(MM) for k in m["boundary"].keys()}
    walls = b["walls"]
    c = walls.cell_centers().points
    rr = np.hypot(c[:, 0], c[:, 1])
    on_plane = (np.abs(c[:, 0]) < 0.15) | (np.abs(c[:, 1]) < 0.15)
    baffle = on_plane & (rr > 24.0) & (rr < 31.0) & (c[:, 2] > 0.05)
    floor = c[:, 2] < 0.05
    tube_end = (np.abs(c[:, 2] - 10.16) < 0.05) & (rr < 1.5)
    side = ~(baffle | floor | tube_end)
    parts = {
        "side wall": walls.extract_cells(np.where(side)[0]).extract_surface(),
        "floor": walls.extract_cells(np.where(floor)[0]).extract_surface(),
        "baffles": walls.extract_cells(np.where(baffle)[0]).extract_surface(),
        "free surface": b["freeSurface"].extract_surface(),
        "sparger": b["sparger"].extract_surface(),
    }
    zid = np.zeros(inner.n_cells)
    for k, z in enumerate(("rotatingZoneLower", "rotatingZoneUpper"), start=1):
        zid[zone_labels(z)] = k
    inner.cell_data["zone"] = zid
    zones = {z: inner.extract_cells(zone_labels(z)).extract_surface() for z in ("rotatingZoneLower", "rotatingZoneUpper")}
    # the single layer of cells just behind the y = 0 face plane; its front faces (y = 0) are the cells' own
    # faces, so they show as true quads (a slice filter would triangulate them)
    cy = inner.cell_centers().points[:, 1]
    layer = inner.extract_cells(np.where((cy > 0) & (cy < 1.2))[0]).extract_surface()
    fcp = layer.cell_centers().points
    # keep faces on y = 0, except where a baffle lies in that plane (|x| > 25 mm), which would z-fight
    on = (np.abs(fcp[:, 1]) < 1e-3) & (np.abs(fcp[:, 0]) < (1e3 * 0.03125 - 6.25))
    cut = layer.extract_cells(np.where(on)[0]).extract_surface()
    counts = dict(cells=inner.n_cells, baffle_faces=int(baffle.sum()), floor_faces=int(floor.sum()),
                  tube_end_faces=int(tube_end.sum()), side_faces=int(side.sum()),
                  zone_cells={z: int(len(zone_labels(z))) for z in zones})
    return inner, parts, zones, cut, counts


def render(inner, parts, zones, cut, counts):
    OUT.mkdir(exist_ok=True)
    # --- overview: half the vessel removed, cells on the y = 0 cut -----------------------------
    pl = pv.Plotter(off_screen=True, window_size=(2400, 2600))
    pl.enable_anti_aliasing("ssaa")
    pl.set_background("white", top="#e4ecf4")
    keep = lambda s: s.clip(normal=(0, -1, 0), origin=(0, 0.0, 0)) if s.n_cells else s
    pl.add_mesh(keep(parts["side wall"]), color="#c9d9e8", opacity=0.35, show_edges=True, edge_color="#7f95ab",
                line_width=0.6)
    pl.add_mesh(keep(parts["floor"]), color="#b8c6d4", show_edges=True, edge_color="#5d7186", line_width=0.6)
    pl.add_mesh(keep(parts["baffles"]), color="#8d99a6", show_edges=True, edge_color="#4a5561", line_width=0.6)
    pl.add_mesh(keep(parts["free surface"]), color="#4f9ad6", opacity=0.55, show_edges=True,
                edge_color="#2f6ea3", line_width=0.6)
    pl.add_mesh(cut, scalars="zone", cmap=["#eef2f6", "#f4a261", "#e9c46a"], clim=(0, 2), show_scalar_bar=False,
                show_edges=True, edge_color="#34495e", line_width=0.7)
    pl.add_mesh(parts["sparger"], color="#e63946", show_edges=True, edge_color="black", line_width=2)
    pl.add_point_labels(
        np.array([[0, 0, 70], [31, 0, 4], [0, 28, 62], [0, 0, 26], [0, 0, 56], [0, 0, 7.5]]),
        ["free surface (1,536 faces)", "floor", "baffle (zero-thickness, both sides wall)",
         f"MRF zone, lower ({counts['zone_cells']['rotatingZoneLower']:,} cells)",
         f"MRF zone, upper ({counts['zone_cells']['rotatingZoneUpper']:,} cells)",
         "sparger: 4 faces, 2.14 mm square, z = 10.16 mm"],
        font_size=26, point_size=8, point_color="#1d3557", text_color="#1d3557", shape_color="white",
        shape_opacity=0.85, always_visible=True)
    pl.add_text(f"stirredTank_aeration_Ambr250_target — computational mesh, {counts['cells']:,} cells "
                "(O-grid, 7 + 40 axial layers)\ncell faces on the y = 0 plane, MRF-zone cells shaded; "
                "front half removed",
                position="upper_left", font_size=14, color="#1d3557")
    pl.camera_position = [(95, -200, 165), (0, 0, 30), (0, 0, 1)]
    pl.camera.zoom(1.15)
    pl.screenshot(str(OUT / "target_mesh_3d.png"))
    pl.close()

    # --- close-up: the sparge outlet and lower MRF zone on the cut --------------------------
    pl = pv.Plotter(off_screen=True, window_size=(2400, 1800))
    pl.enable_anti_aliasing("ssaa")
    pl.set_background("white")
    cc = cut.cell_centers().points          # crop by cell centre: clip_box would re-triangulate the quads
    box = cut.extract_cells(np.where((np.abs(cc[:, 0]) < 20) & (cc[:, 2] < 30))[0]).extract_surface()
    pl.add_mesh(box, scalars="zone", cmap=["#eef2f6", "#f4a261", "#e9c46a"], clim=(0, 2), show_scalar_bar=False,
                show_edges=True, edge_color="#34495e", line_width=1.2)
    pl.add_mesh(pv.Line((-1.07, -0.3, 10.16), (1.07, -0.3, 10.16)), color="#e63946", line_width=10)
    pl.add_point_labels(np.array([[0, 0, 10.16], [-6, 0, 26.5]]),
                        ["sparger (red): 2.14 mm outlet face, gas enters the cell above",
                         "lower MRF zone cells (shaded): r < 16 mm, z 9–25 mm"],
                        font_size=28, point_size=10, text_color="#1d3557", shape_color="white", shape_opacity=0.9,
                        always_visible=True)
    pl.add_text("Close-up near the sparge outlet (cell faces on y = 0): core cells about 1.07 mm wide, 1.45 mm tall", position="upper_left",
                font_size=16, color="#1d3557")
    pl.camera_position = [(0, -80, 15), (0, 0, 15), (0, 0, 1)]
    pl.enable_parallel_projection()
    pl.camera.parallel_scale = 17
    pl.screenshot(str(OUT / "target_mesh_closeup.png"))
    pl.close()


def export_json(path, parts, zones, cut, counts):
    """Triangles + feature edges per layer, in mm, rounded, for the three.js viewer."""
    def tri(s, edges=True):
        t = s.triangulate().clean()
        out = {"v": np.round(t.points, 3).ravel().tolist(),
               "i": t.faces.reshape(-1, 4)[:, 1:].ravel().tolist()}
        if edges:
            e = s.extract_all_edges() if hasattr(s, "extract_all_edges") else s.extract_edges()
            e = e.clean()
            lines = e.lines.reshape(-1, 3)[:, 1:]
            out["e"] = np.round(e.points[lines].reshape(-1), 3).tolist()
        return out
    layers = {k: tri(v) for k, v in parts.items()}
    layers.update({k: tri(v, edges=False) for k, v in zones.items()})
    layers["cut y=0"] = tri(cut)
    Path(path).write_text(json.dumps({"counts": counts, "layers": layers}, separators=(",", ":")))
    print("wrote", path, f"{Path(path).stat().st_size/1e6:.2f} MB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    inner, parts, zones, cut, counts = load()
    print(counts)
    render(inner, parts, zones, cut, counts)
    if a.json:
        export_json(a.json, parts, zones, cut, counts)

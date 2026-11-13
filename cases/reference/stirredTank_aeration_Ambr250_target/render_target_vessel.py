#!/usr/bin/env python3
"""Dimensionally accurate 3-D render of the Ambr250 TARGET vessel (KLA_PLAN.md section 5.1).

Builds every part from the same numbers as make_target_mesh.py and draws:
  * the tapered vessel (60 mm at the base, widening 2.5 mm per 120 mm, 120 mm tall), as glass;
  * the 200 mL liquid (67.52 mm deep) and its free surface;
  * 4 baffles (6.25 mm wide from the average wall radius, full height);
  * the real dual 3-blade 45-degree pitched-blade impeller + shaft STL (D = 26 mm, mid-planes 17 / 47 mm),
    from stirredTank_Ambr250_AMI_Npfine/constant/triSurface/pbtImpeller.stl;
  * the sparge-tube outlet (2.14 mm square on the axis at z = 10.16 mm). The tube's routing (down beside the
    impeller, then under it to the axis) is illustrative: only the outlet face is in the CFD model;
  * optionally, the solved bubble plume: cells with gas fraction above a threshold at the latest time.

Pure visualisation; reads the case, writes figures/ only.
Usage:  ~/cfdenv/bin/python render_target_vessel.py [--no-bubbles]
"""
import argparse
import math
from pathlib import Path

import numpy as np
import pyvista as pv

import make_target_mesh as G

HERE = Path(__file__).resolve().parent
STL = HERE.parent / "stirredTank_Ambr250_AMI_Npfine" / "constant" / "triSurface" / "pbtImpeller.stl"
OUT = HERE / "figures"
H_VESSEL = 0.120
MM = 1e3                                   # render in millimetres


def frustum(z0, z1, n=160, cap_top=False):
    """Surface of revolution of the tapered wall between z0 and z1 (+ optional top disc), in mm."""
    th = np.linspace(0, 2 * np.pi, n)
    zs = np.array([z0, z1])
    T, Z = np.meshgrid(th, zs)
    R = G.radius(Z)
    grid = pv.StructuredGrid(R * np.cos(T) * MM, R * np.sin(T) * MM, Z * MM)
    surf = grid.extract_surface()
    if cap_top:
        surf = surf.merge(pv.Disc(center=(0, 0, z1 * MM), inner=0, outer=G.radius(z1) * MM, c_res=n))
    return surf


def solid_frustum(z0, z1, n=160):
    """Closed liquid volume (wall + floor + surface) as one surface, in mm."""
    wall = frustum(z0, z1, n)
    floor = pv.Disc(center=(0, 0, z0 * MM), outer=G.radius(z0) * MM, inner=0, c_res=n)
    top = pv.Disc(center=(0, 0, z1 * MM), outer=G.radius(z1) * MM, inner=0, c_res=n)
    return wall.merge(floor).merge(top), top


def baffles():
    out = []
    r_in = (G.R_AVG - G.W_BAFFLE) * MM
    for ang in (0, 90, 180, 270):
        z = np.array([0.0, H_VESSEL])
        r_out = G.radius(z) * MM
        # plate in the (r, z) plane at azimuth ang, 1 mm thick
        a = math.radians(ang)
        er, et = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        pts = []
        for zz, ro in zip(z * MM, r_out):
            for rr in (r_in, ro - 0.3):
                for tt in (-0.5, 0.5):
                    pts.append(er * rr + et * tt + np.array([0, 0, zz]))
        out.append(pv.PolyData(np.array(pts)).delaunay_3d().extract_surface())
    return out


def sparge_tube():
    """Illustrative L-shaped tube: down at r = 21 mm (45 deg, between blade tips and baffles), under the
    impeller to the axis at z = 8 mm, then a short riser ending at the outlet plane z = 10.16 mm."""
    zt, zo = 8.0, G.Z_SPARGE * MM
    a = math.radians(45)
    x, y = 21 * math.cos(a), 21 * math.sin(a)
    r_out = 1.75
    parts = [pv.Tube(pointa=(x, y, H_VESSEL * MM), pointb=(x, y, zt), radius=r_out, n_sides=40),
             pv.Tube(pointa=(x, y, zt), pointb=(0, 0, zt), radius=r_out, n_sides=40),
             pv.Tube(pointa=(0, 0, zt), pointb=(0, 0, zo), radius=r_out, n_sides=40)]
    for p in ((x, y, zt), (0, 0, zt)):
        parts.append(pv.Sphere(radius=r_out, center=p, theta_resolution=30, phi_resolution=30))
    outlet = pv.Disc(center=(0, 0, zo + 0.02), inner=0, outer=1.25, c_res=40)
    return parts, outlet


def mrf_zones():
    zs = []
    for zc in G.Z_IMP:
        zs.append(pv.Cylinder(center=(0, 0, zc * MM), direction=(0, 0, 1), radius=16.0, height=16.0,
                              resolution=100, capping=True))
    return zs


def bubble_plume(threshold=4e-4, max_pts=260, seed=1):
    """Cell centres where the solved gas fraction exceeds `threshold` (latest time), as 3 mm spheres."""
    stub = HERE / "case.foam"
    stub.touch(exist_ok=True)
    r = pv.POpenFOAMReader(str(stub))
    r.set_active_time_value(r.time_values[-1])
    m = r.read()["internalMesh"]
    a = np.asarray(m.cell_data["alpha.air"])
    c = m.cell_centers().points[a > threshold]
    if len(c) == 0:
        return None, r.time_values[-1]
    rng = np.random.default_rng(seed)
    c = c[rng.choice(len(c), size=min(max_pts, len(c)), replace=False)]
    c = c + rng.normal(scale=0.6e-3, size=c.shape)          # break up the cell-centre lattice
    glyphs = pv.PolyData(c * MM).glyph(geom=pv.Sphere(radius=1.5, theta_resolution=16, phi_resolution=16),
                                       scale=False, orient=False)
    return glyphs, r.time_values[-1]


def scene(pl, cutaway, bubbles):
    pl.set_background("white", top="#dfe8f2")
    glass = frustum(0.0, H_VESSEL)
    if cutaway:
        glass = glass.clip(normal=(0, -1, 0), origin=(0, 0, 0))
    pl.add_mesh(glass, color="#c9d9e8", opacity=0.22, smooth_shading=True, specular=0.9, specular_power=60)
    floor = pv.Disc(center=(0, 0, 0), outer=G.radius(0) * MM, inner=0, c_res=160)
    if cutaway:
        floor = floor.clip(normal=(0, -1, 0), origin=(0, 0, 0))
    pl.add_mesh(floor, color="#b8c6d4", opacity=0.6, smooth_shading=True)
    H = G.liquid_height()
    liquid, top = solid_frustum(0.0, H)
    if cutaway:
        liquid = liquid.clip(normal=(0, -1, 0), origin=(0, 0, 0))
        top = top.clip(normal=(0, -1, 0), origin=(0, 0, 0))
    pl.add_mesh(liquid, color="#4f9ad6", opacity=0.20, smooth_shading=True, specular=0.6)
    pl.add_mesh(top, color="#2f7fc4", opacity=0.45, smooth_shading=True, specular=1.0, specular_power=80)
    for b in baffles():
        if cutaway and b.center[1] < -5:
            continue
        pl.add_mesh(b, color="#9aa6b2", smooth_shading=True, specular=0.4)
    imp = pv.read(str(STL)).scale(MM)
    pl.add_mesh(imp, color="#aeb6bf", smooth_shading=False, specular=0.9, specular_power=30,
                ambient=0.25, diffuse=0.8)
    tube, outlet = sparge_tube()
    for t in tube:
        pl.add_mesh(t, color="#d9d9d9", smooth_shading=True, specular=0.8, opacity=0.95)
    pl.add_mesh(outlet, color="#e63946", smooth_shading=True)
    for z in mrf_zones():
        pl.add_mesh(z, color="#f4a261", opacity=0.10, smooth_shading=True)
        pl.add_mesh(z.extract_feature_edges(), color="#e76f51", line_width=1.5)
    tlab = None
    if bubbles:
        g, tlab = bubble_plume()
        if g is not None:
            pl.add_mesh(g, color="#f8fbff", opacity=0.55, smooth_shading=True, specular=1.0, specular_power=100)
    return H, tlab


def labels(pl, H, tlab):
    pts = np.array([[0, 0, H * MM + 3], [G.radius(0) * MM + 2, 0, 2], [G.radius(H_VESSEL) * MM + 2, 0, H_VESSEL * MM],
                    [14, 0, 17], [14, 0, 47], [0, 0, G.Z_SPARGE * MM - 1], [0, 27.5, 95], [0, -16, 60]])
    txt = [f"free surface: 200 mL, liquid depth {H*MM:.1f} mm, Ø {2*G.radius(H)*MM:.1f} mm",
           "Ø 60 mm at base",
           "Ø 65 mm at top (120 mm)",
           "3-blade 45° PBT, D 26 mm, z = 17 mm",
           "3-blade 45° PBT, D 26 mm, z = 47 mm",
           f"sparge-tube outlet, z = {G.Z_SPARGE*MM:.1f} mm (2.1 mm)",
           "4 baffles, 6.25 mm",
           "MRF zones (r 16 mm, ±8 mm)"]
    pl.add_point_labels(pts, txt, font_size=30, point_size=10, point_color="#1d3557", text_color="#1d3557",
                        shape_color="white", shape_opacity=0.85, always_visible=True, margin=4)
    sub = "Ambr250 target vessel, Xu 2017 Table 1 (KLA_PLAN.md §5.1) — to scale"
    if tlab is not None:
        sub += f"\nwhite spheres: sample of the solved bubble plume (gas fraction > 4e-4) at t = {tlab:g} s"
    pl.add_text(sub, position="upper_left", font_size=14, color="#1d3557")


def render(name, cutaway, bubbles, az, el, label=True):
    OUT.mkdir(exist_ok=True)
    pl = pv.Plotter(off_screen=True, window_size=(2400, 3000))
    pl.enable_depth_peeling(number_of_peels=12)
    pl.enable_anti_aliasing("ssaa")
    H, tlab = scene(pl, cutaway, bubbles)
    if label:
        labels(pl, H, tlab)
    pl.camera_position = [(0, -330, 110), (0, 0, 58), (0, 0, 1)]
    pl.camera.azimuth = az
    pl.camera.elevation = el
    pl.camera.zoom(0.95)
    pl.add_light(pv.Light(position=(150, -200, 250), focal_point=(0, 0, 50), intensity=0.6))
    out = OUT / name
    pl.screenshot(str(out))
    pl.close()
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-bubbles", action="store_true")
    a = ap.parse_args()
    render("target_vessel_3d.png", cutaway=False, bubbles=not a.no_bubbles, az=28, el=12)
    render("target_vessel_3d_cutaway.png", cutaway=True, bubbles=not a.no_bubbles, az=0, el=8)

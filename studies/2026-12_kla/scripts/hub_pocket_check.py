#!/usr/bin/env python3
"""hub_pocket_check.py: geometry check on F 300's trapped gas (user 2026-12-07). Analysis only, serial, no solver.

Pocket = F 300's trapped cells: time-mean alpha.air over the settled fields (t >= 0.8 s) > 0.3, not inlet cells (as
oneway_check.py). Reports:
  1. location: r, z, azimuth; nearest wall patch and distance (KD tree on wall-face centres); z relative to the nearest hub
     (hub r 2.5 mm, h 5 mm, centred on the impeller z) and shaft (r 2 mm); azimuth relative to the nearest blade face at the
     same height, signed in the direction of rotation (negative = behind the blade);
  2. mesh quality (checkMesh -writeFields on a copy of the mesh): non-orthogonality, skewness, cell volume, cell determinant,
     face weight, min pyramid volume; pocket vs the whole mesh, vs near-wall cells of the same hub elsewhere and of the other
     hub; whether the pocket holds the mesh's worst cells; snapping kinks: angle between each wall face's normal and those
     of its 8 nearest faces on the same patch, faces next to the pocket vs the rest of the patch and the other hub's patch;
  3. one-way comparison: one-way alpha (moved outlet, 300 rpm) in the same cells and in both hub regions;
  4. force balance: liquid velocity in the rotating frame (U - omega x r inside the MRF zones), grad(p) from postProcess,
     the bubble's relative velocity from the pressure gradient (quadratic drag: |u_rel| = u_slip sqrt(|grad p| / (rho_w g)),
     direction -grad p) and the resulting bubble velocity, in the pocket and in a 1 mm liquid shell around it;
  5. trapped-gas share at 300 and (if settled) 500 rpm from each case's twophase.json.
Work dir (scratch): a copy of F's mesh and settled fields with checkMesh's quality fields and grad(p), grad(p_rgh) written by
  checkMesh -constant -noTopology -writeFields '(nonOrthoAngle skewness cellVolume cellDeterminant faceWeight minPyrVolume)'
  postProcess -func 'grad(p)' -time '0.8:' ; postProcess -func 'grad(p_rgh)' -time '0.8:'
Outputs: results/hub_pocket_geometry_check.md / .json (the rounded-hub test section is kept from an existing report).
Usage: python3 hub_pocket_check.py --work DIR
"""
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ST = HERE.parent
REPO = ST.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "scripts" / "post"))
from foamio import read_internal  # noqa: E402
import twophase_v3 as T  # noqa: E402
from pocket_diag import vec, U_SLIP  # noqa: E402

F300 = ST / "cases" / "twophase" / "segment_m071_300rpm_tube20_2p"
F500 = ST / "cases" / "twophase" / "segment_m071_500rpm_tube20_2p"
OW300 = ST / "cases" / "bubble_oneway" / "segment_m071_300rpm_tube20_1way"
OUT = ST / "results" / "hub_pocket_geometry_check"
Z_IMP = (0.0238, 0.0538)
R_HUB, H_HUB, R_SHAFT = 0.0025, 0.005, 0.002
T0 = 0.8
RHO_W, G = 993.3, 9.81
QUAL = ("nonOrthoAngle", "skewness", "cellVolume", "cellDeterminant", "faceWeight", "minPyrVolume")
WALLS = ("impellerLower_hub", "impellerUpper_hub", "impellerLower_blades", "impellerUpper_blades", "shaft", "boss", "walls",
         "phProbe", "spargeTube")


def foam_list(path, kind):
    t = Path(path).read_text(errors="replace")
    m = re.search(r"^(\d+)\s*\n\(", t, re.M)
    n, body = int(m.group(1)), t[m.end():]
    if kind == "points":
        a = np.array(re.findall(r"\(([-\deE.+]+) ([-\deE.+]+) ([-\deE.+]+)\)", body[: n * 80]), float)
        return a[:n]
    if kind == "faces":
        return [list(map(int, f.split())) for f in re.findall(r"\d+\(([\d ]+)\)", body)][:n]
    raise ValueError(kind)


def boundary(case):
    t = (case / "constant" / "polyMesh" / "boundary").read_text()
    return {m.group(1): (int(m.group(3)), int(m.group(2))) for m in
            re.finditer(r"(\w+)\s*\{[^}]*?nFaces\s+(\d+);\s*startFace\s+(\d+);", t)}


def cell_zones(case, n):
    t = (case / "constant" / "polyMesh" / "cellZones").read_text(errors="replace")
    z = np.full(n, "", object)
    for m in re.finditer(r"(\w+)\s*\{\s*type\s+cellZone;\s*cellLabels\s+List<label>\s+(\d+)\s*\(([\d\s]+)\)", t):
        z[np.array(m.group(3).split(), int)] = m.group(1)
    return z


def wall_faces(case):
    pts = foam_list(case / "constant" / "polyMesh" / "points", "points")
    faces = foam_list(case / "constant" / "polyMesh" / "faces", "faces")
    B = boundary(case)
    ctr, nrm, area, patch, fl = [], [], [], [], []
    for name in WALLS:
        if name not in B:
            continue
        s, n = B[name]
        for f in faces[s:s + n]:
            p = pts[f]
            c = p.mean(0)
            a = 0.5 * np.sum([np.cross(p[i] - c, p[(i + 1) % len(f)] - c) for i in range(len(f))], axis=0)
            A = np.linalg.norm(a)
            ctr.append(c), nrm.append(a / max(A, 1e-30)), area.append(A), patch.append(name), fl.append(f)
    return np.array(ctr), np.array(nrm), np.array(area), np.array(patch), fl


def kink_angles(nrm, patch, fl):
    """max angle (deg) between a wall face's normal and the normals of the faces sharing an edge with it on the same patch."""
    edges = {}
    for i, f in enumerate(fl):
        for k in range(len(f)):
            e = (min(f[k], f[(k + 1) % len(f)]), max(f[k], f[(k + 1) % len(f)]), patch[i])
            edges.setdefault(e, []).append(i)
    out = np.zeros(len(fl))
    for fs in edges.values():
        if len(fs) == 2:
            i, j = fs
            ang = float(np.degrees(np.arccos(np.clip(np.dot(nrm[i], nrm[j]), -1, 1))))
            out[i], out[j] = max(out[i], ang), max(out[j], ang)
    return out


def pct(a, q=(5, 50, 95)):
    return [float(v) for v in np.percentile(a, q)] if len(a) else [float("nan")] * len(q)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    a_ = ap.parse_args()
    W = Path(a_.work)
    info = json.loads((F300 / "case.json").read_text())
    omega = float(info["omega"])
    ts = sorted((p for p in F300.iterdir() if p.is_dir() and re.fullmatch(r"[\d.]+", p.name) and float(p.name) >= T0 - 1e-9
                 and (p / "alpha.air").exists()), key=lambda p: float(p.name))
    last = ts[-1]
    x, y, z = (read_internal(last / f"C{c}") for c in "xyz")
    V = read_internal(last / "V")
    n = len(V)
    r = np.hypot(x, y)
    th = np.degrees(np.arctan2(y, x)) % 360
    alF = np.mean([read_internal(t / "alpha.air") for t in ts], axis=0)
    inlet = np.zeros(n, bool)
    inlet[T.inlet_cells(F300)] = True
    pk_all = (alF > T.TRAP_ALPHA) & ~inlet
    gas = alF * V
    hubreg = r < 0.012
    tube = pk_all & ~hubreg              # cluster next to the sparge-tube outlet (not inlet owner cells)
    pk = pk_all & hubreg                 # the hub / blade-root pocket
    zone = cell_zones(F300, n)

    # 1. location
    ctr, nrm, area, patch, fl = wall_faces(F300)
    tree = cKDTree(ctr)
    dwall, iw = tree.query(np.c_[x, y, z])
    npatch = patch[iw]
    zi = np.array(Z_IMP)[np.argmin(np.abs(z[:, None] - np.array(Z_IMP)[None]), 1)]
    dz = z - zi
    pw = gas[pk]
    cen = dict(r_mm=float(np.average(r[pk], weights=pw) * 1e3), z_mm=float(np.average(z[pk], weights=pw) * 1e3),
               theta_deg=float(np.degrees(np.arctan2(np.average(y[pk], weights=pw), np.average(x[pk], weights=pw))) % 360))
    loc = dict(n_cells=int(pk.sum()), gas_share_pct=float(gas[pk].sum() / gas.sum() * 100), volume_mm3=float(V[pk].sum() * 1e9),
               centroid=cen, r_mm=pct(r[pk] * 1e3), z_mm=pct(z[pk] * 1e3), dz_imp_mm=pct(dz[pk] * 1e3),
               impeller={f"{zz * 1e3:.1f}": int(np.sum(pk & (zi == zz))) for zz in Z_IMP},
               alpha_max=float(alF[pk].max()), dwall_mm=pct(dwall[pk] * 1e3),
               nearest_patch={p: int(np.sum(npatch[pk] == p)) for p in np.unique(npatch[pk])},
               zone={str(zz) or "static": int(np.sum(zone[pk] == zz)) for zz in np.unique(zone[pk])},
               all_trapped=dict(n=int(pk_all.sum()), gas_share_pct=float(gas[pk_all].sum() / gas.sum() * 100)),
               tube_cluster=dict(n=int(tube.sum()), gas_share_pct=float(gas[tube].sum() / gas.sum() * 100),
                                 r_mm=pct(r[tube] * 1e3) if tube.any() else None, z_mm=pct(z[tube] * 1e3) if tube.any() else None,
                                 nearest_patch={p: int(np.sum(npatch[tube] == p)) for p in np.unique(npatch[tube])}))
    # which blade, which side: OpenFOAM boundary normals point out of the fluid (into the solid); fluid-side normal = -n
    sgn = np.sign(omega)
    ib = iw[pk]
    nf = -nrm[ib]
    on_blade = np.isin(patch[ib], ("impellerLower_blades", "impellerUpper_blades"))
    etp = np.c_[-y[pk], x[pk], np.zeros(pk.sum())] / np.maximum(r[pk], 1e-12)[:, None]
    ub = np.nonzero(patch == "impellerUpper_blades")[0]
    rb = np.hypot(ctr[ub, 0], ctr[ub, 1])
    ang = np.degrees(np.arctan2(ctr[ub, 1], ctr[ub, 0])) % 360
    a0 = float(np.median(ang[(rb > 0.003) & (rb < 0.004)][:1])) if np.any((rb > 0.003) & (rb < 0.004)) else 0.0
    bidx_face = np.full(len(ctr), -1)
    bidx_face[ub] = np.round(((ang - a0) % 360) / 120).astype(int) % 3
    bi = bidx_face[ib]
    gw = gas[pk]
    loc["blade_side"] = dict(
        n_on_blades=int(on_blade.sum()),
        under_blade_gas_pct=float(gw[on_blade & (nf[:, 2] < 0)].sum() / gw.sum() * 100),
        over_blade_gas_pct=float(gw[on_blade & (nf[:, 2] >= 0)].sum() / gw.sum() * 100),
        leading_face_gas_pct=float(gw[on_blade & (sgn * np.sum(nf * etp, 1) > 0)].sum() / gw.sum() * 100),
        trailing_face_gas_pct=float(gw[on_blade & (sgn * np.sum(nf * etp, 1) <= 0)].sum() / gw.sum() * 100),
        per_blade_gas_pct={str(k): float(gw[on_blade & (bi == k)].sum() / gw.sum() * 100) for k in range(3)},
        r_on_blade_mm=pct(r[pk][on_blade] * 1e3))
    # vertical position relative to the hub faces of the nearest impeller
    below = pk & (dz < -H_HUB / 2)
    above = pk & (dz > H_HUB / 2)
    side = pk & (np.abs(dz) <= H_HUB / 2)
    loc["vs_hub"] = dict(below_hub=int(below.sum()), beside_hub=int(side.sum()), above_hub=int(above.sum()),
                         within_1mm_radially_of_hub_or_shaft=int(np.sum(pk & (r < R_HUB + 1e-3))))
    # azimuth relative to the nearest blade face at the same height (rotation sense omega about +z)
    sgn = np.sign(omega)
    bl = np.isin(patch, ("impellerLower_blades", "impellerUpper_blades"))
    bc = ctr[bl]
    rel = []
    for i in np.nonzero(pk)[0]:
        m = np.abs(bc[:, 2] - z[i]) < 1e-3
        if not m.any():
            continue
        bth = np.degrees(np.arctan2(bc[m, 1], bc[m, 0])) % 360
        d = ((th[i] - bth + 180) % 360) - 180
        rel.append(sgn * d[np.argmin(np.abs(d))])
    loc["azimuth_from_blade_deg"] = pct(np.array(rel)) if rel else None
    loc["azimuth_note"] = "signed in the direction of rotation: negative = behind the nearest blade face at that height"

    # 2. mesh quality
    Q = {q: read_internal(W / "constant" / q) if (W / "constant" / q).exists() else read_internal(W / "0" / q) for q in QUAL}
    hubn = int(np.argmin(np.abs(np.array(Z_IMP) - cen["z_mm"] * 1e-3)))
    hubp = ("impellerLower_hub", "impellerUpper_hub")[hubn]
    other = ("impellerLower_hub", "impellerUpper_hub")[1 - hubn]
    bp, bo = ("impellerLower_blades", "impellerUpper_blades")[hubn], ("impellerLower_blades", "impellerUpper_blades")[1 - hubn]
    dmax = float(np.percentile(dwall[pk], 95))
    root = r < 0.009
    same = np.isin(npatch, (hubp, bp)) & root & (dwall <= dmax) & ~pk_all
    oth = np.isin(npatch, (other, bo)) & root & (dwall <= dmax)
    qual = {}
    for q, v in Q.items():
        worst_hi = q in ("nonOrthoAngle", "skewness")
        p99 = np.percentile(v, 99 if worst_hi else 1)
        p95 = np.percentile(v, 95 if worst_hi else 5)
        inw = (v >= p95) if worst_hi else (v <= p95)
        qual[q] = dict(pocket=pct(v[pk]), same_hub_near_wall=pct(v[same]), other_hub_near_wall=pct(v[oth]), mesh=pct(v),
                       mesh_max=float(v.max()), mesh_min=float(v.min()), p99=float(p99),
                       pocket_share_in_worst5pct=float(np.mean(inw[pk]) * 100), mesh_share_in_worst5pct=5.0,
                       worst20_in_pocket=int(np.sum(pk[np.argsort(v)[-20:] if worst_hi else np.argsort(v)[:20]])))
    kink = kink_angles(nrm, patch, fl)
    rf = np.hypot(ctr[:, 0], ctr[:, 1]) < 0.009
    near = np.zeros(len(ctr), bool)
    dpk, _ = cKDTree(np.c_[x[pk], y[pk], z[pk]]).query(ctr, distance_upper_bound=1.0e-3)
    near = np.isfinite(dpk)
    sm = np.isin(patch, (hubp, bp)) & rf & ~near
    ot = np.isin(patch, (other, bo)) & rf
    kk = dict(near_pocket=pct(kink[near]), n_near=int(near.sum()), near_patches={str(p): int(np.sum(near & (patch == p))) for p in np.unique(patch[near])},
              same_patch_rest=pct(kink[sm]), other_hub=pct(kink[ot]),
              shaft=pct(kink[patch == "shaft"]), face_size_near_mm=pct(np.sqrt(area[near]) * 1e3),
              face_size_same_patch_mm=pct(np.sqrt(area[sm]) * 1e3), face_size_other_mm=pct(np.sqrt(area[ot]) * 1e3),
              share_near_over_30deg=float(np.mean(kink[near] > 30) * 100), share_same_over_30deg=float(np.mean(kink[sm] > 30) * 100),
              share_other_over_30deg=float(np.mean(kink[ot] > 30) * 100))
    worst_flag = any(qual[q]["pocket_share_in_worst5pct"] >= 50 or qual[q]["worst20_in_pocket"] >= 5 for q in ("nonOrthoAngle", "skewness"))
    kink_flag = kk["near_pocket"][2] > 1.5 * max(kk["other_hub"][2], 1e-9) and kk["near_pocket"][2] > 20
    # 3. one-way
    b = json.loads((OW300 / "bubble.json").read_text())
    alB = np.mean([read_internal(OW300 / t / "alpha") for t in b["fields_used"]], axis=0)
    gB = alB * V
    VL = V.sum()
    ow = dict(fields=b["fields_used"], pocket_alpha_mean=float(gB[pk].sum() / V[pk].sum()), pocket_alpha_max=float(alB[pk].max()),
              pocket_gas_share_pct=float(gB[pk].sum() / gB.sum() * 100), tank_alpha=float(gB.sum() / VL),
              F_pocket_alpha_mean=float(gas[pk].sum() / V[pk].sum()), F_tank_alpha=float(gas.sum() / VL), hubs={})
    for k, zz in zip(("lower", "upper"), Z_IMP):
        for tag, m in (("hub shell (r < 4 mm, |z - z_imp| < 4 mm)", (r < 0.004) & (np.abs(z - zz) < 0.004)),
                       ("below hub (r < 6 mm, 0-3 mm under the hub)", (r < 0.006) & (z < zz - H_HUB / 2) & (z > zz - H_HUB / 2 - 0.003))):
            ow["hubs"][f"{k} {tag}"] = dict(oneway_alpha=float(gB[m].sum() / V[m].sum()), oneway_alpha_max=float(alB[m].max()),
                                            oneway_ratio_to_tank=float(gB[m].sum() / V[m].sum() / (gB.sum() / VL)),
                                            F_alpha=float(gas[m].sum() / V[m].sum()), F_alpha_max=float(alF[m].max()),
                                            F_ratio_to_tank=float(gas[m].sum() / V[m].sum() / (gas.sum() / VL)), n=int(m.sum()))
    # 4. force balance (time means over the settled fields with grad(p))
    tw = [t for t in sorted((p for p in W.iterdir() if p.is_dir() and re.fullmatch(r"[\d.]+", p.name)), key=lambda p: float(p.name))
          if (t / "grad(p)").exists()]
    U = np.mean([vec(t / "U.water") for t in tw], axis=0)
    gp = np.mean([vec(t / "grad(p)") for t in tw], axis=0)
    gpr = np.mean([vec(t / "grad(p_rgh)") for t in tw], axis=0)
    rot = zone != ""
    Ur = U.copy()
    Ur[rot] -= np.cross(np.array([0, 0, omega]), np.c_[x, y, np.zeros(n)][rot])
    er = np.c_[x, y, np.zeros(n)] / np.maximum(r, 1e-12)[:, None]
    et = np.c_[-y, x, np.zeros(n)] / np.maximum(r, 1e-12)[:, None]
    gmag = np.linalg.norm(gp, axis=1)
    urel = -U_SLIP * np.sqrt(gmag / (RHO_W * G))[:, None] * gp / np.maximum(gmag, 1e-30)[:, None]
    ub = Ur + urel
    dsh, _ = cKDTree(np.c_[x[pk], y[pk], z[pk]]).query(np.c_[x, y, z], distance_upper_bound=1e-3)
    shell = np.isfinite(dsh) & ~pk & (alF < 0.05)
    fb = {}
    for tag, m in (("pocket", pk), ("liquid shell (1 mm)", shell)):
        wv = V[m]
        av = lambda a: float(np.average(a[m], weights=wv))  # noqa: E731
        fb[tag] = dict(n=int(m.sum()), uz_liq_abs=av(U[:, 2]), ur_liq_rot=av(np.sum(Ur * er, 1)), ut_liq_rot=av(np.sum(Ur * et, 1)),
                       uz_liq_rot=av(Ur[:, 2]), ut_liq_abs=av(np.sum(U * et, 1)),
                       dpdr=av(np.sum(gp * er, 1)), dpdz=av(gp[:, 2]), dprgh_dr=av(np.sum(gpr * er, 1)), dprgh_dz=av(gpr[:, 2]),
                       hydro_dpdz=-RHO_W * G, centrifugal_rho_ut2_r=float(np.average((RHO_W * np.sum(U * et, 1) ** 2 / np.maximum(r, 1e-6))[m], weights=wv)),
                       ur_rel=av(np.sum(urel * er, 1)), uz_rel=av(urel[:, 2]),
                       ur_bubble=av(np.sum(ub * er, 1)), uz_bubble=av(ub[:, 2]), ut_bubble=av(np.sum(ub * et, 1)))
    # 5. trapped share by speed
    tsh = {}
    for rpm, c in ((300, F300), (500, F500)):
        j = c / "twophase.json"
        if j.exists():
            o = json.loads(j.read_text())
            tr = o.get("trapped") or []
            cj = json.loads((c / "case.json").read_text())
            st = [w for w in tr if w["t"] >= T0 - 1e-9]
            tsh[rpm] = dict(settled=bool((cj.get("stop_rule") or {}).get("met")), t_end=tr[-1]["t"] if tr else None,
                            share_last=tr[-1]["share_pct"] if tr else None,
                            share_settled_range=[min(w["share_pct"] for w in st), max(w["share_pct"] for w in st)] if st else None,
                            a_excl_over_a=float(np.mean([w["a_excl"] / w["a"] for w in st])) if st else None,
                            holdup=tr[-1]["holdup"] if tr else None, holdup_excl=tr[-1]["holdup_excl"] if tr else None,
                            a=tr[-1]["a"] if tr else None, a_excl=tr[-1]["a_excl"] if tr else None, flag=o.get("trapped_flag"))
    R = dict(generated=datetime.now().isoformat(timespec="minutes"), fields=[t.name for t in ts], location=loc, quality=qual, kink=kk,
             worst_flag=worst_flag, kink_flag=kink_flag, hub=hubp, oneway=ow, force=fb, trapped_by_speed=tsh, u_slip=U_SLIP, omega=omega)
    OUT.with_suffix(".json").write_text(json.dumps(R, indent=1, default=float))
    report(R)
    print(f"written {OUT.with_suffix('.md')}")


def report(R):
    f3 = lambda v: "-" if v is None else f"{v:.3g}"  # noqa: E731
    P = lambda a, s="{:.3g}": " / ".join(s.format(v) for v in a)  # noqa: E731
    L0 = R["location"]
    c = L0["centroid"]
    old = OUT.with_suffix(".md").read_text() if OUT.with_suffix(".md").exists() else ""
    keep = old[old.index("## 6. Rounded-hub test"):] if "## 6. Rounded-hub test" in old else \
        "## 6. Rounded-hub test (prepared after F 500; not run)\n\nPending: prepared when F 500 finishes.\n"
    L = ["# Geometry check on F 300's trapped gas (hub pocket)", "",
         f"Generated {R['generated']} by `scripts/hub_pocket_check.py` (`results/hub_pocket_geometry_check.json`). Two-phase F 300 "
         f"(`cases/twophase/{F300.name}`, moved outlet, no blending), settled fields {', '.join(R['fields'])} s. Pocket = cells "
         f"with time-mean α > {T.TRAP_ALPHA} over those fields, not the inlet's own face cells (as `scripts/oneway_check.py`). "
         "Model results only. Mesh-quality fields and pressure gradients from a scratch copy of the mesh and fields "
         "(checkMesh -writeFields, postProcess grad(p), grad(p_rgh)); nothing in the case was changed.", "",
         "## Summary", "",
         f"- **Trapped cells split in two:** {L0['all_trapped']['n']} cells ({L0['all_trapped']['gas_share_pct']:.1f} % of the gas, time mean) = "
         f"a cluster at the sparge-tube outlet ({L0['tube_cluster']['n']} cells next to the inlet cells, {L0['tube_cluster']['gas_share_pct']:.1f} %) "
         f"+ the **pocket at the upper impeller** ({L0['n_cells']} cells, {L0['gas_share_pct']:.1f} %). Everything below is the pocket.",
         f"- **Where:** centroid r {c['r_mm']:.1f} mm, z {c['z_mm']:.1f} mm; on the blade surfaces at the root "
         f"(r {P(L0['blade_side']['r_on_blade_mm'], '{:.1f}')} mm, 5/50/95 %), within {L0['dwall_mm'][1]:.2f} mm of the wall "
         f"(nearest wall: {', '.join(f'{k} {v}' for k, v in L0['nearest_patch'].items())}), beside the hub ({L0['vs_hub']['beside_hub']} cells "
         f"within its height, {L0['vs_hub']['below_hub']} below, {L0['vs_hub']['above_hub']} above). Gas under the blades (downward-facing "
         f"surface) {L0['blade_side']['under_blade_gas_pct']:.0f} %, on top {L0['blade_side']['over_blade_gas_pct']:.0f} %; leading face "
         f"{L0['blade_side']['leading_face_gas_pct']:.0f} %, trailing {L0['blade_side']['trailing_face_gas_pct']:.0f} %; per blade "
         f"{', '.join(f'{v:.0f} %' for v in L0['blade_side']['per_blade_gas_pct'].values())}.",
         f"- **Mesh:** {'**FLAG**: the pocket coincides with the worst cells' if R['worst_flag'] else 'the pocket does not coincide with the worst cells'}; "
         f"{'**FLAG**: snapping kink at the pocket' if R['kink_flag'] else 'no snapping kink beyond the same region of the other impeller'} (sections 2, 2b).",
         f"- **One-way:** mean α in the pocket cells {R['oneway']['pocket_alpha_mean']:.2e} ({R['oneway']['pocket_alpha_mean'] / R['oneway']['tank_alpha']:.1f}× "
         f"its tank mean) vs F {R['oneway']['F_pocket_alpha_mean']:.2f} (section 3).",
         f"- **Force balance (section 4):** in the pocket the liquid flows down at {R['force']['pocket']['uz_liq_rot']:+.3f} m/s and the bubbles' "
         f"buoyant rise relative to it is {R['force']['pocket']['uz_rel']:+.3f} m/s, so their net vertical velocity is "
         f"{R['force']['pocket']['uz_bubble']:+.3f} m/s; the radial pressure gradient "
         f"({R['force']['liquid shell (1 mm)']['dpdr']:+.0f} Pa/m in the liquid around it, about {R['force']['liquid shell (1 mm)']['dpdr'] / (RHO_W * G):.2f} g, "
         "the swirl's centripetal gradient) drives bubbles inward, toward the hub. Under a 30° blade the underside is a roof: "
         "gas that rises into the blade-root corner meets the blade above, the hub on the inside and downflow below.",
         "- **Reading (hypothesis, not tested):** the pocket is a geometric trap under the blade roots, not a mesh defect. The uneven "
         "share between the three identical blades points to the frozen-rotor (MRF) set-up: the blades stay at fixed positions relative "
         "to the static sparge plume, so the same blades always receive the gas. On a rotating impeller every blade would pass "
         "through the plume.", "",
         "## 1. Location", "",
         f"Percentiles 5 / 50 / 95: r {P(L0['r_mm'], '{:.2f}')} mm; z {P(L0['z_mm'], '{:.2f}')} mm; z − z_impeller {P(L0['dz_imp_mm'], '{:+.2f}')} mm; "
         f"distance to the nearest wall {P(L0['dwall_mm'], '{:.2f}')} mm. Hub r {R_HUB * 1e3:g} mm, h {H_HUB * 1e3:g} mm (faces at z_imp ± 2.5 mm); "
         f"shaft r {R_SHAFT * 1e3:g} mm; blade roots inside the hub side wall (r_root 2 mm), blades extend z_imp ± 5.9 mm.", "",
         f"- cells by impeller (nearest z): {L0['impeller']}; by MRF zone: {L0['zone']}; within 1 mm radially of the hub/shaft surface: "
         f"{L0['vs_hub']['within_1mm_radially_of_hub_or_shaft']}",
         f"- azimuth from the nearest blade face at the same height (5 / 50 / 95 %): "
         f"{P(L0['azimuth_from_blade_deg'], '{:+.0f}') if L0['azimuth_from_blade_deg'] else '-'}° ({L0['azimuth_note']})",
         f"- α max {L0['alpha_max']:.2f}; pocket volume {L0['volume_mm3']:.2f} mm³", "",
         "## 2. Mesh quality in the pocket", "",
         "Percentiles 5 / 50 / 95. 'Same impeller, rest' = cells whose nearest wall is the same impeller's hub or blades, at r < 9 mm "
         "(blade-root region), at most as far from the wall as 95 % of the pocket, outside the trapped cells; 'other impeller' = the "
         "same band at the other impeller (same geometry and refinement).", "",
         "| quantity | pocket | same impeller, rest | other impeller | whole mesh | mesh worst | pocket cells in the mesh's worst 5 % | of the 20 worst cells in the pocket |",
         "|---|---|---|---|---|---|---|---|"]
    for q, v in R["quality"].items():
        hi = q in ("nonOrthoAngle", "skewness")
        L.append(f"| {q} | {P(v['pocket'])} | {P(v['same_hub_near_wall'])} | {P(v['other_hub_near_wall'])} | {P(v['mesh'])} | "
                 f"{f3(v['mesh_max'] if hi else v['mesh_min'])} | {v['pocket_share_in_worst5pct']:.0f} % | {v['worst20_in_pocket']} |")
    k = R["kink"]
    L += ["", "Flag rule (set here): the pocket coincides with the worst cells if ≥ 50 % of its cells are in the mesh's worst 5 % or "
          "≥ 5 of the 20 worst cells lie in it (non-orthogonality or skewness). checkMesh itself: mesh OK, max non-orthogonality "
          "64.8°, max skewness 3.96 (thresholds 70 and 4).", "",
          "### 2b. Snapping kinks", "",
          "Largest angle between a wall face's normal and those of the faces sharing an edge with it on the same patch (percentiles "
          "5 / 50 / 95, degrees). The geometry's own edges (blade edges and thickness, hub ends, hub to shaft) give large values "
          "wherever they are; a kink is a value at the pocket clearly above the same region of the other impeller.", "",
          "| wall faces (hub + blades, r < 9 mm) | angle (°) | faces > 30° | face size (mm) |", "|---|---|---|---|",
          f"| within 1 mm of the pocket ({k['n_near']}: {', '.join(f'{a} {b}' for a, b in k['near_patches'].items())}) | {P(k['near_pocket'], '{:.1f}')} | "
          f"{k['share_near_over_30deg']:.0f} % | {P(k['face_size_near_mm'], '{:.2f}')} |",
          f"| same impeller, rest | {P(k['same_patch_rest'], '{:.1f}')} | {k['share_same_over_30deg']:.0f} % | {P(k['face_size_same_patch_mm'], '{:.2f}')} |",
          f"| other impeller | {P(k['other_hub'], '{:.1f}')} | {k['share_other_over_30deg']:.0f} % | {P(k['face_size_other_mm'], '{:.2f}')} |",
          f"| shaft | {P(k['shaft'], '{:.1f}')} | | |", "",
          f"Flag rule: 95th percentile at the pocket > 1.5× the other impeller's and > 20°: **{'FLAG' if R['kink_flag'] else 'no flag'}**.", "",
          "## 3. One-way field at 300 rpm in the same region", ""]
    o = R["oneway"]
    L += [f"One-way (`cases/bubble_oneway/{OW300.name}`, fields {', '.join(o['fields'])} s, fixed slip, no momentum coupling): mean α in "
          f"the pocket cells {o['pocket_alpha_mean']:.2e} (max {o['pocket_alpha_max']:.2e}), {o['pocket_gas_share_pct']:.2f} % of its gas; "
          f"tank mean {o['tank_alpha']:.2e}. F: {o['F_pocket_alpha_mean']:.3f} in the same cells, tank mean {o['F_tank_alpha']:.2e}.", "",
          "| region | cells | one-way α | one-way max | one-way / tank mean | F α | F max | F / tank mean |", "|---|---|---|---|---|---|---|---|"]
    for t, v in o["hubs"].items():
        L.append(f"| {t} | {v['n']} | {v['oneway_alpha']:.2e} | {v['oneway_alpha_max']:.2e} | {v['oneway_ratio_to_tank']:.1f} | {v['F_alpha']:.2e} | "
                 f"{v['F_alpha_max']:.2f} | {v['F_ratio_to_tank']:.1f} |")
    L += ["", "## 4. What holds the gas: force balance", "",
          f"Time means over the settled fields. Liquid velocity in the rotating frame (U − ω×r inside the MRF zones, ω {R['omega']:.2f} "
          f"rad/s). Bubble velocity relative to the liquid from the local pressure gradient: |u_rel| = u_slip √(|∇p| / (ρ_w g)), "
          f"direction −∇p (u_slip {U_SLIP} m/s for 3 mm at |∇p| = ρ_w g; quadratic drag). Bubble velocity = liquid (rotating frame) + "
          "u_rel. Positive r = outward, positive z = up.", "",
          "| quantity | pocket | liquid shell (1 mm) |", "|---|---|---|"]
    rows = [("cells", "n", "{}"), ("u_z liquid, absolute (m/s)", "uz_liq_abs", "{:+.3f}"), ("u_z liquid, rotating frame", "uz_liq_rot", "{:+.3f}"),
            ("u_r liquid, rotating frame", "ur_liq_rot", "{:+.3f}"), ("u_θ liquid, rotating frame", "ut_liq_rot", "{:+.3f}"),
            ("u_θ liquid, absolute", "ut_liq_abs", "{:+.3f}"),
            ("∂p/∂r (Pa/m)", "dpdr", "{:+.0f}"), ("ρ u_θ²/r, absolute u_θ (Pa/m)", "centrifugal_rho_ut2_r", "{:+.0f}"),
            ("∂p/∂z (Pa/m; hydrostatic −9744)", "dpdz", "{:+.0f}"), ("∂p_rgh/∂r (Pa/m)", "dprgh_dr", "{:+.0f}"), ("∂p_rgh/∂z (Pa/m)", "dprgh_dz", "{:+.0f}"),
            ("u_r bubble relative to liquid (m/s)", "ur_rel", "{:+.3f}"), ("u_z bubble relative to liquid", "uz_rel", "{:+.3f}"),
            ("**u_r bubble, rotating frame**", "ur_bubble", "{:+.3f}"), ("**u_z bubble, rotating frame**", "uz_bubble", "{:+.3f}"),
            ("u_θ bubble, rotating frame", "ut_bubble", "{:+.3f}")]
    for lab, key, s in rows:
        L.append(f"| {lab} | {s.format(R['force']['pocket'][key])} | {s.format(R['force']['liquid shell (1 mm)'][key])} |")
    fs = R["force"]["liquid shell (1 mm)"]
    L += ["", "Reading: a bubble at the pocket edge stays if its velocity in the rotating frame points into the pocket or is near zero. "
          f"In the liquid shell the bubble moves at u_r {fs['ur_bubble']:+.3f} and u_z {fs['uz_bubble']:+.3f} m/s, against a slip velocity of "
          f"{U_SLIP} m/s. The pressure-gradient term (∂p/∂r {fs['dpdr']:+.0f} Pa/m, i.e. {abs(fs['dpdr']) / (RHO_W * G):.2f} g) "
          f"{'pushes bubbles inward toward the hub and shaft' if fs['dpdr'] > 0 else 'pushes bubbles outward'}; the liquid's axial "
          f"velocity ({fs['uz_liq_rot']:+.3f} m/s in the rotating frame) {'opposes' if fs['uz_liq_rot'] < 0 else 'adds to'} the rise.", "",
          "## 5. Trapped-gas share by speed", "",
          "The predictions are affected only if the share changes with speed (a common offset is absorbed by the 300 rpm calibration).", "",
          "| rpm | settled | t end (s) | share at end (excl. inlet) | range after 0.8 s | a without / a whole | holdup without / whole | a without / whole (m²/m³) | flag (10 %) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for rpm, v in R["trapped_by_speed"].items():
        rg = v["share_settled_range"]
        L.append(f"| {rpm} | {'yes' if v['settled'] else 'no (running)'} | {f3(v['t_end'])} | {f3(v['share_last'])} % | "
                 f"{'-' if not rg else f'{rg[0]:.1f}–{rg[1]:.1f} %'} | {f3(v['a_excl_over_a'])} | {v['holdup_excl']:.2e} / {v['holdup']:.2e} | "
                 f"{v['a_excl']:.3f} / {v['a']:.3f} | {'on' if v['flag'] else 'off'} |")
    if 500 not in R["trapped_by_speed"]:
        L.append("| 500 | pending | | | | | | | |")
    L += ["", keep]
    OUT.with_suffix(".md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()

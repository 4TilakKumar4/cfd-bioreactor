#!/usr/bin/env python3
"""Mesh quality of one geometry-v2 case -> a row of results/mesh_quality.csv (replaced if the case is there).

Inputs: CASE/log.checkMesh (checkMesh -allGeometry -allTopology on the final mesh, after snappyHexMesh and
createBaffles), CASE/constant/polyMesh, and CASE/0/C, CASE/0/V (postProcess -func writeCellCentres /
writeCellVolumes -time 0, run by this script if missing), CASE/case.json (parameters). After the solve, --yplus
adds y+ from postProcessing/yPlus/*/yPlus.dat (latest write).

Columns: case, theta, t, w, fill_mL, cells, V_liquid_mL, V_err_pct, nonortho_max, nonortho_mean, n_gt65, n_gt70,
skew_max, n_skew, aspect_max, vol_min, n_small_det, n_concave, n_failed, failed_checks, if_lower_max,
if_lower_mean, if_lower_n005, if_upper_max, if_upper_mean, if_upper_n005, blade_h_min_mm, blade_h_med_mm,
blade_h_p95_mm, yplus_blades_avg, yplus_blades_max, yplus_walls_avg, yplus_walls_max, clr_tube_zone_mm,
clr_tube_zone_layers, clr_zone_surface_mm, clr_zone_surface_layers, flag, flag_reasons.

Face non-orthogonality: angle between the owner->neighbour cell-centre vector and the face normal, internal faces,
exact OpenFOAM cell centres. Interface |n . theta_hat|: faces between each rotor cellZone and the rest
(scripts/mesh_interface_check.py method). Blade-adjacent cell size: V^(1/3) of the cells owning blade faces.
Clearances: tube to rotor zone = min distance from the tube patches' points to the lower zone's interface points
(mm), and in cell layers = that distance / median height of the cells whose centres lie between them; zone to free
surface = H - max z of the upper interface, layers = distance / median cell height on the axis band r 5-15 mm.
Flags (user, 2026-11-20): FAIL negative volumes, |V error| > 1 %, clearance violation (tube-zone < 1 mm or the
tube enters a zone, or zone-surface <= 0); WARN non-orth max > 70, > 10 skewed faces, interface area fraction with |n.theta| > 0.1 above 2x rung 3e's
(config mesh_checks; replaces the max-based rule, user 2026-11-20);
PASS otherwise.
Usage: python3 mesh_quality_v3.py CASE [--id ID] [--yplus] [--target-mL 200]
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

STUDY = Path(__file__).resolve().parents[1]
REPO = STUDY.parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "scripts" / "post"))
from mesh_interface_check import face_geometry, read_faces, read_labels, read_points, read_zones  # noqa: E402
from foamio import read_internal  # noqa: E402

CSV = STUDY / "results" / "mesh_quality.csv"
COLS = ("case theta t w fill_mL cells V_liquid_mL V_err_pct nonortho_max nonortho_mean n_gt65 n_gt70 skew_max n_skew "
        "aspect_max vol_min n_small_det n_concave n_failed failed_checks if_lower_max if_lower_mean if_lower_n005 "
        "if_upper_max if_upper_mean if_upper_n005 if_lower_frac01 if_lower_n01 if_upper_frac01 if_upper_n01 "
        "if_worst_r_mm if_worst_z_mm if_worst_dist_shaft_mm if_worst_dist_tube_mm if_worst_dist_floor_mm H_mm blade_h_min_mm blade_h_med_mm blade_h_p95_mm yplus_blades_avg "
        "yplus_blades_max yplus_walls_avg yplus_walls_max clr_tube_zone_mm clr_tube_zone_layers clr_zone_surface_mm "
        "clr_zone_surface_layers clr_probe_zone_mm probe_tip_mm planform probe pump flag flag_reasons").split()


def boundary(P):
    t = (P / "boundary").read_text()
    out = {}
    for m in re.finditer(r"\n\s*(\w+)\s*\{([^}]*)\}", t):
        n, s = re.search(r"nFaces\s+(\d+);", m.group(2)), re.search(r"startFace\s+(\d+);", m.group(2))
        if n and s:
            out[m.group(1)] = (int(s.group(1)), int(n.group(1)))
    return out


def read_vec_field(p):
    t = Path(p).read_text()
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*\n?\s*(\d+)\s*\(", t)
    n = int(m.group(1))
    body = t[m.end():]
    return np.array(re.findall(r"\(([^()]*)\)", body[:body.index("\n)")])[:n], dtype=object).astype(str), n


def cell_centres(case):
    t = (case / "0" / "C").read_text()
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*\n?\s*(\d+)\s*\(", t)
    n = int(m.group(1))
    body = t[m.end():]
    vals = re.findall(r"\(([^()]*)\)", body[:body.index("\n)\n")])
    return np.array([v.split() for v in vals[:n]], float)


def checkmesh(log):
    t = log.read_text(errors="replace")
    g = lambda pat, typ=float, default=np.nan: (typ(re.search(pat, t).group(1)) if re.search(pat, t) else default)  # noqa: E731
    out = dict(cells=g(r"^\s+cells:\s+(\d+)", int, -1),
               nonortho_max=g(r"Mesh non-orthogonality Max: (\S+)"), nonortho_mean=g(r"Mesh non-orthogonality Max: \S+ average: (\S+)"),
               skew_max=g(r"Max skewness = (\S+?),?\s"), aspect_max=g(r"Max aspect ratio = (\S+?),?\s"),
               vol_min=g(r"Min volume = ([-+0-9.eE]+?)\.\s+Max"), vol_total=g(r"Total volume = ([-+0-9.eE]+?)\.\s"),
               n_skew=g(r"(\d+) highly skew faces", int, 0),
               n_small_det=g(r"small determinant.*?number of cells: (\d+)", int, 0),
               n_concave=g(r"Concave cells.*?number of cells: (\d+)", int, 0),
               n_failed=g(r"Failed (\d+) mesh checks", int, 0),
               negvol=bool(re.search(r"negative|Zero or negative", t, re.I) and re.search(r"\*\*\*.*(negative)", t, re.I)))
    out["failed_checks"] = "; ".join(sorted(set(re.sub(r"[,:].*", "", l.strip("* ").strip()) for l in re.findall(r"^\s*\*\*\*(.*)$", t, re.M))))
    out["vol_total"] = out["vol_total"] if out["vol_total"] == out["vol_total"] else g(r"Total volume = (\S+)")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("--id")
    ap.add_argument("--yplus", action="store_true")
    ap.add_argument("--target-mL", type=float)
    a = ap.parse_args()
    case = Path(a.case).resolve()
    cid = a.id or case.name
    info = json.loads((case / "case.json").read_text()) if (case / "case.json").exists() else {}
    der = info.get("derived", {})
    target = a.target_mL or info.get("fill_mL", 200.0)
    P = case / "constant" / "polyMesh"
    if not ((case / "0" / "C").exists() and (case / "0" / "V").exists()):
        (case / "0").mkdir(exist_ok=True)
        subprocess.run(["openfoam", "-c", "postProcess -func writeCellCentres -time 0 > log.writeCellCentres 2>&1 && "
                        "postProcess -func writeCellVolumes -time 0 > log.writeCellVolumes0 2>&1"], cwd=case, check=True)
    cm = checkmesh(case / "log.checkMesh")
    pts, faces = read_points(P), read_faces(P)
    own, nei = read_labels(P / "owner"), read_labels(P / "neighbour")
    nInt = len(nei)
    nC = max(own.max(), nei.max()) + 1
    Cf, S = face_geometry(pts, faces)
    A = np.linalg.norm(S, axis=1)
    N = S / A[:, None]
    cc = cell_centres(case)
    V = read_internal(case / "0" / "V")
    d = cc[nei] - cc[own[:nInt]]
    ang = np.degrees(np.arccos(np.clip(np.einsum("ij,ij->i", d, N[:nInt]) / np.linalg.norm(d, axis=1), -1, 1)))
    row = dict(case=cid, theta=info.get("theta") or (info.get("blade_report") or {}).get("theta", ""),
               t=info.get("t") if info.get("t") is not None else (info.get("blade_report") or {}).get("t", ""),
               w=info.get("w") or "", fill_mL=target, cells=len(V))
    Vl = V.sum() * 1e6
    row.update(V_liquid_mL=round(Vl, 4), V_err_pct=round((Vl / target - 1) * 100, 3),
               nonortho_max=cm["nonortho_max"], nonortho_mean=cm["nonortho_mean"], n_gt65=int((ang > 65).sum()),
               n_gt70=int((ang > 70).sum()), skew_max=cm["skew_max"], n_skew=cm["n_skew"], aspect_max=cm["aspect_max"],
               vol_min=cm["vol_min"], n_small_det=cm["n_small_det"], n_concave=cm["n_concave"], n_failed=cm["n_failed"],
               failed_checks=cm["failed_checks"])
    # interfaces
    cz = read_zones(P / "cellZones")
    worst = (-1, None)
    upper_if_zmax = None
    for zn, key in (("rotorLower", "if_lower"), ("rotorUpper", "if_upper")):
        if zn not in cz:                         # single-impeller case (117.5 mL): no upper zone
            row.update({f"{key}_max": "", f"{key}_mean": "", f"{key}_n005": "", f"{key}_frac01": "", f"{key}_n01": ""})
            continue
        inz = np.zeros(nC, bool)
        inz[cz[zn]] = True
        bnd = np.where(inz[own[:nInt]] != inz[nei])[0]
        c, n, ar = Cf[bnd], N[bnd], A[bnd]
        r = np.hypot(c[:, 0], c[:, 1])
        th = np.stack([-c[:, 1], c[:, 0], np.zeros(len(c))], 1) / r[:, None]
        nt = np.abs(np.einsum("ij,ij->i", n, th))
        row[f"{key}_max"], row[f"{key}_mean"], row[f"{key}_n005"] = round(nt.max(), 4), round(np.sum(nt * ar) / ar.sum(), 4), int((nt > 0.05).sum())
        row[f"{key}_frac01"], row[f"{key}_n01"] = round(ar[nt > 0.1].sum() / ar.sum(), 5), int((nt > 0.1).sum())
        if nt.max() > worst[0]:
            worst = (nt.max(), c[np.argmax(nt)])
        if zn == "rotorLower":
            lower_if_pts = c
            lower_if_zmax = c[:, 2].max()
        else:
            upper_if_zmax = c[:, 2].max()
            upper_if_pts = c
    # cell heights (z extent of each cell's faces)
    fz_min = np.array([pts[f, 2].min() for f in faces])
    fz_max = np.array([pts[f, 2].max() for f in faces])
    zmin, zmax = np.full(nC, np.inf), np.full(nC, -np.inf)
    np.minimum.at(zmin, own, fz_min); np.minimum.at(zmin, nei, fz_min[:nInt])
    np.maximum.at(zmax, own, fz_max); np.maximum.at(zmax, nei, fz_max[:nInt])
    hcell = zmax - zmin
    # blade-adjacent cells
    bd = boundary(P)
    blade_cells = np.unique(np.concatenate([own[s:s + n] for p, (s, n) in bd.items() if "blades" in p]))
    hb = np.cbrt(V[blade_cells]) * 1e3
    row.update(blade_h_min_mm=round(hb.min(), 4), blade_h_med_mm=round(np.median(hb), 4), blade_h_p95_mm=round(np.percentile(hb, 95), 4))
    wc = worst[1]
    row.update(if_worst_r_mm=round(float(np.hypot(wc[0], wc[1])) * 1e3, 2), if_worst_z_mm=round(float(wc[2]) * 1e3, 2),
               if_worst_dist_shaft_mm=round(float(np.hypot(wc[0], wc[1]) - 0.002) * 1e3, 2), if_worst_dist_floor_mm=round(float(wc[2]) * 1e3, 2),
               H_mm=round(der.get("H", float("nan")) * 1e3, 3))
    # clearances
    reasons_fail = []
    tube_faces = np.concatenate([np.arange(s, s + n) for p, (s, n) in bd.items() if p in ("spargeTube", "sparger")]) if any(
        p in bd for p in ("spargeTube", "sparger")) else np.array([], int)
    if len(tube_faces):
        tp = np.unique(np.concatenate([faces[i] for i in tube_faces]))
        T = pts[tp]
        # distance from tube points to the lower interface face centres (KD-free: chunked)
        best = np.inf
        for k in range(0, len(T), 2000):
            dd = np.linalg.norm(T[k:k + 2000, None, :] - lower_if_pts[None, :, :], axis=2)
            best = min(best, dd.min())
        zb, zt = der.get("zone_lower", [np.nan, np.nan])[0], T[:, 2].max()
        r_t = np.hypot(cc[:, 0], cc[:, 1])
        # parenthesised: with an outboard outlet (no tube points under the zone, r_out 20 mm) the bare conditional expression
        # bound as "... else (np.inf & array)" and crashed; the cells between are then none (z > inf)
        under = np.hypot(T[:, 0], T[:, 1]) < 0.016
        between = (cc[:, 2] > (T[under, 2].max() if under.any() else np.inf)) & \
                  (cc[:, 2] < zb) & (r_t < 0.016) & (r_t > 0.004)
        hmed = np.median(hcell[between]) if between.any() else np.nan
        row.update(clr_tube_zone_mm=round(best * 1e3, 4), clr_tube_zone_layers=round(best / hmed, 2) if hmed == hmed else "",
                   if_worst_dist_tube_mm=round(float(np.linalg.norm(T - wc, axis=1).min()) * 1e3, 2))
        if best < 0.001 - 1e-5:
            reasons_fail.append(f"tube-zone clearance {best*1e3:.3f} mm < 1 mm")
    else:
        row.update(clr_tube_zone_mm="", clr_tube_zone_layers="")
    # v3: pH probe to both rotor-zone interfaces (same 1 mm rule as the tube)
    pf = [np.arange(s, s + n) for p, (s, n) in bd.items() if p == "phProbe"]
    if pf:
        Pp = pts[np.unique(np.concatenate([faces[i] for i in pf[0]]))]
        best_p = np.inf
        for IP in [lower_if_pts] + ([upper_if_pts] if "upper_if_pts" in dir() else []):
            for k in range(0, len(Pp), 2000):
                best_p = min(best_p, np.linalg.norm(Pp[k:k + 2000, None, :] - IP[None, :, :], axis=2).min())
        row.update(clr_probe_zone_mm=round(best_p * 1e3, 4), probe_tip_mm=round(float(Pp[:, 2].min()) * 1e3, 3))
        if best_p < 0.001 - 1e-5:
            reasons_fail.append(f"probe-zone clearance {best_p*1e3:.3f} mm < 1 mm")
    else:
        row.update(clr_probe_zone_mm="", probe_tip_mm="")
    row.update(planform=info.get("planform", ""), probe=info.get("probe", ""), pump=info.get("pump", ""))
    H = der.get("H", np.nan)
    if upper_if_zmax is None:
        upper_if_zmax = lower_if_zmax
    gap = H - upper_if_zmax
    band = (cc[:, 2] > upper_if_zmax) & (np.hypot(cc[:, 0], cc[:, 1]) > 0.005) & (np.hypot(cc[:, 0], cc[:, 1]) < 0.015)
    hmed2 = np.median(hcell[band]) if band.any() else np.nan
    row.update(clr_zone_surface_mm=round(gap * 1e3, 3), clr_zone_surface_layers=round(gap / hmed2, 2) if hmed2 == hmed2 else "")
    if not gap > 0:
        reasons_fail.append("rotor zone reaches the free surface")
    # y+
    if a.yplus:
        import glob
        fs = sorted(glob.glob(str(case / "postProcessing" / "yPlus" / "*" / "yPlus.dat")), key=lambda p: float(Path(p).parent.name))
        if fs:
            rows = [l.split() for l in Path(fs[-1]).read_text().splitlines() if l.strip() and not l.startswith("#")]
            tl = max(float(r[0]) for r in rows)
            last = [r for r in rows if float(r[0]) == tl]
            bl = [r for r in last if "blades" in r[1]]
            wl = [r for r in last if r[1] == "walls"]
            if bl:
                row.update(yplus_blades_avg=round(np.mean([float(r[4]) for r in bl]), 3), yplus_blades_max=round(max(float(r[3]) for r in bl), 3))
            if wl:
                row.update(yplus_walls_avg=round(float(wl[0][4]), 3), yplus_walls_max=round(float(wl[0][3]), 3))
    # flags
    if cm["negvol"] or (cm["vol_min"] == cm["vol_min"] and cm["vol_min"] <= 0):
        reasons_fail.append("negative or zero cell volume")
    if abs(row["V_err_pct"]) > 1:
        reasons_fail.append(f"volume error {row['V_err_pct']:+.2f} %")
    warn = []
    if row["nonortho_max"] > 70:
        warn.append(f"non-orth max {row['nonortho_max']:.1f}")
    if row["n_skew"] > 10:
        warn.append(f"{row['n_skew']} skewed faces")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import geometry_v3 as G
    ref, fac = G.CFG["mesh_checks"]["interface_frac01_rung3e"], G.v("mesh_checks.interface_warn_factor")
    for key, zz in (("if_lower", "lower"), ("if_upper", "upper")):
        if row[f"{key}_frac01"] != "" and row[f"{key}_frac01"] > fac * ref[zz]:
            warn.append(f"{zz} interface: {row[f'{key}_frac01']*100:.2f} % of its area has |n.theta| > 0.1 (> {fac:g} x rung 3e {ref[zz]*100:.2f} %)")
    row["flag"] = "FAIL" if reasons_fail else ("WARN" if warn else "PASS")
    row["flag_reasons"] = "; ".join(reasons_fail + warn)
    # write (replace this case's row, keep earlier y+ if not recomputed)
    old = list(csv.DictReader(open(CSV))) if CSV.exists() else []
    prev = next((r for r in old if r["case"] == cid), {})
    for k in ("yplus_blades_avg", "yplus_blades_max", "yplus_walls_avg", "yplus_walls_max"):
        row.setdefault(k, prev.get(k, ""))
    old = [r for r in old if r["case"] != cid] + [row]
    with open(CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows([{k: r.get(k, "") for k in COLS} for r in old])
    for k in COLS:
        print(f"{k:24s} {row.get(k, '')}")


if __name__ == "__main__":
    main()

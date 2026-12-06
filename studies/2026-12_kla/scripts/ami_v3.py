#!/usr/bin/env python3
"""v3 copy (studies/2026-12_kla, night queue item D) of studies/2026-11_geometry_sweep/scripts/ami_v2.py: geometry_v3 /
build_case_v3 / mixing_v3; D from case.json (26.2 mm); analyse adds the near-surface epsilon and k of the settled window
(cellZone surfaceLayer, volume mean) and their ratio to the steady source case (surface_turb.json, eps_surf_vol / k_surf_vol).
Original description (v2):
Driver and analysis for the AMI (rotating-mesh) test case built by scripts/build_ami_v2.py (user 2026-11-21).

Phases (CASE = cases/candidates/<id>_AMI):
  test    CASE --end 0.1      run pimpleFoam on 4 ranks from t = 0 to --end; report wall s per simulated s, max Co, the
                              AMI weights; then reset to t = 0 (cost measurement before asking for the full run)
  settle  CASE --cap T        run until the per-revolution torque has settled, at most to t = T: torque of EACH impeller,
                              averaged per whole revolution; two consecutive 2 s windows (14 whole revolutions each =
                              1.905 s at 441 rpm) whose means differ by < 2 % (user). Checked every 2 min while it runs;
                              when settled, stopAt writeNow (fields written at the settled time)
  inject  CASE --tracer-cap S from the settled time (or, if the torque has not settled by the cap, from the cap time,
                              labelled "torque not settled"; user 2026-11-21; not after a solver error): the same tracer as the steady mixing test (scripts/mixing_v2.py:
                              slug C = 1 in a sphere r 4 mm on the axis 3 mm below the free surface; D = nu/700 + nut/Sc_t,
                              Sc_t 0.7 and 0.9; the same probes), transported by the solver's flux phi (made relative to the
                              mesh motion by pimpleFoam), with the flow still running. Runs until every probe and the
                              volume CoV have stayed within the 5 % band for 2 s (both Sc_t) and at least 6 s have passed,
                              at most S s after the injection
  analyse CASE                time-accurate N_p (per impeller and total) over the last settled window, P_eps / P_shaft
                              (tankAverage volAverage(epsilon) x liquid volume), theta95 (probes and volume) from the
                              injection; compared with the steady case, the frozen-flow theta95, 1.34 and 4.4 s.
                              Writes CASE/ami.json and results/ami_report.md
Usage: python3 ami_v2.py test|settle|inject|analyse CASE [--end 0.1] [--cap 12] [--tracer-cap 10]
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geometry_v3 as G  # noqa: E402
import mixing_v3 as MX  # noqa: E402
from build_case_v3 import hdr  # noqa: E402

ST = G.STUDY
D = 0.026
WIN_S, TOL = 2.0, 0.02
RUN_LOG = ST / "logs" / "run_log.md"


def say(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
    print(line, flush=True)
    with open(RUN_LOG, "a") as f:
        f.write(line + "\n")


def foam(case, cmd, log=None, bg=False):
    full = ["openfoam", "-c", cmd + (f" > {log} 2>&1" if log else "")]
    if bg:
        return subprocess.Popen(full, cwd=case)
    return subprocess.run(full, cwd=case).returncode


def setdict(case, key, val):
    foam(case, f"foamDictionary -entry {key} -set '{val}' system/controlDict > /dev/null")


def proc_times(case):
    p0 = case / "processor0"
    ts = [float(p.name) for p in p0.iterdir() if p.is_dir() and re.fullmatch(r"[0-9.eE+-]+", p.name)]
    return sorted(ts)


def series(case, fo, fname, col):
    """Concatenate a monitor over its restart folders (later folders override overlapping times)."""
    data = {}
    for d in sorted((case / "postProcessing" / fo).glob("*"), key=lambda p: float(p.name)):
        f = d / fname
        if not f.exists():
            continue
        hdrl = [l for l in f.read_text(errors="replace").splitlines() if l.startswith("# Time")]
        if not hdrl:
            continue
        names = hdrl[-1].lstrip("#").split()          # whitespace: forces files group vector components with tabs
        ci = names.index(col)
        for l in f.read_text(errors="replace").splitlines():
            if l.startswith("#") or not l.strip():
                continue
            v = l.replace("(", " ").replace(")", " ").split()
            try:
                data[float(v[0])] = float(v[ci])
            except (ValueError, IndexError):
                pass
    t = np.array(sorted(data))
    return t, np.array([data[x] for x in t])


def per_rev(t, y, T, t_end=None):
    """Mean per whole revolution (revolution k = [k T, (k+1) T)); returns rev index and means, complete revs only."""
    k = np.floor(t / T + 1e-9).astype(int)
    last = int(np.floor((t_end if t_end is not None else t[-1]) / T + 1e-9))
    out = []
    for r in range(k.min(), last):
        m = k == r
        if m.sum() > 10:
            out.append((r, y[m].mean()))
    return np.array(out)


def settle_state(case, info):
    T = info["rev_period"]
    n = int(WIN_S / T)                 # whole revolutions per 2 s window
    res = {}
    for imp in ("Lower", "Upper"):
        t, mz = series(case, f"impeller{imp}Forces", "moment.dat", "total_z")
        if len(t) == 0:
            return None
        pr = per_rev(t, mz, T)
        if len(pr) < 2 * n:
            res[imp] = dict(revs=len(pr), need=2 * n)
            continue
        a, b = pr[-2 * n:-n, 1].mean(), pr[-n:, 1].mean()
        res[imp] = dict(revs=len(pr), prev=a, last=b, change_pct=abs(b - a) / abs(b) * 100,
                        window=(float(pr[-n, 0] * T), float((pr[-1, 0] + 1) * T)))
    res["settled"] = all("change_pct" in res[i] and res[i]["change_pct"] < TOL * 100 for i in ("Lower", "Upper"))
    res["n_rev_window"] = n
    return res


def run_until(case, info, cond, cap, poll=120, label=""):
    setdict(case, "stopAt", "endTime")
    setdict(case, "endTime", f"{cap:g}")
    n = 1
    while (case / f"log.pimpleFoam.{n}").exists():
        n += 1
    if (case / "log.pimpleFoam").exists():
        shutil.move(case / "log.pimpleFoam", case / f"log.pimpleFoam.{n}")
    p = foam(case, "mpirun -np 4 pimpleFoam -parallel", "log.pimpleFoam", bg=True)
    stopped = False
    while p.poll() is None:
        time.sleep(poll)
        try:
            ok, msg = cond()
        except Exception as e:  # noqa: BLE001
            ok, msg = False, f"monitor error: {e}"
        say(f"{case.name} {label}: {msg}")
        if ok and not stopped:
            setdict(case, "stopAt", "writeNow")
            stopped = True
            say(f"{case.name} {label}: criterion met; stopAt writeNow")
    return p.returncode, stopped


def phase_test(case, info, end, no_run=False):
    for d in ([] if no_run else case.glob("processor*")):
        for t in d.iterdir():
            if t.is_dir() and re.fullmatch(r"[0-9.eE+-]+", t.name) and t.name != "0":
                shutil.rmtree(t)
    if no_run:                                   # analyse an existing test (log.pimpleFoam.test, postProcessing/)
        rc, wall = 0, float("nan")
    else:
        shutil.rmtree(case / "postProcessing", ignore_errors=True)
        setdict(case, "endTime", f"{end:g}")
        setdict(case, "stopAt", "endTime")
        t0 = time.time()
        rc = foam(case, "mpirun -np 4 pimpleFoam -parallel", "log.pimpleFoam.test")
        wall = time.time() - t0
    log = (case / "log.pimpleFoam.test").read_text(errors="replace")
    ex = [float(x) for x in re.findall(r"ExecutionTime = ([\d.eE+-]+) s", log)]
    co = [float(x) for x in re.findall(r"Courant Number mean: \S+ max: (\S+)", log)]
    w = re.findall(r"AMI: Patch source sum\(weights\) min:(\S+) max:(\S+) average:(\S+)", log)
    wt = re.findall(r"AMI: Patch target sum\(weights\) min:(\S+) max:(\S+) average:(\S+)", log)
    steps = len(co)
    # cost from the solver's own clock, excluding start-up (first 10 steps)
    per_step = (ex[-1] - ex[min(10, len(ex) - 1)]) / max(len(ex) - 1 - min(10, len(ex) - 1), 1) if len(ex) > 12 else float("nan")
    per_sim_s = per_step / info["deltaT"]
    out = dict(rc=rc, end=end, steps=steps, wall_total_s=wall, s_per_step=per_step, wall_s_per_sim_s=per_sim_s,
               Co_max=max(co) if co else None, fatal="FOAM FATAL" in log, nan=bool(re.search(r"\bnan\b", log, re.I)),
               ami_source_min=min(float(a[0]) for a in w) if w else None, ami_source_max=max(float(a[1]) for a in w) if w else None,
               ami_target_min=min(float(a[0]) for a in wt) if wt else None, ami_target_max=max(float(a[1]) for a in wt) if wt else None)
    for imp in ("Lower", "Upper"):
        t, mz = series(case, f"impeller{imp}Forces", "moment.dat", "total_z")
        out[f"Mz_{imp}_end"] = float(mz[-1]) if len(mz) else None
    (case / "test.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    # reset to t = 0
    for d in case.glob("processor*"):
        for t in d.iterdir():
            if t.is_dir() and re.fullmatch(r"[0-9.eE+-]+", t.name) and t.name != "0":
                shutil.rmtree(t)
    shutil.move(case / "postProcessing", case / "postProcessing.test")
    return out


def phase_settle(case, info, cap):
    def cond():
        s = settle_state(case, info)
        if s is None:
            return False, "no torque data yet"
        txt = "; ".join(f"{i}: " + (f"{s[i]['change_pct']:.2f} % ({s[i]['revs']} revs)" if "change_pct" in s[i] else
                                    f"{s[i]['revs']}/{s[i]['need']} revs") for i in ("Lower", "Upper"))
        return s["settled"], f"t = {proc_latest_log(case):.3f} s; window change {txt}"
    rc, stopped = run_until(case, info, cond, cap, label="settle")
    s = settle_state(case, info)
    say(f"{case.name} settle: pimpleFoam rc {rc}; settled {s and s['settled']}; latest written time {proc_times(case)[-1]:g} s")
    js = json.loads((case / "case.json").read_text())
    js["settle"] = dict(rc=rc, settled=bool(s and s["settled"]), state=s, t_written=proc_times(case)[-1])
    (case / "case.json").write_text(json.dumps(js, indent=1, default=float))
    return s


def proc_latest_log(case):
    m = re.findall(r"^Time = ([\d.eE+-]+)", (case / "log.pimpleFoam").read_text(errors="replace"), re.M) if (case / "log.pimpleFoam").exists() else []
    return float(m[-1]) if m else 0.0


def tracer_functions(info):
    H, nu = info["derived"]["H"], info["nu"]
    pts = MX.probe_points(H)
    plist = " ".join(f"({x:.6g} {y:.6g} {z:.6g})" for x, y, z in pts.values())
    s = "// tracers (scripts/ami_v2.py inject): the same set-up as scripts/mixing_v2.py, on the running transient flow\n"
    for sct, name in zip(MX.SCT, ("C07", "C09")):
        s += f"""D{name} {{ type exprField; libs (fieldFunctionObjects); field D{name}; useNamePrefix false; executeControl timeStep;
    writeControl none; expression "{nu / MX.SC:.6g} + nut / {sct:g}"; dimensions [0 2 -1 0 0 0 0]; }}
{name} {{ type scalarTransport; libs (solverFunctionObjects); field {name}; phi phi; nut D{name}; bounded01 false;
    schemesField C; writeControl writeTime; }}
{name}sq {{ type exprField; libs (fieldFunctionObjects); field {name}sq; useNamePrefix false; executeControl timeStep;
    writeControl none; expression "sqr({name})"; dimensions [0 0 0 0 0 0 0]; }}
"""
    s += f"""tracerProbes {{ type probes; libs (sampling); executeControl timeStep; executeInterval 10; writeControl timeStep;
    writeInterval 10; fixedLocations true; fields (C07 C09); probeLocations ({plist}); }}
tracerVolume {{ type volFieldValue; libs (fieldFunctionObjects); fields (C07 C09 C07sq C09sq); operation volAverage;
    regionType all; writeFields false; executeControl timeStep; executeInterval 10; writeControl timeStep; writeInterval 10; log false; }}
"""
    return s, pts


def tracer_state(case, t_inj):
    pp = case / "postProcessing"
    out = {}
    for name in ("C07", "C09"):
        t, m = series(case, "tracerVolume", "volFieldValue.dat", f"volAverage({name})")
        _, m2 = series(case, "tracerVolume", "volFieldValue.dat", f"volAverage({name}sq)")
        if len(t) < 20:
            return None
        cinf = m[0] if m[0] > 0 else m[-1]          # conserved: the mean right after the injection
        cov = np.sqrt(np.maximum(m2 - m**2, 0)) / np.maximum(m, 1e-30)
        prf = sorted(pp.glob(f"tracerProbes/*/{name}"))
        pr = MX._read_dat(prf[-1])
        tt = t - t_inj
        r = {"t": tt, "cov": cov, "C_inf": cinf, "mass_drift_pct": (m[-1] / m[0] - 1) * 100, "tp": pr[:, 0] - t_inj, "probes": pr[:, 1:]}
        out[name] = r
    return out


def mixed_for(t, bad, hold):
    """True if no 'bad' sample in the last `hold` seconds."""
    if t[-1] - t[0] < hold:
        return False
    return not bad[t >= t[-1] - hold].any()


def phase_inject(case, info, cap, origin=None):
    js0 = json.loads((case / "case.json").read_text())
    st = js0.get("settle", {})
    settled = bool(st.get("settled"))
    if not settled and st.get("rc", 1) != 0:
        say(f"{case.name} inject: NOT started -- the settle phase ended with solver rc {st.get('rc')} (an error, not the cap)")
        raise SystemExit(2)
    T = proc_times(case)[-1]
    # user 2026-11-21: if the torque has not settled by the cap, inject anyway at the cap time and label the results
    lab = "" if settled else " (torque not settled)"
    tname = next(p.name for p in (case / "processor0").iterdir() if p.is_dir() and re.fullmatch(r"[0-9.eE+-]+", p.name)
                 and abs(float(p.name) - T) < 1e-9)
    bc = ('    ".*" { type zeroGradient; }\n    freeSurface { type symmetryPlane; }\n'
          '    "AMI.*" { type cyclicAMI; value uniform 0; }\n    "procBoundary.*" { type processor; value uniform 0; }\n')
    for d in sorted(case.glob("processor*")):
        for f in ("C07", "C09"):
            (d / tname / f).write_text(hdr(f, "volScalarField", tname) + f"\ndimensions [0 0 0 0 0 0 0];\ninternalField uniform 0;\nboundaryField\n{{\n{bc}}}\n")
    H = info["derived"]["H"]
    # default: on the axis 3 mm below the free surface; --inj-origin X Y Z (m) moves the same 4 mm slug (user 2026-12-03 item 3)
    org = " ".join(f"{v:.6g}" for v in (origin if origin else (0, 0, H - 0.003)))
    (case / "system" / "setFieldsDict").write_text(hdr("setFieldsDict", loc="system") + f"""
defaultFieldValues ( volScalarFieldValue C07 0 volScalarFieldValue C09 0 );
regions ( sphereToCell {{ origin ({org}); radius 0.004; fieldValues ( volScalarFieldValue C07 1 volScalarFieldValue C09 1 ); }} );
""")
    rc = foam(case, f"mpirun -np 4 setFields -parallel -time {tname}", "log.setFields")
    if rc:
        raise SystemExit(f"setFields failed (log.setFields), rc {rc}")
    fos, pts = tracer_functions(info)
    (case / "system" / "tracerFunctions").write_text(fos)
    # Fix 2026-11-22: foamDictionary -set (setdict, used in the settle phase) rewrites controlDict with its includes
    # expanded, which silently drops '#includeIfPresent "tracerFunctions"' while that file does not exist yet, so the
    # tracer was never transported in the first AMI run. Re-insert the include at the end of the functions block now
    # that the file exists, and refuse to run if the tracer objects are still not in the dictionary.
    cd = case / "system" / "controlDict"
    txt = cd.read_text()
    if not re.search(r'#include(IfPresent)?\s+"tracerFunctions"', txt) and not re.search(r"^\s*C07\s*$|^\s*C07\s*\{", txt, re.M):
        i = txt.index("functions")
        depth, j = 0, txt.index("{", i)
        for k in range(j, len(txt)):
            depth += {"{": 1, "}": -1}.get(txt[k], 0)
            if depth == 0:
                break
        cd.write_text(txt[:k] + '    #include "tracerFunctions"\n' + txt[k:])
    chk = subprocess.run(["openfoam", "-c", "foamDictionary -entry functions -keywords system/controlDict"], cwd=case,
                         capture_output=True, text=True).stdout.split()
    if not {"C07", "C09", "tracerProbes", "tracerVolume"} <= set(chk):
        say(f"{case.name} inject: NOT started -- tracer function objects missing from controlDict")
        raise SystemExit(3)
    js = json.loads((case / "case.json").read_text())
    js["tracer"] = dict(origin=org, t_inj=T, probes={k: list(v) for k, v in pts.items()}, Sc=MX.SC, Sct=MX.SCT, torque_settled=settled)
    (case / "case.json").write_text(json.dumps(js, indent=1, default=float))
    say(f"{case.name} inject: tracer slug set at t = {T:g} s{lab}; running to mixed + 2 s (at least 6 s, at most {cap:g} s)")

    def cond():
        s = tracer_state(case, T)
        if s is None:
            return False, "no tracer data yet"
        msgs, ok = [], True
        for name, r in s.items():
            bad = r["cov"] > 0.05
            for j in range(r["probes"].shape[1]):
                pb = np.abs(r["probes"][:, j] / r["C_inf"] - 1) > 0.05
                ok &= mixed_for(r["tp"], pb, 2.0)
            ok &= mixed_for(r["t"], bad, 2.0)
            msgs.append(f"{name} CoV {r['cov'][-1]:.3f}")
        tt = s["C07"]["t"][-1]
        ok &= tt >= 6.0
        return ok, f"t - t_inj = {tt:.2f} s; " + ", ".join(msgs)
    rc, stopped = run_until(case, info, cond, T + cap, label="tracer")
    say(f"{case.name} tracer: pimpleFoam rc {rc}; stopped on the mixing criterion: {stopped}")
    return rc


def phase_analyse(case, info):
    global D
    D = info.get("D", D)
    js = json.loads((case / "case.json").read_text())
    T, N, rho = info["rev_period"], info["rpm"] / 60, info["rho"]
    s = js["settle"]["state"]
    w0, w1 = s["Lower"]["window"]
    settled = bool(js["settle"].get("settled"))
    res = dict(window_s=[w0, w1], n_rev=s["n_rev_window"], torque_settled=settled,
               label="" if settled else "torque NOT settled by the 12 s cap (window = the last two 2 s windows; labelled)")
    # torque behaviour over the last 4 s before the injection (or before the end of the settle phase)
    t_end = js.get("tracer", {}).get("t_inj", js["settle"].get("t_written"))
    beh = {}
    for imp in ("Lower", "Upper"):
        t, mz = series(case, f"impeller{imp}Forces", "moment.dat", "total_z")
        pr = per_rev(t, mz, T, t_end=t_end)
        k = pr[(pr[:, 0] * T >= t_end - 4.0 - 1e-9) & ((pr[:, 0] + 1) * T <= t_end + 1e-9)]
        if len(k) >= 4:
            h = len(k) // 2
            a, b = k[:h, 1].mean(), k[h:, 1].mean()
            tt = (k[:, 0] + 0.5) * T
            slope = np.polyfit(tt, k[:, 1], 1)[0]
            beh[imp] = dict(window_s=[float(k[0, 0] * T), float((k[-1, 0] + 1) * T)], n_rev=int(len(k)),
                            first_half_mean_Nm=float(a), second_half_mean_Nm=float(b),
                            change_between_halves_pct=float(abs(b - a) / abs(b) * 100),
                            trend_pct_per_s=float(slope / abs(k[:, 1].mean()) * 100 * np.sign(k[:, 1].mean())),
                            rev_to_rev_sd_pct=float(k[:, 1].std() / abs(k[:, 1].mean()) * 100))
    res["torque_last_4s"] = beh
    Mz = {}
    for imp in ("Lower", "Upper"):
        t, mz = series(case, f"impeller{imp}Forces", "moment.dat", "total_z")
        m = (t >= w0) & (t < w1)
        Mz[imp] = mz[m].mean()
        pr = per_rev(t, mz, T)
        sel = pr[(pr[:, 0] * T >= w0 - 1e-9) & (pr[:, 0] * T < w1 - 1e-9)]
        res[f"Np_{imp.lower()}"] = 2 * math.pi * N * abs(Mz[imp]) / (rho * N**3 * D**5)
        res[f"Np_{imp.lower()}_rev_sd_pct"] = float(sel[:, 1].std() / abs(sel[:, 1].mean()) * 100)
        res[f"settle_change_{imp.lower()}_pct"] = s[imp]["change_pct"]
    res["Np_total"] = res["Np_lower"] + res["Np_upper"]
    res["P_shaft_W"] = 2 * math.pi * N * (abs(Mz["Lower"]) + abs(Mz["Upper"]))
    t, e = series(case, "tankAverage", "volFieldValue.dat", "volAverage(epsilon)")
    m = (t >= w0) & (t < w1)
    V = info["derived"]["V_liquid_mL"] * 1e-6
    res["P_eps_W"] = rho * e[m].mean() * V
    res["P_ratio"] = res["P_eps_W"] / res["P_shaft_W"]
    try:                                                         # v3: near-surface epsilon / k, settled window vs steady source
        te, ee = series(case, "surfaceLayer", "volFieldValue.dat", "volAverage(epsilon)")
        tk, kk = series(case, "surfaceLayer", "volFieldValue.dat", "volAverage(k)")
        me, mk = (te >= w0) & (te < w1), (tk >= w0) & (tk < w1)
        res["eps_surf_vol_ami"], res["k_surf_vol_ami"] = float(ee[me].mean()), float(kk[mk].mean())
        st = json.loads((Path(info["source"]) / "surface_turb.json").read_text())
        res["eps_surf_vol_steady"], res["k_surf_vol_steady"] = st["eps_surf_vol"], st["k_surf_vol"]
        res["ratio_eps_surf_ami_steady"] = res["eps_surf_vol_ami"] / st["eps_surf_vol"]
        res["ratio_k_surf_ami_steady"] = res["k_surf_vol_ami"] / st["k_surf_vol"]
        res["eps_tank_ami"] = float(e[m].mean())
        res["ratio_eps_tank_ami_steady"] = res["eps_tank_ami"] / st["eps_tank"]
    except Exception as ex:  # noqa: BLE001
        res["surface_error"] = repr(ex)
    try:
        sc = json.loads((Path(info["source"]) / "checks.json").read_text())
        res["Np_total_steady"] = sc["Np_total"]
        res["ratio_Np_ami_steady"] = res["Np_total"] / sc["Np_total"]
    except Exception:  # noqa: BLE001
        pass
    tr = tracer_state(case, js["tracer"]["t_inj"]) if "tracer" in js else None
    if tr:
        for name, r in tr.items():
            bad = np.where(r["cov"] > 0.05)[0]
            th_v = float("nan") if (len(bad) and bad[-1] == len(r["t"]) - 1) else float(r["t"][bad[-1] + 1] if len(bad) else r["t"][0])
            o = {"C_inf": float(r["C_inf"]), "mass_drift_pct": float(r["mass_drift_pct"]), "theta95_volume_CoV": th_v,
                 "t_end_after_inj": float(r["t"][-1])}
            for j, k in enumerate(MX.PROBES):
                o[f"theta95_{k}"] = MX.theta95(r["tp"], r["probes"][:, j], r["C_inf"])
            res[name] = o
    logs = "".join((case / f).read_text(errors="replace") for f in [p.name for p in case.glob("log.pimpleFoam*")])
    res["fatal_or_nan"] = bool("FOAM FATAL" in logs or re.search(r"\bnan\b", logs, re.I))
    (case / "ami.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("phase", choices=["test", "settle", "inject", "analyse"])
    ap.add_argument("case")
    ap.add_argument("--end", type=float, default=0.1)
    ap.add_argument("--cap", type=float, default=12.0)
    ap.add_argument("--tracer-cap", type=float, default=10.0)
    ap.add_argument("--inj-origin", nargs=3, type=float, metavar=("X", "Y", "Z"),
                    help="inject: slug centre (m); default on the axis 3 mm below the free surface")
    ap.add_argument("--no-run", action="store_true", help="test: analyse the existing test output only")
    a = ap.parse_args()
    case = Path(a.case).resolve()
    info = json.loads((case / "case.json").read_text())
    if a.phase == "test":
        phase_test(case, info, a.end, a.no_run)
    elif a.phase == "settle":
        phase_settle(case, info, a.cap)
    elif a.phase == "inject":
        phase_inject(case, info, a.tracer_cap, a.inj_origin)
    else:
        phase_analyse(case, info)


if __name__ == "__main__":
    main()

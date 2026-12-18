"""flow_viz_extract.py: run with ParaView's pvbatch (not plain python). Slices one OpenFOAM case at one time on fixed planes
and writes the triangles and cell values to an .npz (read by scripts/flow_viz.py, which does the plotting).

usage: pvbatch flow_viz_extract.py CASE_DIR TIME OUT.npz FIELD[,FIELD...]

Planes (fixed, so every case is cut identically; the cases share one mesh, mesh 0.71, md5 of points checked by flow_viz.py):
  vert45 : vertical plane through the axis at azimuth 45/225 deg (holds the sparge tube at 45 deg; midway between baffles)
  zlow   : horizontal plane z = 23.8 mm (lower impeller centre)
  zup    : horizontal plane z = 53.8 mm (upper impeller centre)
Cell data are kept as cell data (no interpolation): each slice triangle carries the value of the cell it cuts.
"""
import sys

import numpy as np
from paraview import servermanager as sm
from paraview.simple import OpenFOAMReader, Slice, UpdatePipeline
from vtk.util.numpy_support import vtk_to_numpy

case, t, out, fields = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4].split(",")
PLANES = {"vert45": ((0, 0, 0), (0.7071067811865476, -0.7071067811865476, 0.0)),
          "zlow": ((0, 0, 0.0238), (0, 0, 1)),
          "zup": ((0, 0, 0.0538), (0, 0, 1))}

r = OpenFOAMReader(FileName=f"{case}/case.foam")
r.CaseType = "Reconstructed Case"
r.MeshRegions = ["internalMesh"]
r.CellArrays = fields
r.Createcelltopointfiltereddata = 0
r.UpdatePipelineInformation()
times = list(r.TimestepValues) if r.TimestepValues else [0.0]
tt = min(times, key=lambda x: abs(x - t))
if abs(tt - t) > 1e-6 * max(1.0, abs(t)):
    raise SystemExit(f"time {t} not saved in {case} (nearest {tt})")
res = {"time": np.array(tt)}
for name, (o, n) in PLANES.items():
    s = Slice(Input=r)
    s.SliceType = "Plane"
    s.SliceType.Origin = list(o)
    s.SliceType.Normal = list(n)
    s.Triangulatetheslice = 1
    UpdatePipeline(time=tt, proxy=s)
    pd = sm.Fetch(s)
    if pd.IsA("vtkMultiBlockDataSet"):
        from vtk import vtkCompositeDataGeometryFilter
        g = vtkCompositeDataGeometryFilter()
        g.SetInputData(pd)
        g.Update()
        pd = g.GetOutput()
    P = vtk_to_numpy(pd.GetPoints().GetData()).astype(float)
    tri = vtk_to_numpy(pd.GetPolys().GetConnectivityArray()).reshape(-1, 3)  # triangulated slice
    res[f"{name}/points"] = P
    res[f"{name}/tri"] = tri
    cd = pd.GetCellData()
    for f in fields:
        a = cd.GetArray(f)
        if a is None:
            raise SystemExit(f"field {f} missing in {case} at {tt}")
        res[f"{name}/{f}"] = vtk_to_numpy(a).astype(float)
np.savez_compressed(out, **res)
print(f"wrote {out}: t={tt}, " + ", ".join(f"{k} {len(res[k + '/tri'])} tri" for k in PLANES))

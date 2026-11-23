# Rung 3f on the Windows PC: commands, in order

For the native OpenFOAM v2606 Windows build (MinGW), run by hand from its MSYS2 terminal. Everything is already
prepared on the Mac:
- AMI mesh, `0/` (from the converged rung 3e solution) and `processor0` to `processor5` at t = 0, decomposed for
  6 ranks (`hierarchical`);
- nothing to mesh, map, decompose or compile;
- no coded function objects, and no `#include` outside the case.

The case: `pimpleFoam`, k-epsilon, two rotors on a rotating mesh (`constant/dynamicMeshDict`). Fixed dt = 5.6e-4 s,
endTime 6.0 s (30 revolutions). Fields are written every 0.5 s (the last 4 are kept); torque every step.

## 0. Unpack and check the version

```sh
cd /c/cfd                                   # or wherever you keep runs (path without spaces)
tar xzf rung3f_for_windows.tgz              # -> rung3f_ambrBladesAMI/
cd rung3f_ambrBladesAMI
echo $WM_PROJECT_VERSION                    # must print v2606
which pimpleFoam mpiexec                    # both must be found
ls -d processor*                            # processor0 ... processor5
```

## 1. Reproducibility test: 0.05 s on 6 ranks (about 1-2 min)

Run it in a copy, so the real case stays at t = 0:

```sh
cd ..
cp -r rung3f_ambrBladesAMI rung3f_test
cd rung3f_test
sed -i 's/^endTime .*/endTime         0.0504;/' system/controlDict      # 90 steps
mpiexec -n 6 pimpleFoam -parallel > log.pimpleFoam 2>&1
tail -3 log.pimpleFoam                                                  # must end with "End"
grep -c '^Time =' log.pimpleFoam                                        # 90
```

Compare the torque at t = 0.0504 s with the Mac values in `MAC_REFERENCE_0.05s.md` (lower M_z = -3.63853790e-05,
upper M_z = -3.74675559e-05 N m):

```sh
for imp in Lower Upper; do
  tail -1 postProcessing/impeller${imp}Forces/0/moment.dat | awk -v imp=$imp '
    { ref = (imp == "Lower") ? -3.63853790e-05 : -3.74675559e-05
      printf "%s  t = %s  M_z = %.8e  Mac %.8e  difference %+.3f %%\n", imp, $1, $4, ref, ($4/ref - 1)*100 }'
done
```

Expect agreement within about 1 %. The Mac test ran on 4 ranks, so the linear solvers take a slightly different
path; it won't match to every digit. Also check the AMI weights are near 1, like the Mac's (averages 1.000-1.001;
single faces 0.76-1.41):

```sh
grep 'sum(weights)' log.pimpleFoam | tail -4
```

If it differs by more than ~2 %, or the run fails, stop and send `log.pimpleFoam` back before the full run. If
it's fine, remove the copy:

```sh
cd .. && rm -rf rung3f_test && cd rung3f_ambrBladesAMI
```

## 2. Full run (6 ranks, MS-MPI)

```sh
cd rung3f_ambrBladesAMI
mpiexec -n 6 pimpleFoam -parallel > log.pimpleFoam 2>&1
```

Leave the terminal open (or start it with `nohup ... &`), and keep the PC from sleeping.

**Expected time.** On the Mac it took 0.71 s per step on 4 ranks, i.e. 1,270 s per simulated second, so 6 s would
be 2.1 h on the Mac. On 6 ranks of similar cores, expect **about 1.5-2 h** (assuming 80-100 % parallel efficiency
from 4 to 6 ranks). To check after the first ~100 steps:

```sh
grep '^ExecutionTime' log.pimpleFoam | tail -1    # seconds so far
grep -c '^Time =' log.pimpleFoam                  # steps so far (about 10,715 in total)
```

**Serial fallback** (if MS-MPI doesn't work). It runs from the shipped `0/` in the case folder and ignores
`processor*`. It will take roughly 4-6x as long (~6-10 h):

```sh
pimpleFoam > log.pimpleFoam 2>&1
```

## 3. Check progress

```sh
tail -n 30 log.pimpleFoam | grep -E '^Time =|Courant'       # time and Courant number (max ~2.2 is expected)
grep 'sum(weights)' log.pimpleFoam | tail -4                # AMI weights, averages ~1.000
tail -1 postProcessing/impellerLowerForces/0/moment.dat     # time, M_z is the 4th number (negative)
ls -d processor0/[0-9]*                                     # written times (0.5, 1.0, ...)
```

## 4. Stop cleanly, restart

Stop: the solver writes the current time and exits.

```sh
sed -i 's/^stopAt .*/stopAt          writeNow;/' system/controlDict
```

Wait until `tail -3 log.pimpleFoam` shows `End`, then set it back:

```sh
sed -i 's/^stopAt .*/stopAt          endTime;/' system/controlDict
```

Restart: it continues from the latest time in `processor*` (`startFrom latestTime`). Keep the old log:

```sh
n=1; while [ -f log.pimpleFoam.$n ]; do n=$((n+1)); done; mv log.pimpleFoam log.pimpleFoam.$n
mpiexec -n 6 pimpleFoam -parallel > log.pimpleFoam 2>&1
```

(Serial run: the same `sed` lines; restart with `pimpleFoam > log.pimpleFoam 2>&1`.)

## 5. What to copy back

After the run ends (`End` in the log), reconstruct the latest time and pack the results:

```sh
reconstructPar -latestTime > log.reconstructPar 2>&1      # skip for a serial run
latest=$(ls -d [0-9]* | sort -g | tail -1); echo $latest   # about 6 (e.g. 6.0004: fixed dt does not land on 6.0 exactly)
tar czf rung3f_results.tgz postProcessing log.* "$latest"
```

Send `rung3f_results.tgz` back. It holds `postProcessing/` (torque every step, tank averages, the y = 0 planes),
all `log.*` files, and the latest time folder. It doesn't need the `processor*` folders.

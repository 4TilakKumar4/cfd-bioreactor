# Mac reference values for the Windows reproducibility test (0.05 s)

Mac test 2026-11-20: 90 steps of dt 5.6e-4 s (t = 0 -> 0.0504 s), 4 ranks (hierarchical 1 1 4), same case and
initial fields as shipped. Values from postProcessing/impeller*Forces/0/moment.dat and force.dat, LAST line (t = 0.0504).
The shipped case uses 6 ranks; a different decomposition changes the linear-solver path slightly, so expect
agreement within about 1 %, not to all digits.

| impeller | t (s) | M_z total (N m) | M_z pressure (N m) | M_z viscous (N m) | F_z total (N) |
|---|---|---|---|---|---|
| lower | 0.0504 | -3.63853790e-05 | -3.44084727e-05 | -1.97690637e-06 | 3.55916299e-03 |
| upper | 0.0504 | -3.74675559e-05 | -3.54175146e-05 | -2.05004135e-06 | 2.79312593e-03 |

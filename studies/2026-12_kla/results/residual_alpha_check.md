# Fix attempt 1: does air residualAlpha 1e-4 change the dilute gas field? (F 300 rpm, old outlet, from 0.2 s)

Written 2026-12-06 13:55 by Claude from the function-object output of both runs (`scripts/ra_check.py` `window()`); the full
comparison (`ra_check.py compare`) could not run. Model vs model.

**The check run did not reach 0.3 s.** It started from the original run's 0.2 s state with fix 1 (air residualAlpha 1e-4 +
limitTemperature on air 300–320 K; `cases/twophase/mesh4_s071_2p_racheck`) and diverged at t = 0.2957 s with the same error
as the other two runs (FOAM FATAL "Negative initial temperature T0: -316.965", rank 3; NaN in e.air). There are no 0.3 s
fields, so α and a by height and the gas balance at 0.3 s were not compared.

Holdup (tankAverage alpha.air), window means, same start state:

| window | original (residualAlpha 1e-6) | fix 1 (1e-4 + T limit) | difference |
|---|---|---|---|
| 0.20–0.25 s | 1.873e-4 | 1.876e-4 | +0.14 % |
| 0.25–0.29 s | 2.225e-4 | 2.219e-4 | −0.26 % |

Reading: residualAlpha 1e-4 does not shift the tank holdup (well under the 5 % rule) over the window that exists; it also does
not stabilise the old-outlet run. Crash times on the old outlet: original (1e-6) 0.388 s; fix 1 from 0.3 s 0.375 s; fix 1 from
0.2 s 0.296 s.

Decision taken by the queue (`queue_20261206d.py`): with the check incomplete, production F 300 on the moved outlet uses the
original residualAlpha 1e-6 (the limitTemperature fvOption stays; it limited 0 cells so far). The holdup numbers above would
also have allowed 1e-4; 1e-6 is the conservative choice and matches every earlier run.

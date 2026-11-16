# Planning power scripts (planning estimates under stated assumptions; never results)

| Script | What it computes | Used for |
|---|---|---|
| `power_A.py` | Exact McNemar power for Study 1 (n = 360, α = .025 Holm step); 28 Oct check (n = 300) | proposal deck slide 17 |
| `power_A2.py` | Study 2 McNemar and the RQ3 stratum-gap test (Welch, simulated); Study 3 people × requests simulation | proposal deck slides 19–20 |
| `power_precision.py` | Precision main effect (exact McNemar) and the names-gain × precision interaction (simulated), n = 360 | `handoff/07_precision_ablation.md` §5 |

All need scipy and numpy: `uv run --locked --with scipy python -I tools/power/power_precision.py`.
Each script contains a failure control (effect 0 must reject at about α). The interaction simulation ignores
house clustering, so it is optimistic.

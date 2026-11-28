"""Figures and result tables of the I665E final report, built only from the stored results (results/ of the code repo).

    uv run --no-project --with matplotlib --with numpy python report/figs/report/make_report_figures.py

Writes fig_*.pdf (+ .svg) at their printed size and tables.tex (booktabs tables) next to this script. Every plotted
or tabulated number is read from results/*/analysis.json or results/extras.json; nothing is typed in.
"""
import argparse
import json
import os

import numpy as np

import orx_figstyle as st

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES, REL, NEUTRAL, NAVY, INK = "#286D9F", "#B76B29", "#87919B", "#173F5F", "#20262D"
M = "−"


def f1(x):
    return f"{100 * x:.1f}"


def sg(x):
    return f"{100 * x:+.1f}".replace("-", M)


def ci(t):
    return f"[{f1(t['ci95'][0])}, {f1(t['ci95'][1])}]".replace("-", M)


def pn(p):
    return "<.001" if p < .001 else (f"{p:.3f}" if p < .1 else f"{p:.2f}").lstrip("0")


def load(res):
    L = lambda p: json.load(open(os.path.join(res, p, "analysis.json")))  # noqa: E731
    return L("study1"), L("stage1"), L("study2"), L("stage3"), L("stage4"), json.load(open(os.path.join(res, "extras.json")))


# ------------------------------------------------------------------ Fig. names
def fig_names(S1, S2, out):
    fig, ax = st.figure(width=st.COLUMN, ratio=0.80)
    groups = [("SPG houses\n(360 edits)", S1["descriptive"]["q8_0"], ("C0", "C1", "C3"), S1["confirmatory"]["H1_C1_vs_C0"]),
              ("SketchyScene\n(400 edits)", S2["descriptive"], ("S0", "S1", "S3"), S2["confirmatory"]["H1s_S1_vs_S0"])]
    w = 0.25
    for g, (lab, d, cs, t) in enumerate(groups):
        for j, (c, col, hatch, name) in enumerate(zip(cs, (NEUTRAL, NAMES, "white"), (None, None, "////"),
                                                      ("Neutral IDs", "Correct names", "Shuffled names"))):
            s = d[c]["success"]
            x = g + (j - 1) * w
            r = 100 * s["rate"]
            lo, hi = 100 * s["ci95"][0], 100 * s["ci95"][1]
            ax.bar(x, r, w * 0.9, color=col, edgecolor=NEUTRAL if hatch else "none", hatch=hatch, linewidth=0.6, label=name if g == 0 else None)
            ax.errorbar(x, r, yerr=[[r - lo], [hi - r]], fmt="none", ecolor=INK, elinewidth=0.7, capsize=2)
            ax.text(x, hi + 1.2, f"{r:.1f}", ha="center", va="bottom", fontsize=6.5)
        top = 100 * max(d[cs[0]]["success"]["ci95"][1], d[cs[1]]["success"]["ci95"][1]) + 6.5
        ax.plot([g - w, g - w, g, g], [top - 1.2, top, top, top - 1.2], color=NAMES, lw=0.8)
        ax.text(g - w / 2, top + 0.6, f"{sg(t['diff'])} pp", ha="center", va="bottom", color=NAMES, fontsize=7, fontweight="bold")
    ax.set_xticks([0, 1], [g[0] for g in groups])
    ax.set_ylim(0, 66)
    ax.set_ylabel("Strict placement accuracy (%)")
    ax.legend(loc="upper left", ncol=3, fontsize=6.5, handlelength=1.0, columnspacing=0.8, bbox_to_anchor=(0, 1.02))
    st.save(fig, os.path.join(out, "fig_names"))


# ------------------------------------------------------------------ Fig. forest (two panels)
def fig_forest(S1, G, S2, V, L4, out):
    c, g, s, v, l = S1["confirmatory"], G["confirmatory"], S2["confirmatory"], V["confirmatory"], L4["confirmatory"]
    ck = S2["checks"]
    A = [("Names vs neutral IDs, houses", c["H1_C1_vs_C0"], "holm_p", NAMES), ("Names vs neutral IDs, scenes", s["H1s_S1_vs_S0"], "holm_p", NAMES),
         ("+ text list vs names, houses†", c["H2_C2_vs_C1"], "holm_p", REL), ("+ JSON graph vs names + boxes, houses", g["G-A_GE_vs_GN"], "holm_p", REL),
         ("+ JSON graph vs names, scenes", s["H2s_S2_vs_S1"], "holm_p", REL), ("+ drawn arrows vs drawn boxes, houses", v["V-A_V1_vs_V0"], "holm_p", REL),
         ("+ compact graph vs names, repeated*", l["H-L1_L1_vs_S1_repeated"], "holm_p", REL)]
    B = [("Names: correct vs shuffled, houses", c["manipulation_C1_vs_C3"], "mcnemar_p", NAMES), ("Names: correct vs shuffled, scenes", ck["names_used_S1_vs_S3"], "mcnemar_p", NAMES),
         ("JSON graph: true vs inverted, houses", g["G-B_GE_vs_GR"], "holm_p", REL), ("JSON graph: true vs inverted, scenes", ck["graph_used_S2_vs_S4"], "mcnemar_p", REL),
         ("Drawn arrows: true vs inverted, houses", v["V-B_V1_vs_V2"], "holm_p", REL), ("Compact graph: true vs inverted, repeated*", l["H-L2_L1_vs_L2_repeated"], "holm_p", REL)]
    fig, axes = st.figure_grid(2, 1, width=st.WIDE, ratio=0.58, gridspec_kw={"height_ratios": [len(A), len(B)]})
    for ax, rows, lab in zip(axes, (A, B), ("(a) Adding information, against its own control", "(b) Correct minus corrupted content")):
        n = len(rows)
        for i, (name, t, pk, col) in enumerate(rows):
            y = n - 1 - i
            d, lo, hi = 100 * t["diff"], 100 * t["ci95"][0], 100 * t["ci95"][1]
            sig = t[pk] < .05
            ax.plot([lo, hi], [y, y], color=col, lw=1.4, solid_capstyle="butt")
            ax.plot(d, y, "o", ms=4.2, mfc=col if sig else "white", mec=col, mew=1.1)
            p = pn(t[pk]) + ("" if pk == "holm_p" else " ‡")
            ax.text(40.5, y, f"{sg(t['diff'])} {ci(t)}", ha="right", va="center", fontsize=6.8, color=col, fontweight="bold" if sig else "normal")
            ax.text(47.5, y, p, ha="right", va="center", fontsize=6.8, color=INK)
        ax.axvline(0, color=INK, lw=0.7)
        ax.set_yticks(range(n), [r[0] for r in rows][::-1])
        ax.set_xlim(-16, 48)
        ax.spines["bottom"].set_bounds(-16, 25)
        ax.set_xticks([-10, 0, 10, 20])
        ax.set_ylim(-0.6, n - 0.4)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.text(-16, n - 0.25, lab, ha="left", va="bottom", fontsize=7.5, fontweight="bold", color=NAVY, transform=ax.transData, bbox=dict(facecolor="white", edgecolor="none", pad=0.6), zorder=5)
        ax.text(40.5, n - 0.25, "pp [95% CI]", ha="right", va="bottom", fontsize=6.8, color=INK)
        ax.text(47.5, n - 0.25, "p", ha="right", va="bottom", fontsize=6.8, color=INK)
    for ax in axes:
        ax.set_xlabel("Difference in strict placement accuracy (percentage points)", x=0.32)
    axes[0].set_ylim(-0.6, len(A) + 0.35)
    axes[1].set_ylim(-0.6, len(B) + 0.35)
    st.save(fig, os.path.join(out, "fig_forest"))


# ------------------------------------------------------------------ Fig. repeated anchors
def fig_repeated(S2, out):
    h2, wi = S2["secondary"]["repeated"]["H2s"], S2["secondary"]["wrong_instance_S2_vs_S1_repeated"]
    fig, ax = st.figure(width=st.COLUMN, ratio=0.72)
    for i, (lab, t) in enumerate((("Correct\nplacement", h2), ("Wrong\ninstance", wi))):
        for j, (rv, col, name) in enumerate(((t["rate_a"], NAMES, "Names"), (t["rate_b"], REL, "Names + full graph"))):
            x = i + (j - 0.5) * 0.36
            ax.bar(x, 100 * rv, 0.32, color=col, label=name if i == 0 else None)
            ax.text(x, 100 * rv + 0.8, f"{100 * rv:.1f}", ha="center", va="bottom", fontsize=6.5)
        ax.text(i + 0.18, 100 * max(t["rate_a"], t["rate_b"]) + 5.5, f"{sg(t['diff'])} pp", ha="center", color=REL, fontsize=7, fontweight="bold")
    ax.set_xticks([0, 1], ["Correct\nplacement", "Wrong\ninstance"])
    ax.set_ylim(0, 47)
    ax.set_ylabel("Repeated-target edits (%, n = 200)")
    ax.legend(loc="upper right", fontsize=6.3, handlelength=1.0)
    st.save(fig, os.path.join(out, "fig_repeated"))


# ------------------------------------------------------------------ Fig. Stage 4 and run-to-run
def fig_stage4_flips(G, S2, V, L4, X, out):
    fig, (a, b) = st.figure_grid(1, 2, width=st.WIDE, ratio=0.34, gridspec_kw={"width_ratios": [1.45, 1]})
    d = L4["descriptive"]
    kinds = (("All edits\n(n = 400)", lambda c: d[c]["success"]), ("Repeated targets\n(n = 200)", lambda c: d[c]["by_kind"]["repeated"]),
             ("Unique targets\n(n = 200)", lambda c: d[c]["by_kind"]["unique"]))
    conds = (("S1", NAMES, None, "Names"), ("L1", REL, None, "+ compact true"), ("L2", "white", "////", "+ compact inverted"), ("L3", NEUTRAL, None, "+ length-matched filler"))
    w = 0.2
    for gi, (lab, get) in enumerate(kinds):
        for j, (cnd, col, hatch, name) in enumerate(conds):
            s = get(cnd)
            x = gi + (j - 1.5) * w
            r, lo, hi = 100 * s["rate"], 100 * s["ci95"][0], 100 * s["ci95"][1]
            a.bar(x, r, w * 0.9, color=col, edgecolor=REL if hatch else "none", hatch=hatch, lw=0.6, label=name if gi == 0 else None)
            a.errorbar(x, r, yerr=[[r - lo], [hi - r]], fmt="none", ecolor=INK, elinewidth=0.6, capsize=1.5)
    a.set_xticks(range(3), [k[0] for k in kinds])
    a.set_ylim(0, 75)
    a.set_ylabel("Strict placement accuracy (%)")
    a.legend(loc="upper left", ncol=2, fontsize=6.3, handlelength=1.0, columnspacing=0.8)
    vals = [("Same input,\ntwo runs", X["rerun_same_input"]["success_flip_pct"], NEUTRAL),
            ("Stage 1\ntrue/inv.", 100 * G["edge_use_flips_GE_vs_GR"]["DR"]["rate"], REL),
            ("Study 2\ntrue/inv.", 100 * S2["checks"]["flips_S2_vs_S4"]["DR"]["rate"], REL),
            ("Stage 3\ntrue/inv.", 100 * V["edge_use_flips_V1_vs_V2"]["DR"]["rate"], REL),
            ("Stage 4\ntrue/inv.", X["flips_true_vs_inverted_stage4_all_pct"], REL)]
    for i, (lab, val, col) in enumerate(vals):
        b.bar(i, val, 0.62, color=col)
        b.text(i, val + 0.6, f"{val:.1f}", ha="center", va="bottom", fontsize=6.5)
    b.set_xticks(range(len(vals)), [v_[0] for v_ in vals], fontsize=6.3)
    b.set_ylim(0, 35)
    b.set_ylabel("Edits whose success changes (%)")
    st.panel_labels([a, b])
    st.save(fig, os.path.join(out, "fig_stage4_flips"))


# ------------------------------------------------------------------ tables.tex
def tables(S1, G, S2, V, L4, out):
    T = []
    D1, Q4 = S1["descriptive"]["q8_0"], S1["descriptive"]["q4_K_M"]
    T.append(r"""\begin{table}[t]
\centering\small
\caption{\textbf{Study 1, SPG houses (360 edits per input).} Strict placement accuracy with 95\% cluster-bootstrap
intervals (by house), failure counts, and the exploratory 4-bit run.}
\label{tab:study1}
\begin{tabular}{lrrrrr}
\toprule
Input & 8-bit accuracy \% [95\% CI] & Wrong part & Wrong direction & No output & 4-bit accuracy \% \\
\midrule""")
    for cnd, nm in (("C0", "C0 neutral tags"), ("C1", "C1 part names"), ("C2", "C2 names + text relations"), ("C3", "C3 shuffled names")):
        k = D1[cnd]["classes"]
        T.append(f"{nm} & {f1(D1[cnd]['success']['rate'])} {ci(D1[cnd]['success'])} & {k['wrong_part']} & {k['wrong_direction']} & {k['no_output']} & {f1(Q4[cnd]['success']['rate'])} \\\\")
    T.append(r"""\bottomrule
\end{tabular}
\end{table}
""")
    T.append(r"""\begin{table}[t]
\centering\small
\caption{\textbf{Study 2, SketchyScene (400 edits per input; 200 unique and 200 repeated targets).} Accuracy with 95\%
cluster-bootstrap intervals (by scene) and failure counts. Every input lists the object boxes.}
\label{tab:study2}
\begin{tabular}{lrrrrrrr}
\toprule
Input & Accuracy \% [95\% CI] & Unique & Repeated & Wrong instance & Wrong object & Wrong dir. & No output \\
\midrule""")
    for cnd, nm in (("S0", "S0 neutral IDs"), ("S1", "S1 names"), ("S2", "S2 + true graph"), ("S3", "S3 shuffled names"), ("S4", "S4 + inverted graph")):
        d = S2["descriptive"][cnd]
        k = d["classes"]
        T.append(f"{nm} & {f1(d['success']['rate'])} {ci(d['success'])} & {f1(d['by_kind']['unique']['rate'])} & {f1(d['by_kind']['repeated']['rate'])} & {k['wrong_instance']} & {k['wrong_object']} & {k['wrong_direction']} & {k['no_output']} \\\\")
    T.append(r"""\bottomrule
\end{tabular}
\end{table}
""")
    T.append(r"""\begin{table}[t]
\centering\small
\caption{\textbf{Stage 1 (graph as JSON text) and Stage 3 (graph drawn on the canvas), the same 360 house edits.}
Every input also tags the strokes with part names. Accuracy with 95\% cluster-bootstrap intervals and failure counts.}
\label{tab:graphs}
\begin{tabular}{llrrrr}
\toprule
Stage & Input & Accuracy \% [95\% CI] & Wrong part & Wrong direction & No output \\
\midrule""")
    for stg, d, cs in (("1", G["descriptive"], (("GN", "names + boxes"), ("GE", "+ true relations"), ("GR", "+ inverted relations"))),
                       ("3", V["descriptive"], (("V0", "boxes drawn"), ("V1", "+ true arrows"), ("V2", "+ inverted arrows")))):
        for cnd, nm in cs:
            k = d[cnd]["classes"]
            T.append(f"{stg} & {cnd} {nm} & {f1(d[cnd]['success']['rate'])} {ci(d[cnd]['success'])} & {k['wrong_part']} & {k['wrong_direction']} & {k['no_output']} \\\\")
        if stg == "1":
            T.append(r"\midrule")
    T.append(r"""\bottomrule
\end{tabular}
\end{table}
""")
    d = L4["descriptive"]
    T.append(r"""\begin{table}[t]
\centering\small
\caption{\textbf{Stage 4, compact graph and length-matched filler (the 400 Study 2 edits).} Accuracy with 95\%
cluster-bootstrap intervals, overall and by target kind.}
\label{tab:stage4}
\begin{tabular}{lrrr}
\toprule
Input & All edits \% [95\% CI] & Repeated targets \% [95\% CI] & Unique targets \% [95\% CI] \\
\midrule""")
    for cnd, nm in (("S1", "S1 names (Study 2's input, run again)"), ("L1", "L1 + compact true graph"), ("L2", "L2 + compact inverted graph"), ("L3", "L3 + length-matched filler")):
        x = d[cnd]
        T.append(f"{nm} & {f1(x['success']['rate'])} {ci(x['success'])} & {f1(x['by_kind']['repeated']['rate'])} {ci(x['by_kind']['repeated'])} & {f1(x['by_kind']['unique']['rate'])} {ci(x['by_kind']['unique'])} \\\\")
    T.append(r"""\bottomrule
\end{tabular}
\end{table}
""")
    c, g, s, v, l = S1["confirmatory"], G["confirmatory"], S2["confirmatory"], V["confirmatory"], L4["confirmatory"]
    rows = [("RQ1", "H1: names vs neutral tags, houses", c["H1_C1_vs_C0"], "holm_p", "Supported"),
            ("RQ1", "H1s: names vs neutral IDs, scenes", s["H1s_S1_vs_S0"], "holm_p", "Supported"),
            ("RQ2", "H2: + text relations vs names, houses", c["H2_C2_vs_C1"], "holm_p", "Not supported"),
            ("RQ2", "G-A: + JSON graph vs names + boxes, houses", g["G-A_GE_vs_GN"], "holm_p", "Not supported (lower)"),
            ("RQ2", "H2s: + JSON graph vs names, scenes", s["H2s_S2_vs_S1"], "holm_p", "Not supported (lower)"),
            ("RQ2", "V-A: + drawn arrows vs drawn boxes, houses", v["V-A_V1_vs_V0"], "holm_p", "Not supported"),
            ("RQ2", "H-L1: + compact graph vs names, repeated", l["H-L1_L1_vs_S1_repeated"], "holm_p", "Not supported"),
            ("RQ3", "H3: graph gain, repeated minus unique", s["H3_repeated_minus_unique"], "perm_p", "Not supported"),
            ("Use", "G-B: true vs inverted JSON, houses", g["G-B_GE_vs_GR"], "holm_p", "No reliable difference"),
            ("Use", "V-B: true vs inverted arrows, houses", v["V-B_V1_vs_V2"], "holm_p", "No reliable difference"),
            ("Use", "H-L2: true vs inverted compact graph, repeated", l["H-L2_L1_vs_L2_repeated"], "holm_p", "No reliable difference"),
            ("Length", "H-L3: length-matched filler vs names, scenes", l["H-L3_L3_vs_S1_all"], "holm_p", "Not supported")]
    T.append(r"""\begin{table}[t]
\centering\small
\caption{\textbf{Every pre-registered confirmatory test.} Differences in percentage points with 95\% cluster-bootstrap
intervals. $p$: exact McNemar on paired edits, Holm-adjusted within each experiment; H3 uses a within-scene permutation
test. ``Supported'' needs an adjusted $p < .05$ in the predicted direction. A test that is not significant does not
show that the two inputs are equivalent.}
\label{tab:tests}
\begin{tabular}{llrrl}
\toprule
RQ & Test & Difference [95\% CI] & $p$ & Outcome \\
\midrule""")
    for rq, nm, t, pk, outc in rows:
        T.append(f"{rq} & {nm} & {sg(t['diff'])} {ci(t)} & {pn(t[pk])} & {outc} \\\\")
    T.append(r"""\bottomrule
\end{tabular}
\end{table}
""")
    # sensitivity (not pre-registered): one Holm family across all 12 confirmatory tests
    raw = {"H1": (c["H1_C1_vs_C0"], "Names vs neutral tags, houses"), "H1s": (s["H1s_S1_vs_S0"], "Names vs neutral IDs, scenes"),
           "H2": (c["H2_C2_vs_C1"], "+ text relations, houses"), "G-A": (g["G-A_GE_vs_GN"], "+ JSON graph, houses"),
           "H2s": (s["H2s_S2_vs_S1"], "+ JSON graph, scenes"), "V-A": (v["V-A_V1_vs_V0"], "+ drawn arrows, houses"),
           "H-L1": (l["H-L1_L1_vs_S1_repeated"], "+ compact graph, repeated"), "G-B": (g["G-B_GE_vs_GR"], "JSON true vs inverted, houses"),
           "V-B": (v["V-B_V1_vs_V2"], "Arrows true vs inverted, houses"), "H-L2": (l["H-L2_L1_vs_L2_repeated"], "Compact true vs inverted"),
           "H-L3": (l["H-L3_L3_vs_S1_all"], "Length-matched filler, scenes"), "H3": (s["H3_repeated_minus_unique"], "Repeated minus unique, scenes")}
    pr = {k: (t.get("mcnemar_p", t.get("perm_p")), t.get("holm_p", t.get("perm_p"))) for k, (t, _) in raw.items()}
    order = sorted(pr, key=lambda k: pr[k][0])
    adj, run = {}, 0.0
    for i, k in enumerate(order):
        run = max(run, min(1.0, (len(order) - i) * pr[k][0]))
        adj[k] = run
    T.append(r"""\begin{table}[t]
\centering\small
\caption{\textbf{Sensitivity check (not pre-registered): one Holm correction across all 12 confirmatory tests.} The
pre-registered correction was within each experiment. Raw $p$: exact McNemar (H3: permutation).}
\label{tab:holmall}
\begin{tabular}{llrrr}
\toprule
Test & Contrast & Raw $p$ & Holm within experiment & Holm across all 12 \\
\midrule""")
    for k in order:
        T.append(f"{k} & {raw[k][1]} & {pn(pr[k][0])} & {pn(pr[k][1])} & {pn(adj[k])} \\\\")
    T.append(r"""\bottomrule
\end{tabular}
\end{table}
""")
    open(os.path.join(out, "tables.tex"), "w", encoding="utf-8").write("\n".join(T).replace(M, "$-$").replace("<.001", "$<$.001"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(HERE, "..", "..", "..", "results"), help="the repository's results/ folder")
    ap.add_argument("--out", default=HERE)
    a = ap.parse_args()
    st.use_style()
    S1, G, S2, V, L4, X = load(a.results)
    fig_names(S1, S2, a.out)
    fig_forest(S1, G, S2, V, L4, a.out)
    fig_repeated(S2, a.out)
    fig_stage4_flips(G, S2, V, L4, X, a.out)
    tables(S1, G, S2, V, L4, a.out)
    print("figures and tables.tex written to", a.out)


if __name__ == "__main__":
    main()

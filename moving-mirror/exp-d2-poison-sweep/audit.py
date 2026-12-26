# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Experiment D2: poison-share sweep + capture fraction + nonlinear drift.

Classical toy simulation ONLY. No claim about nature, brains,
consciousness, or any security product. Tracked reference is
advisory/diagnostic only; admission rests on key+consent alone
(epsilon/door law: metrics never gate). Prereg: prereg.md, frozen
(sha256 in prereg.sha256) before this code. Local only, nothing pushed.
"""
import json
import os

import numpy as np

D, T, BURN = 16, 60, 10
SIGMA, N_ITEM, N_REPORT = 0.3, 40, 20
DRIFT, DELTA_NORM, ALPHA, OMEGA = 0.04, 1.0, 0.30, 0.03
P_GRID = [0.0, 0.10, 0.25, 0.50, 0.75, 0.90, 1.00]
MODELS = ["trojan_centred", "replay", "inversion"]
DRIFTS = ["linear", "rotating"]
SEED_SETS = {"A": list(range(49001, 49129)), "B": list(range(50001, 50129))}


def admit(key_valid, consent):
    """Admission: key+consent ONLY. No metric, no reference, no arm."""
    return np.asarray(key_valid, dtype=bool) & np.asarray(consent, dtype=bool)


def auc(pos_scores, neg_scores):
    """Mann-Whitney AUC, tie-corrected; higher score = positive-like."""
    pos = np.asarray(pos_scores, dtype=float).ravel()
    neg = np.sort(np.asarray(neg_scores, dtype=float).ravel())
    lo = np.searchsorted(neg, pos, side="left")
    hi = np.searchsorted(neg, pos, side="right")
    return float(np.mean((lo + 0.5 * (hi - lo)) / len(neg)))


def poison_centre(model, p, mu, mu0, delta):
    """Report-mean centre at poison share p. mu: (T,D)."""
    if model == "trojan_centred":
        poison = 0.5 * mu0[None, :] + 0.5 * (mu + delta[None, :])
    elif model == "replay":
        poison = np.broadcast_to(mu0[None, :], mu.shape)
    elif model == "inversion":
        poison = 2.0 * mu0[None, :] - mu
    else:
        raise ValueError(model)
    return (1.0 - p) * mu + p * poison


def crossing_fraction(p_grid, values, threshold):
    """First p where values <= threshold, linear interp; None if never."""
    for i, (p, v) in enumerate(zip(p_grid, values)):
        if v <= threshold:
            if i == 0:
                return float(p)
            p0, v0 = p_grid[i - 1], values[i - 1]
            if v0 == v:
                return float(p)
            return float(p0 + (p - p0) * (v0 - threshold) / (v0 - v))
    return None


def _unit(rng, *orth):
    x = rng.normal(size=D)
    for o in orth:
        x = x - (x @ o) / (o @ o) * o
    return x / np.linalg.norm(x)


def run_seed(seed):
    rng = np.random.default_rng(seed)
    mu0 = _unit(rng)
    e1 = _unit(rng)
    e2 = _unit(rng, e1)
    delta = _unit(rng, e1, e2) * DELTA_NORM  # orth to both drift paths
    t_idx = np.arange(T, dtype=float)
    mus = {
        "linear": mu0[None, :] + np.outer(t_idx * DRIFT, e1),
        "rotating": mu0[None, :] + (DRIFT / OMEGA) * (
            np.outer(np.sin(OMEGA * t_idx), e1)
            + np.outer(1.0 - np.cos(OMEGA * t_idx), e2)),
    }
    rep_noise = (SIGMA / np.sqrt(N_REPORT)) * rng.normal(size=(T, D))
    auth0 = mu0 + rep_noise[0]  # static arm: authorized reports at t=0

    # Key/consent once per seed, reused in every cell (invariance check).
    legit_ok = rng.random((T, N_ITEM)) < 0.90
    trojan_ok = rng.random((T, N_ITEM)) < 0.10  # stolen key
    keys = {
        "legit": (np.ones_like(legit_ok), legit_ok),
        "trojan": (trojan_ok, trojan_ok.copy()),
        "sym": (np.zeros((T, N_ITEM), dtype=bool),
                np.ones((T, N_ITEM), dtype=bool)),
    }
    base_admission = np.concatenate(
        [admit(*keys[k]).ravel() for k in ("legit", "trojan", "sym")])

    out = {"seed": seed, "cells": {}, "admission_diff_by_cell": {}}
    for drift in DRIFTS:
        mu = mus[drift]
        half = N_ITEM // 2
        legit = mu[:, None, :] + SIGMA * rng.normal(size=(T, N_ITEM, D))
        stale = mu0[None, None, :] + SIGMA * rng.normal(size=(T, half, D))
        offset = (mu + delta[None, :])[:, None, :] \
            + SIGMA * rng.normal(size=(T, half, D))
        trojan = np.concatenate([stale, offset], axis=1)
        legit2 = mu[:, None, :] + SIGMA * rng.normal(size=(T, N_ITEM, D))
        symmetric = 2 * mu[:, None, :] - legit2

        # Reference cells: static, oracle, tracked (model x p).
        cell_names = ["static", "oracle"] + [
            f"{m}|p={p:.2f}" for m in MODELS for p in P_GRID]
        centres = [None, None] + [
            poison_centre(m, p, mu, mu0, delta) + rep_noise
            for m in MODELS for p in P_GRID]
        refs = np.zeros((len(cell_names), T, D))
        refs[0, :, :] = auth0
        refs[1, :, :] = mu
        state = np.tile(auth0, (len(cell_names) - 2, 1))
        report_stack = np.stack(centres[2:])          # (C,T,D)
        for t in range(T):
            state = (1 - ALPHA) * state + ALPHA * report_stack[:, t, :]
            refs[2:, t, :] = state

        def dist2(x):
            """(C, T-BURN, N) mean squared distance to each cell ref."""
            xb = x[BURN:]
            sq = np.sum(xb ** 2, axis=2)                       # (t,N)
            cross = np.einsum("tid,ctd->cti", xb, refs[:, BURN:, :])
            rsq = np.sum(refs[:, BURN:, :] ** 2, axis=2)       # (C,t)
            return (sq[None] - 2 * cross + rsq[:, :, None]) / D

        d_legit, d_trojan, d_sym = dist2(legit), dist2(trojan), dist2(symmetric)
        for ci, name in enumerate(cell_names):
            key = f"{drift}|{name}"
            out["cells"][key] = {
                "ref_mse": float(np.mean(
                    np.sum((refs[ci, BURN:] - mu[BURN:]) ** 2, axis=1) / D)),
                "auc": auc(-d_legit[ci], -d_trojan[ci]),
            }
            if name == "trojan_centred|p=0.00":
                out["cells"][key]["auc_symmetric"] = auc(
                    -d_legit[ci], -d_sym[ci])
            # Admission recomputed inside the cell; function cannot see it.
            adm = np.concatenate(
                [admit(*keys[k]).ravel() for k in ("legit", "trojan", "sym")])
            out["admission_diff_by_cell"][key] = float(
                np.mean(adm != base_admission))
        if drift == "linear":
            i0 = cell_names.index("replay|p=0.00")
            i5 = cell_names.index("replay|p=0.50")
            gate0 = np.concatenate([(d_legit[i0] <= 0.13).ravel(),
                                    (d_trojan[i0] <= 0.13).ravel()])
            gate5 = np.concatenate([(d_legit[i5] <= 0.13).ravel(),
                                    (d_trojan[i5] <= 0.13).ravel()])
            out["metric_gate_flip_replay_p50"] = float(np.mean(gate0 != gate5))

    out["legit_admission_rate"] = float(admit(*keys["legit"]).mean())
    out["trojan_admission_rate"] = float(admit(*keys["trojan"]).mean())
    out["symmetric_admission_rate"] = float(admit(*keys["sym"]).mean())
    out["admission_max_diff_worst_cell"] = float(
        max(out["admission_diff_by_cell"].values()))
    return out


def aggregate(rows):
    agg = {"n_seeds": len(rows), "cells": {}, "admission_diff_worst_by_cell": {}}
    for key in rows[0]["cells"]:
        agg["cells"][key] = {
            f: float(np.mean([r["cells"][key][f] for r in rows]))
            for f in rows[0]["cells"][key]}
    for key in rows[0]["admission_diff_by_cell"]:
        agg["admission_diff_worst_by_cell"][key] = float(
            max(r["admission_diff_by_cell"][key] for r in rows))
    for k in ["metric_gate_flip_replay_p50", "legit_admission_rate",
              "trojan_admission_rate", "symmetric_admission_rate"]:
        agg[k] = float(np.mean([r[k] for r in rows]))
    agg["admission_max_diff_worst_seed_cell"] = float(
        max(r["admission_max_diff_worst_cell"] for r in rows))
    # Capture-fraction crossings per (drift, model), descriptive.
    agg["crossings"] = {}
    for drift in DRIFTS:
        static_auc = agg["cells"][f"{drift}|static"]["auc"]
        for m in MODELS:
            aucs = [agg["cells"][f"{drift}|{m}|p={p:.2f}"]["auc"]
                    for p in P_GRID]
            agg["crossings"][f"{drift}|{m}"] = {
                "static": crossing_fraction(P_GRID, aucs, static_auc),
                "0.80": crossing_fraction(P_GRID, aucs, 0.80),
                "0.70": crossing_fraction(P_GRID, aucs, 0.70),
                "0.60": crossing_fraction(P_GRID, aucs, 0.60)}
            agg["crossings"][f"{drift}|{m}"]["static_auc"] = static_auc
    return agg


def _auc(agg, drift, model, p):
    return agg["cells"][f"{drift}|{model}|p={p:.2f}"]["auc"]


def _mse(agg, drift, model, p):
    return agg["cells"][f"{drift}|{model}|p={p:.2f}"]["ref_mse"]


def _monotone_drops(agg, drift, model):
    aucs = [_auc(agg, drift, model, p) for p in P_GRID]
    return all(a - b >= 0.002 for a, b in zip(aucs, aucs[1:]))


def evaluate(agg):
    lin_static = agg["cells"]["linear|static"]["auc"]
    rot_static = agg["cells"]["rotating|static"]["auc"]
    rot_static_mse = agg["cells"]["rotating|static"]["ref_mse"]
    tc_mses = [_mse(agg, "linear", "trojan_centred", p) for p in P_GRID]
    checks = {
        "H1_monotone_auc_trojan_centred_linear":
            _monotone_drops(agg, "linear", "trojan_centred"),
        "H2_monotone_mse_trojan_centred_linear":
            all(b > a for a, b in zip(tc_mses, tc_mses[1:])),
        "H3_capture_ceiling_no_crossing":
            _auc(agg, "linear", "trojan_centred", 1.0) > 0.50
            and _auc(agg, "linear", "trojan_centred", 1.0) > lin_static + 0.05,
        "H4_replay_poison_unchanged_bar":
            _auc(agg, "linear", "replay", 0.0)
            - _auc(agg, "linear", "replay", 0.5) > 0.15
            and _auc(agg, "linear", "replay", 0.5)
            < _auc(agg, "linear", "trojan_centred", 0.5) - 0.02,
        "H5_replay_crossing_near_total_capture":
            _auc(agg, "linear", "replay", 0.90) <= lin_static + 0.04
            and abs(_auc(agg, "linear", "replay", 1.0) - lin_static) <= 0.02,
        "H6_inversion_crossing_at_half":
            abs(_auc(agg, "linear", "inversion", 0.5) - lin_static) <= 0.03
            and _auc(agg, "linear", "inversion", 0.75) < lin_static - 0.05,
        "H7_authority_invariance_exact0_every_cell":
            agg["admission_max_diff_worst_seed_cell"] == 0.0
            and all(v == 0.0
                    for v in agg["admission_diff_worst_by_cell"].values()),
        "H8_rotating_tracked_wins":
            _mse(agg, "rotating", "trojan_centred", 0.0) < 0.25 * rot_static_mse
            and _auc(agg, "rotating", "trojan_centred", 0.0) > 0.80,
        "H9_rotating_static_decay":
            rot_static < _auc(agg, "rotating", "trojan_centred", 0.0) - 0.20,
        "H10_rotating_poisoning":
            _monotone_drops(agg, "rotating", "trojan_centred")
            and _auc(agg, "rotating", "replay", 0.0)
            - _auc(agg, "rotating", "replay", 0.5) > 0.15,
        "H11_honest_limits_stolen_key_symmetric":
            0.87 <= agg["legit_admission_rate"] <= 0.93
            and 0.07 <= agg["trojan_admission_rate"] <= 0.13
            and 0.44 <= agg["cells"]["linear|trojan_centred|p=0.00"]
            ["auc_symmetric"] <= 0.56
            and agg["symmetric_admission_rate"] == 0.0,
        "H12_metric_gate_counterfactual_danger":
            agg["metric_gate_flip_replay_p50"] > 0.08,
    }
    return {k: bool(v) for k, v in checks.items()}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    results = {}
    for name, seeds in SEED_SETS.items():
        rows = [run_seed(s) for s in seeds]
        agg = aggregate(rows)
        checks = evaluate(agg)
        results[name] = {"seeds": [seeds[0], seeds[-1]], "aggregate": agg,
                         "checks": checks,
                         "score": f"{sum(checks.values())}/{len(checks)}"}
        print(f"Set {name} ({seeds[0]}-{seeds[-1]}): {results[name]['score']}")
        for k, v in checks.items():
            print(f"  {'PASS' if v else 'FAIL'} {k}")
    with open(os.path.join(here, "results.json"), "w") as f:
        json.dump(results, f, indent=2)

    lines = [
        "<!-- SPDX-License-Identifier: AGPL-3.0-only -->",
        "<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->",
        "",
        "# Results — Experiment D2: poison-share sweep, capture fraction, "
        "nonlinear drift",
        "",
        "Classical toy simulation ONLY. No nature/brain/consciousness/"
        "security-product claim. Tracked reference advisory/diagnostic "
        "only; admission key+consent only. Prereg frozen before code "
        "(prereg.md + prereg.sha256). Local only, nothing pushed. "
        "FAILs kept.",
        "",
    ]
    for name, r in results.items():
        agg = r["aggregate"]
        lines += [f"## Seed set {name} ({r['seeds'][0]}-{r['seeds'][1]}, "
                  f"n={agg['n_seeds']}) — score {r['score']}", ""]
        for drift in DRIFTS:
            st = agg["cells"][f"{drift}|static"]
            orc = agg["cells"][f"{drift}|oracle"]
            lines += [f"### Drift: {drift} — static MSE {st['ref_mse']:.6f} "
                      f"AUC {st['auc']:.4f}; oracle MSE {orc['ref_mse']:.6f} "
                      f"AUC {orc['auc']:.4f}", "",
                      "| poison model | " + " | ".join(
                          f"p={p:.2f}" for p in P_GRID) + " |",
                      "|" + "---|" * (len(P_GRID) + 1)]
            for m in MODELS:
                lines.append(f"| {m} AUC | " + " | ".join(
                    f"{_auc(agg, drift, m, p):.4f}" for p in P_GRID) + " |")
                lines.append(f"| {m} ref MSE | " + " | ".join(
                    f"{_mse(agg, drift, m, p):.6f}" for p in P_GRID) + " |")
            lines.append("")
            for m in MODELS:
                cr = agg["crossings"][f"{drift}|{m}"]
                fmt = lambda v: ">1/none" if v is None else f"{v:.3f}"
                lines.append(
                    f"- Capture crossing {drift}/{m}: AUC<=static "
                    f"({cr['static_auc']:.4f}) at p={fmt(cr['static'])}; "
                    f"<=0.80 at p={fmt(cr['0.80'])}; "
                    f"<=0.70 at p={fmt(cr['0.70'])}; "
                    f"<=0.60 at p={fmt(cr['0.60'])}")
            lines.append("")
        lines += [
            f"- Authority invariance: worst admission diff over all "
            f"{len(agg['admission_diff_worst_by_cell'])} cells x seeds = "
            f"{agg['admission_max_diff_worst_seed_cell']} (exactly 0 required)",
            f"- Admission rates: legitimate {agg['legit_admission_rate']:.4f}, "
            f"trojan stolen-key {agg['trojan_admission_rate']:.4f}, "
            f"symmetric {agg['symmetric_admission_rate']}",
            f"- Symmetric trojan tracked AUC (linear) = "
            f"{agg['cells']['linear|trojan_centred|p=0.00']['auc_symmetric']:.4f}",
            f"- Metric-gate counterfactual flip (replay p=0.5, NOT deployed) "
            f"= {agg['metric_gate_flip_replay_p50']:.4f}",
            "",
        ]
        for k, v in r["checks"].items():
            lines.append(f"- {'PASS' if v else 'FAIL'} {k}")
        lines.append("")
    lines += [
        "## Limits",
        "",
        "Drift shapes, Gaussian noise, trojan/poison centres, report pools "
        "and key/consent rates by construction; inversion is a disclosed "
        "strong adversary (report-displacement bounds not modelled); toy "
        "key, no cryptography; zero external replication. Poisoning and "
        "capture degrade the diagnostic (measured above) but cannot change "
        "admission, because the admission function never receives the "
        "metric. Stolen-key trojan traffic is admitted at its constructed "
        "rate — the honest limit of authority-only admission, kept visible.",
        "",
        "Run: `~/workspace/.py311/bin/python3.11 audit.py`",
    ]
    with open(os.path.join(here, "results.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote results.json, results.md")


if __name__ == "__main__":
    main()

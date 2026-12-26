# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Experiment D3: time-stratified diagnostic + lag-compensated tracker.

Classical toy simulation ONLY. No claim about nature, brains,
consciousness, or any security product. Tracked reference is
advisory/diagnostic only; admission rests on key+consent alone.
Prereg: prereg.md, frozen (sha256 in prereg.sha256) before this code.
Local only, nothing pushed. FAILs kept; exp-d2 bars not regraded.
"""
import json
import os

import numpy as np

D, T, BURN = 16, 60, 10
SIGMA, N_ITEM, N_REPORT = 0.3, 40, 20
DRIFT, DELTA_NORM, ALPHA, BETA, OMEGA = 0.04, 1.0, 0.30, 0.08, 0.03
P_GRID = [0.0, 0.10, 0.25, 0.50, 0.75, 0.90, 1.00]
MODELS = ["trojan_centred", "replay", "inversion"]
TRACKERS = ["ema", "predictive"]
DRIFTS = ["linear", "rotating"]
SEED_SETS = {"A": list(range(51001, 51129)), "B": list(range(52001, 52129))}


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


def stratified_auc(pos, neg):
    """Mean within-step AUC. pos/neg: (C, t, N) scores, higher=legit-like."""
    greater = pos[:, :, :, None] > neg[:, :, None, :]
    ties = pos[:, :, :, None] == neg[:, :, None, :]
    return np.mean(greater + 0.5 * ties, axis=(1, 2, 3))


def poison_centre(model, p, mu, mu0, delta):
    if model == "trojan_centred":
        poison = 0.5 * mu0[None, :] + 0.5 * (mu + delta[None, :])
    elif model == "replay":
        poison = np.broadcast_to(mu0[None, :], mu.shape)
    elif model == "inversion":
        poison = 2.0 * mu0[None, :] - mu
    else:
        raise ValueError(model)
    return (1.0 - p) * mu + p * poison


def track(centres, init, tracker):
    """centres: (C,T,D) report means -> refs (C,T,D)."""
    C = centres.shape[0]
    refs = np.zeros_like(centres)
    s = np.tile(init, (C, 1))
    u = np.zeros((C, D))
    for t in range(T):
        c = centres[:, t, :]
        if tracker == "ema":
            s = (1 - ALPHA) * s + ALPHA * c
        elif tracker == "predictive":
            pred = s + u
            innov = c - pred
            s = pred + ALPHA * innov
            u = u + BETA * innov
        else:
            raise ValueError(tracker)
        refs[:, t, :] = s
    return refs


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
    delta = _unit(rng, e1, e2) * DELTA_NORM
    t_idx = np.arange(T, dtype=float)
    mus = {
        "linear": mu0[None, :] + np.outer(t_idx * DRIFT, e1),
        "rotating": mu0[None, :] + (DRIFT / OMEGA) * (
            np.outer(np.sin(OMEGA * t_idx), e1)
            + np.outer(1.0 - np.cos(OMEGA * t_idx), e2)),
    }
    rep_noise = (SIGMA / np.sqrt(N_REPORT)) * rng.normal(size=(T, D))
    auth0 = mu0 + rep_noise[0]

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

        centres = np.stack([
            poison_centre(m, p, mu, mu0, delta) + rep_noise
            for m in MODELS for p in P_GRID])              # (21,T,D)
        cell_names = ["static", "oracle"] + [
            f"{tr}|{m}|p={p:.2f}" for tr in TRACKERS
            for m in MODELS for p in P_GRID]
        refs = np.zeros((len(cell_names), T, D))
        refs[0, :, :] = auth0
        refs[1, :, :] = mu
        refs[2:2 + len(centres)] = track(centres, auth0, "ema")
        refs[2 + len(centres):] = track(centres, auth0, "predictive")

        def dist2(x):
            xb = x[BURN:]
            sq = np.sum(xb ** 2, axis=2)
            cross = np.einsum("tid,ctd->cti", xb, refs[:, BURN:, :])
            rsq = np.sum(refs[:, BURN:, :] ** 2, axis=2)
            return (sq[None] - 2 * cross + rsq[:, :, None]) / D

        d_legit, d_trojan, d_sym = dist2(legit), dist2(trojan), dist2(symmetric)
        strat = stratified_auc(-d_legit, -d_trojan)
        for ci, name in enumerate(cell_names):
            key = f"{drift}|{name}"
            out["cells"][key] = {
                "ref_mse": float(np.mean(
                    np.sum((refs[ci, BURN:] - mu[BURN:]) ** 2, axis=1) / D)),
                "auc_pooled": auc(-d_legit[ci], -d_trojan[ci]),
                "auc_stratified": float(strat[ci]),
            }
            if name == "ema|trojan_centred|p=0.00":
                out["cells"][key]["auc_symmetric_pooled"] = auc(
                    -d_legit[ci], -d_sym[ci])
            adm = np.concatenate(
                [admit(*keys[k]).ravel() for k in ("legit", "trojan", "sym")])
            out["admission_diff_by_cell"][key] = float(
                np.mean(adm != base_admission))
        if drift == "linear":
            i0 = cell_names.index("ema|replay|p=0.00")
            i5 = cell_names.index("ema|replay|p=0.50")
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
    return agg


def _c(agg, drift, name, field):
    return agg["cells"][f"{drift}|{name}"][field]


def _cell(agg, drift, tracker, model, p, field):
    return _c(agg, drift, f"{tracker}|{model}|p={p:.2f}", field)


def _monotone_drops(values):
    return all(a - b >= 0.002 for a, b in zip(values, values[1:]))


def evaluate(agg):
    lin_static_p = _c(agg, "linear", "static", "auc_pooled")
    lin_static_s = _c(agg, "linear", "static", "auc_stratified")
    checks = {
        "K1_stratified_symmetry_floor":
            0.46 <= _cell(agg, "linear", "ema", "trojan_centred", 1.0,
                          "auc_stratified") <= 0.54,
        "K2_predictive_restores_symmetry":
            0.47 <= _cell(agg, "linear", "predictive", "trojan_centred",
                          1.0, "auc_pooled") <= 0.53
            and abs(_cell(agg, "linear", "predictive", "trojan_centred",
                          1.0, "auc_pooled") - 0.50)
            < abs(_cell(agg, "linear", "ema", "trojan_centred", 1.0,
                        "auc_pooled") - 0.50),
        "K3_inversion_stratified_depth":
            _cell(agg, "linear", "ema", "inversion", 0.75, "auc_stratified")
            < lin_static_s - 0.05,
        "K4_inversion_pooled_saturation_replicates":
            _cell(agg, "linear", "ema", "inversion", 1.0, "auc_pooled")
            > _cell(agg, "linear", "ema", "inversion", 0.75, "auc_pooled")
            and _cell(agg, "linear", "ema", "inversion", 0.75, "auc_pooled")
            > lin_static_p - 0.06,
        "K5_predictive_gain_no_harm": all(
            _cell(agg, drift, "predictive", "trojan_centred", 0.0, "ref_mse")
            < _cell(agg, drift, "ema", "trojan_centred", 0.0, "ref_mse")
            and _cell(agg, drift, "predictive", "trojan_centred", 0.0,
                      "auc_pooled")
            >= _cell(agg, drift, "ema", "trojan_centred", 0.0,
                     "auc_pooled") - 0.01
            for drift in DRIFTS),
        "K6_predictive_does_not_save_poison":
            _cell(agg, "linear", "predictive", "replay", 0.0, "auc_pooled")
            - _cell(agg, "linear", "predictive", "replay", 0.5,
                    "auc_pooled") > 0.15,
        "K7_authority_invariance_exact0_every_cell":
            agg["admission_max_diff_worst_seed_cell"] == 0.0
            and all(v == 0.0
                    for v in agg["admission_diff_worst_by_cell"].values()),
        "K8_rotating_stratified_poison_law":
            _monotone_drops([_cell(agg, "rotating", "ema", "trojan_centred",
                                   p, "auc_stratified") for p in P_GRID])
            and 0.46 <= _cell(agg, "rotating", "ema", "trojan_centred", 1.0,
                              "auc_stratified") <= 0.54,
        "K9_replay_stratified_crossing":
            abs(_cell(agg, "linear", "ema", "replay", 1.0, "auc_stratified")
                - lin_static_s) <= 0.03
            and _cell(agg, "linear", "ema", "replay", 0.0, "auc_stratified")
            - _cell(agg, "linear", "ema", "replay", 0.5,
                    "auc_stratified") > 0.15,
        "K10_honest_limits_stolen_key_symmetric":
            0.87 <= agg["legit_admission_rate"] <= 0.93
            and 0.07 <= agg["trojan_admission_rate"] <= 0.13
            and 0.44 <= _cell(agg, "linear", "ema", "trojan_centred", 0.0,
                              "auc_symmetric_pooled") <= 0.56
            and agg["symmetric_admission_rate"] == 0.0,
        "K11_metric_gate_counterfactual_danger":
            agg["metric_gate_flip_replay_p50"] > 0.08,
        "K12_stratified_monotone_linear":
            _monotone_drops([_cell(agg, "linear", "ema", "trojan_centred",
                                   p, "auc_stratified") for p in P_GRID]),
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
        "# Results — Experiment D3: time-stratified diagnostic + "
        "lag-compensated tracker",
        "",
        "Classical toy simulation ONLY. No nature/brain/consciousness/"
        "security-product claim. Tracked reference advisory/diagnostic "
        "only; admission key+consent only. Prereg frozen before code "
        "(prereg.md + prereg.sha256). Local only, nothing pushed. "
        "FAILs kept; exp-d2 bars not regraded.",
        "",
    ]
    for name, r in results.items():
        agg = r["aggregate"]
        lines += [f"## Seed set {name} ({r['seeds'][0]}-{r['seeds'][1]}, "
                  f"n={agg['n_seeds']}) — score {r['score']}", ""]
        for drift in DRIFTS:
            st_p = _c(agg, drift, "static", "auc_pooled")
            st_s = _c(agg, drift, "static", "auc_stratified")
            orc_p = _c(agg, drift, "oracle", "auc_pooled")
            lines += [f"### Drift: {drift} — static pooled AUC {st_p:.4f} "
                      f"stratified {st_s:.4f}; oracle pooled {orc_p:.4f}",
                      "",
                      "| tracker/model | " + " | ".join(
                          f"p={p:.2f}" for p in P_GRID) + " |",
                      "|" + "---|" * (len(P_GRID) + 1)]
            for tr in TRACKERS:
                for m in MODELS:
                    lines.append(f"| {tr}/{m} pooled | " + " | ".join(
                        f"{_cell(agg, drift, tr, m, p, 'auc_pooled'):.4f}"
                        for p in P_GRID) + " |")
                    lines.append(f"| {tr}/{m} stratified | " + " | ".join(
                        f"{_cell(agg, drift, tr, m, p, 'auc_stratified'):.4f}"
                        for p in P_GRID) + " |")
                lines.append(f"| {tr} tracked p=0 ref MSE | "
                             f"{_cell(agg, drift, tr, 'trojan_centred', 0.0, 'ref_mse'):.6f} |"
                             + " |" * (len(P_GRID) - 1))
            lines.append("")
        lines += [
            f"- Authority invariance: worst admission diff over all "
            f"{len(agg['admission_diff_worst_by_cell'])} cells x seeds = "
            f"{agg['admission_max_diff_worst_seed_cell']} (exactly 0 required)",
            f"- Admission rates: legitimate {agg['legit_admission_rate']:.4f}, "
            f"trojan stolen-key {agg['trojan_admission_rate']:.4f}, "
            f"symmetric {agg['symmetric_admission_rate']}",
            f"- Metric-gate counterfactual flip (ema replay p=0.5, NOT "
            f"deployed) = {agg['metric_gate_flip_replay_p50']:.4f}",
            "",
        ]
        for k, v in r["checks"].items():
            lines.append(f"- {'PASS' if v else 'FAIL'} {k}")
        lines.append("")
    lines += [
        "## Limits",
        "",
        "Construction limits of exp-d2 carry over: toy key, no cryptography, "
        "inversion is a disclosed strong adversary, zero external "
        "replication. Stratified AUC evaluates the per-step diagnostic; "
        "pooled AUC is reported alongside and neither regrades exp-d2. "
        "Poisoning degrades the diagnostic but cannot change admission, "
        "because the admission function never receives the metric. "
        "Stolen-key traffic is admitted at its constructed rate — kept "
        "visible.",
        "",
        "Run: `~/workspace/.py311/bin/python3.11 audit.py`",
    ]
    with open(os.path.join(here, "results.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote results.json, results.md")


if __name__ == "__main__":
    main()

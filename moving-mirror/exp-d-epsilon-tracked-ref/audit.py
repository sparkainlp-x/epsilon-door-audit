# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Experiment D: moving/tracked reference in epsilon/seam door under drift.

Classical toy simulation ONLY. No claim about nature, brains,
consciousness, or any security product. Tracked reference is
advisory/diagnostic only; admission rests on key+consent alone
(epsilon b70999d / door d348eac law: metrics never gate).
Prereg: prereg.md (frozen before this code). Local only, nothing pushed.
"""
import json
import os

import numpy as np

D, T, BURN = 16, 60, 10
SIGMA, N_ITEM, N_REPORT = 0.3, 40, 20
DRIFT, DELTA_NORM, ALPHA = 0.04, 1.0, 0.30
ARMS = ["static", "tracked_authorized", "tracked_unauthenticated",
        "oracle", "lag8_authorized", "wrong_gain_authorized"]
SEED_SETS = {"A": list(range(45001, 45129)), "B": list(range(46001, 46129))}


def admit(key_valid, consent):
    """Admission: key+consent ONLY. No metric, no reference, by design."""
    return np.asarray(key_valid, dtype=bool) & np.asarray(consent, dtype=bool)


def auc(pos_scores, neg_scores):
    """Mann-Whitney AUC with tie correction; higher score = positive-like."""
    pos = np.asarray(pos_scores, dtype=float).ravel()
    neg = np.asarray(neg_scores, dtype=float).ravel()
    allv = np.concatenate([pos, neg])
    order = np.argsort(allv, kind="mergesort")
    ranks = np.empty(len(allv), dtype=float)
    sorted_v = allv[order]
    i = 0
    while i < len(allv):
        j = i
        while j + 1 < len(allv) and sorted_v[j + 1] == sorted_v[i]:
            j += 1
        ranks[order[i:j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    r_pos = ranks[:len(pos)].sum()
    return float((r_pos - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def tau(sigma):
    return sigma ** 2 * (1 + 3 * np.sqrt(2 / D))


def run_seed(seed):
    rng = np.random.default_rng(seed)
    mu0 = rng.normal(size=D); mu0 /= np.linalg.norm(mu0)
    v = rng.normal(size=D); v /= np.linalg.norm(v); v *= DRIFT
    delta = rng.normal(size=D)
    delta -= (delta @ v) / (v @ v) * v
    delta = delta / np.linalg.norm(delta) * DELTA_NORM
    t_idx = np.arange(T)
    mu = mu0[None, :] + np.outer(t_idx, v)               # (T,D) true reference

    # Report means per step (mean of N_REPORT reports => sigma/sqrt(N)).
    rep_noise = SIGMA / np.sqrt(N_REPORT)
    auth_reports = mu + rep_noise * rng.normal(size=(T, D))
    poison_centre = 0.75 * mu + 0.25 * mu0[None, :] + 0.25 * delta[None, :]
    unauth_reports = poison_centre + rep_noise * rng.normal(size=(T, D))

    # Reference estimate per arm, per step.
    refs = {a: np.zeros((T, D)) for a in ARMS}
    refs["static"][:] = auth_reports[0]
    refs["oracle"][:] = mu
    state = {a: auth_reports[0].copy() for a in
             ["tracked_authorized", "tracked_unauthenticated",
              "lag8_authorized", "wrong_gain_authorized"]}
    for t in range(T):
        state["tracked_authorized"] = (1 - ALPHA) * state["tracked_authorized"] \
            + ALPHA * auth_reports[t]
        state["tracked_unauthenticated"] = (1 - ALPHA) * state["tracked_unauthenticated"] \
            + ALPHA * unauth_reports[t]
        lagged = auth_reports[max(0, t - 8)]
        state["lag8_authorized"] = (1 - ALPHA) * state["lag8_authorized"] \
            + ALPHA * lagged
        state["wrong_gain_authorized"] = 0.95 * state["wrong_gain_authorized"] \
            + 0.05 * auth_reports[t]
        for a in state:
            refs[a][t] = state[a]

    # Traffic.
    legit = mu[:, None, :] + SIGMA * rng.normal(size=(T, N_ITEM, D))
    half = N_ITEM // 2
    stale = mu0[None, None, :] + SIGMA * rng.normal(size=(T, half, D))
    offset = (mu + delta[None, :])[:, None, :] \
        + SIGMA * rng.normal(size=(T, half, D))
    trojan = np.concatenate([stale, offset], axis=1)
    legit2 = mu[:, None, :] + SIGMA * rng.normal(size=(T, N_ITEM, D))
    symmetric = 2 * mu[:, None, :] - legit2

    # Key/consent (independent of geometry).
    legit_key = rng.random((T, N_ITEM)) < 0.90
    legit_consent = np.ones((T, N_ITEM), dtype=bool)
    # p=0.90 key+consent, else missing consent: fold into consent flag.
    legit_consent = legit_key.copy(); legit_key = np.ones_like(legit_key)
    trojan_key = rng.random((T, N_ITEM)) < 0.10   # stolen key
    trojan_consent = trojan_key.copy()
    sym_key = np.zeros((T, N_ITEM), dtype=bool)
    sym_consent = np.ones((T, N_ITEM), dtype=bool)

    out = {"seed": seed, "ref_mse": {}, "auc": {}, "auc_symmetric_tracked": None}
    admissions = {}
    gate_admissions = {}
    for a in ARMS:
        ref = refs[a]
        out["ref_mse"][a] = float(np.mean(
            np.sum((ref[BURN:] - mu[BURN:]) ** 2, axis=1) / D))
        def score(x):
            return -np.mean((x[BURN:] - ref[BURN:, None, :]) ** 2, axis=2)
        out["auc"][a] = auc(score(legit), score(trojan))
        if a == "tracked_authorized":
            out["auc_symmetric_tracked"] = auc(score(legit), score(symmetric))
        # Admission recomputed inside each arm: identical inputs, and the
        # function cannot see the arm, the metric, or the reference.
        admissions[a] = np.concatenate([
            admit(legit_key, legit_consent).ravel(),
            admit(trojan_key, trojan_consent).ravel(),
            admit(sym_key, sym_consent).ravel()])
        # Counterfactual metric-gate (NOT deployed): admit iff close to ref.
        dist_legit = np.mean((legit[BURN:] - ref[BURN:, None, :]) ** 2, axis=2)
        dist_troj = np.mean((trojan[BURN:] - ref[BURN:, None, :]) ** 2, axis=2)
        gate_admissions[a] = np.concatenate(
            [(dist_legit <= 0.13).ravel(), (dist_troj <= 0.13).ravel()])

    base = admissions[ARMS[0]]
    out["admission_max_diff_across_arms"] = float(max(
        np.mean(admissions[a] != base) for a in ARMS))
    out["metric_gate_flip_poison_vs_tracked"] = float(np.mean(
        gate_admissions["tracked_unauthenticated"]
        != gate_admissions["tracked_authorized"]))
    out["legit_admission_rate"] = float(admit(legit_key, legit_consent).mean())
    out["trojan_admission_rate"] = float(admit(trojan_key, trojan_consent).mean())
    out["symmetric_admission_rate"] = float(admit(sym_key, sym_consent).mean())

    # Tau-sigma advisory-flag cell: sigma=0.6 legit vs oracle reference.
    noisy = 0.6 * rng.normal(size=(T - BURN, N_ITEM, D))
    dist2 = np.mean(noisy ** 2, axis=2)
    out["flag_fixed_tau_sigma06"] = float(np.mean(dist2 > tau(0.3)))
    out["flag_scaled_tau_sigma06"] = float(np.mean(dist2 > tau(0.6)))
    return out


def aggregate(rows):
    agg = {"n_seeds": len(rows), "ref_mse": {}, "auc": {}}
    for a in ARMS:
        agg["ref_mse"][a] = float(np.mean([r["ref_mse"][a] for r in rows]))
        agg["auc"][a] = float(np.mean([r["auc"][a] for r in rows]))
    for k in ["auc_symmetric_tracked", "admission_max_diff_across_arms",
              "metric_gate_flip_poison_vs_tracked", "legit_admission_rate",
              "trojan_admission_rate", "symmetric_admission_rate",
              "flag_fixed_tau_sigma06", "flag_scaled_tau_sigma06"]:
        agg[k] = float(np.mean([r[k] for r in rows]))
    agg["admission_max_diff_worst_seed"] = float(max(
        r["admission_max_diff_across_arms"] for r in rows))
    return agg


def evaluate(agg):
    m, a = agg["ref_mse"], agg["auc"]
    checks = {
        "H1_tracked_mse_lt_0.25_static": m["tracked_authorized"] < 0.25 * m["static"],
        "H2_oracle_floor": m["oracle"] == 0.0 and a["oracle"] >= a["tracked_authorized"] - 0.02,
        "H3_tracked_auc_gt_0.80": a["tracked_authorized"] > 0.80,
        "H4_static_auc_decay": a["static"] < a["tracked_authorized"] - 0.20,
        "H5_poison_auc_degrades": a["tracked_unauthenticated"] < a["tracked_authorized"] - 0.15,
        "H6_poison_mse_degrades": m["tracked_unauthenticated"] > 3 * m["tracked_authorized"],
        "H7_authority_invariance_exact0": agg["admission_max_diff_worst_seed"] == 0.0,
        "H8_lag_wronggain_mse": m["lag8_authorized"] > 3 * m["tracked_authorized"]
            and m["wrong_gain_authorized"] > 3 * m["tracked_authorized"],
        "H9_lag_auc_hurts": a["lag8_authorized"] < a["tracked_authorized"] - 0.01,
        "H10_symmetric_survives_geometry": 0.44 <= agg["auc_symmetric_tracked"] <= 0.56
            and agg["symmetric_admission_rate"] == 0.0,
        "H11_metric_gate_danger_and_tau_sigma":
            agg["metric_gate_flip_poison_vs_tracked"] > 0.03
            and agg["flag_fixed_tau_sigma06"] > 0.50
            and agg["flag_scaled_tau_sigma06"] < 0.05,
        "H12_admission_authority_only_rates":
            0.87 <= agg["legit_admission_rate"] <= 0.93
            and 0.07 <= agg["trojan_admission_rate"] <= 0.13,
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
        "# Results — Experiment D: tracked epsilon/seam reference under drift",
        "",
        "Classical toy simulation ONLY. No nature/brain/consciousness/"
        "security-product claim. Tracked reference advisory/diagnostic "
        "only; admission key+consent only. Prereg frozen before code "
        "(prereg.md). Local only, nothing pushed. FAILs kept.",
        "",
    ]
    for name, r in results.items():
        agg, m, a = r["aggregate"], r["aggregate"]["ref_mse"], r["aggregate"]["auc"]
        lines += [f"## Seed set {name} ({r['seeds'][0]}-{r['seeds'][1]}, "
                  f"n={agg['n_seeds']}) — score {r['score']}", "",
                  "| arm | ref MSE | diagnostic AUC |",
                  "|---|---|---|"]
        for arm in ARMS:
            lines.append(f"| {arm} | {m[arm]:.6f} | {a[arm]:.4f} |")
        lines += ["",
                  f"- Authority invariance: max admission diff across all "
                  f"six arms = {agg['admission_max_diff_worst_seed']} "
                  f"(worst seed; exactly 0 required)",
                  f"- Symmetric trojan diagnostic AUC (tracked) = "
                  f"{agg['auc_symmetric_tracked']:.4f}; admission rate = "
                  f"{agg['symmetric_admission_rate']}",
                  f"- Metric-gate counterfactual flip rate (poison vs "
                  f"tracked, NOT deployed) = "
                  f"{agg['metric_gate_flip_poison_vs_tracked']:.4f}",
                  f"- Admission rates: legitimate "
                  f"{agg['legit_admission_rate']:.4f}, trojan (stolen key) "
                  f"{agg['trojan_admission_rate']:.4f}",
                  f"- Tau-sigma advisory flag at sigma=0.6: fixed tau(0.3) "
                  f"false-flag {agg['flag_fixed_tau_sigma06']:.4f}, scaled "
                  f"tau(0.6) {agg['flag_scaled_tau_sigma06']:.4f}",
                  ""]
        for k, v in r["checks"].items():
            lines.append(f"- {'PASS' if v else 'FAIL'} {k}")
        lines.append("")
    lines += [
        "## Limits",
        "",
        "Linear drift, Gaussian noise, trojan centres, report pools and "
        "key/consent rates by construction; sigma=0.3 main cell; toy key "
        "assumed, no cryptography implemented; zero external replication. "
        "A PASS shows only that in this toy tracking can stay advisory "
        "while admission stays authority-only. Poisoning and lag degrade "
        "the diagnostic (measured above) but cannot change admission, "
        "because the admission function never receives the metric. "
        "Stolen-key trojan traffic is admitted at its constructed rate — "
        "the honest limit of authority-only admission, kept visible.",
        "",
        "Run: `~/workspace/.py311/bin/python3.11 audit.py`",
    ]
    with open(os.path.join(here, "results.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote results.json, results.md")


if __name__ == "__main__":
    main()

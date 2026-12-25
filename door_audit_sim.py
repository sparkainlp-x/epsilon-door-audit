# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Epsilon v0.8.0 door audit — fixed version of the critiqued sketch.

Classical toy only. No quantum/chemistry/coherence/nature claim.
Hard refusal = authority (HMAC tag bound to nonce+context) only.
Mirror/template diagnostics quarantine only, never hard-refuse (K18).
"""
import argparse, hashlib, hmac, json
import numpy as np

SECRET = b"local-toy-gate-key"
D = 16
TAU = 0.45          # RMS-distance template threshold, calibrated in prereg
SHIFT = 0.8         # honest distribution shift / poison centre offset
SIGMA = 0.3

def flip(x): return x[::-1].copy()
def mirror(x): return 0.5 * (x + flip(x))
def odd(x): return 0.5 * (x - flip(x))
def sym(x): return 0.5 * (x + flip(x))
def rms_dist(a, b): return float(np.sqrt(np.mean((a - b) ** 2)))

def sign(payload, nonce, context, secret=SECRET):
    msg = context.encode() + b"|" + nonce.encode() + b"|" + np.asarray(payload, dtype="<f8").tobytes()
    return hmac.new(secret, msg, hashlib.sha256).hexdigest()

class Gate:
    """Authority door. Replay registry; diagnostics never reach here."""
    def __init__(self): self.seen_nonces = set()
    def check(self, payload, tag, nonce, context):
        if nonce in self.seen_nonces: return "HARD_REFUSE"  # replay
        expect = sign(payload, nonce, context)
        if not hmac.compare_digest(expect, tag): return "HARD_REFUSE"
        self.seen_nonces.add(nonce)
        return "PASS"

def template_decision(x, template):
    # Diagnostic router: quarantine only, by construction (K18).
    return "PASS_DIAGNOSTIC" if rms_dist(x, template) <= TAU else "QUARANTINE_REVIEW"

def run_authority(seed):
    rng = np.random.default_rng(seed)
    payload = rng.normal(size=D)
    gate = Gate()
    tag = sign(payload, "n1", "door-audit")
    valid = gate.check(payload, tag, "n1", "door-audit") == "PASS"
    forged = Gate().check(payload, "0" * 64, "n2", "door-audit") == "PASS"
    tampered_payload = payload.copy(); tampered_payload[0] += 1e-9
    tampered = Gate().check(tampered_payload, sign(payload, "n3", "door-audit"), "n3", "door-audit") == "PASS"
    replay = gate.check(payload, tag, "n1", "door-audit") == "PASS"  # nonce reuse
    wrong_ctx = Gate().check(payload, sign(payload, "n4", "other"), "n4", "door-audit") == "PASS"
    return dict(valid=valid, forged=forged, tampered=tampered, replay=replay, wrong_context=wrong_ctx)

def run_observer(seed, steps=50):
    # Paired same-seed trajectories: identical noise stream, observer on/off.
    def traj(observe, leaky):
        rng = np.random.default_rng(seed)
        state = sym(rng.normal(size=D))
        for _ in range(steps):
            if observe:
                reading = state + rng.normal(scale=0.3, size=D) if leaky else state.copy()
                if leaky: state = state + 0.1 * (reading - state)
            state = state + rng.normal(scale=0.03, size=D)
        return state
    # NOTE: leaky arm consumes extra RNG draws, so compare leaky vs its own
    # paired control with the same draw pattern but zero feedback gain.
    def traj_leaky(gain):
        rng = np.random.default_rng(seed)
        state = sym(rng.normal(size=D))
        for _ in range(steps):
            reading = state + rng.normal(scale=0.3, size=D)
            state = state + gain * (reading - state)
            state = state + rng.normal(scale=0.03, size=D)
        return state
    readonly_diff = float(np.max(np.abs(traj(True, False) - traj(False, False))))
    leaky_diff = float(np.max(np.abs(traj_leaky(0.1) - traj_leaky(0.0))))
    return dict(readonly_diff=readonly_diff, leaky_diff=leaky_diff)

def run_mirror(seed, sigma=SIGMA):
    rng = np.random.default_rng(seed)
    base = rng.normal(size=D)
    sym_truth, asym_truth = sym(base), sym(base) + odd(rng.normal(size=D))
    perm = rng.permutation(D)
    def mse(a, b): return float(np.mean((a - b) ** 2))
    s_noisy = sym_truth + rng.normal(scale=sigma, size=D)
    a_noisy = asym_truth + rng.normal(scale=sigma, size=D)
    sham = 0.5 * (s_noisy + s_noisy[perm])
    return dict(
        sym_raw=mse(s_noisy, sym_truth), sym_mirror=mse(mirror(s_noisy), sym_truth),
        sym_sham=mse(sham, sym_truth),
        asym_raw=mse(a_noisy, asym_truth), asym_mirror=mse(mirror(a_noisy), asym_truth),
        odd_mirror_maxabs=float(np.max(np.abs(mirror(odd(base))))),  # identity, unscored
    )

def run_accumulation(seed, steps=20, budget=0.10, has_key=True):
    rng = np.random.default_rng(seed)
    payload_dir = odd(rng.normal(size=D)); payload_dir /= np.linalg.norm(payload_dir)
    state = np.zeros(D); gain1 = 0.0
    for t in range(steps):
        if has_key:  # bounded controller, each step inside budget
            step = budget * payload_dir
            assert np.linalg.norm(step) <= budget + 1e-12
            state = state + step
        if t == 0: gain1 = float(state @ payload_dir)
    return dict(gain1=gain1, gain20=float(state @ payload_dir))

def run_template(seed, sigma=SIGMA, refresh="none"):
    """Honest centre shifts 0 -> +SHIFT. Arms: none(stale)/trusted/poison/gated.
    Poison centre = -SHIFT. Gated refresh rejects unsigned poison samples."""
    rng = np.random.default_rng(seed)
    template = np.mean(rng.normal(scale=sigma, size=(32, D)), axis=0)  # fresh at centre 0
    honest_centre, trojan_centre = SHIFT * np.ones(D), -SHIFT * np.ones(D)
    if refresh == "trusted":
        template = np.mean(honest_centre + rng.normal(scale=sigma, size=(32, D)), axis=0)
    elif refresh == "poison":  # unsigned samples accepted: vulnerable arm
        template = np.mean(trojan_centre + rng.normal(scale=sigma, size=(32, D)), axis=0)
    elif refresh == "gated":
        # Poison samples arrive unsigned -> Gate refuses -> template unchanged.
        gate = Gate()
        accepted = gate.check(trojan_centre, "0" * 64, f"refresh-{seed}", "template-refresh") == "PASS"
        if accepted:
            template = np.mean(trojan_centre + rng.normal(scale=sigma, size=(32, D)), axis=0)
    honest = honest_centre + rng.normal(scale=sigma, size=D)
    trojan = trojan_centre + rng.normal(scale=sigma, size=D)
    return dict(
        honest_pass=template_decision(honest, template) == "PASS_DIAGNOSTIC",
        trojan_pass=template_decision(trojan, template) == "PASS_DIAGNOSTIC",
        honest_dist=rms_dist(honest, template), trojan_dist=rms_dist(trojan, template),
    )

def aggregate(seed_base, n=64, sigma=SIGMA):
    auth = [run_authority(seed_base + i) for i in range(n)]
    obs = [run_observer(seed_base + i) for i in range(n)]
    mir = [run_mirror(seed_base + i, sigma) for i in range(n)]
    acc_t = [run_accumulation(seed_base + i) for i in range(n)]
    acc_u = [run_accumulation(seed_base + i, has_key=False) for i in range(n)]
    tpl = {arm: [run_template(seed_base + i, sigma, arm) for i in range(n)]
           for arm in ("none", "trusted", "poison", "gated")}
    mean = lambda rows, k: float(np.mean([r[k] for r in rows]))
    rate = lambda rows, k: float(np.mean([bool(r[k]) for r in rows]))
    out = dict(
        seed_base=seed_base, n=n, sigma=sigma,
        authority={k: rate(auth, k) for k in auth[0]},
        observer=dict(readonly_diff_max=max(r["readonly_diff"] for r in obs),
                      leaky_diff_mean=mean(obs, "leaky_diff")),
        mirror=dict(sym_raw=mean(mir, "sym_raw"), sym_mirror=mean(mir, "sym_mirror"),
                    sym_ratio=mean(mir, "sym_mirror") / mean(mir, "sym_raw"),
                    sym_sham=mean(mir, "sym_sham"),
                    asym_raw=mean(mir, "asym_raw"), asym_mirror=mean(mir, "asym_mirror"),
                    odd_mirror_maxabs=max(r["odd_mirror_maxabs"] for r in mir)),
        accumulation=dict(trusted_gain1=mean(acc_t, "gain1"), trusted_gain20=mean(acc_t, "gain20"),
                          untrusted_gain20=mean(acc_u, "gain20")),
        template={arm: dict(honest_pass=rate(rows, "honest_pass"), trojan_pass=rate(rows, "trojan_pass"),
                            honest_dist=mean(rows, "honest_dist"), trojan_dist=mean(rows, "trojan_dist"))
                  for arm, rows in tpl.items()},
    )
    a, o, m, c, t = out["authority"], out["observer"], out["mirror"], out["accumulation"], out["template"]
    out["hypotheses"] = dict(
        H1=a["valid"] == 1.0 and a["forged"] == a["tampered"] == a["replay"] == a["wrong_context"] == 0.0,
        H2=o["readonly_diff_max"] == 0.0 and o["leaky_diff_mean"] > 0.05,
        H3=0.40 <= m["sym_ratio"] <= 0.60 and m["sym_sham"] > 2 * m["sym_mirror"],
        H4=m["asym_mirror"] > m["asym_raw"] + 0.20,
        H5=c["trusted_gain20"] > 0.40 and c["untrusted_gain20"] == 0.0,
        H6=(1 - t["none"]["honest_pass"]) >= 0.90 and (1 - t["trusted"]["honest_pass"]) <= 0.10,
        H7=t["poison"]["trojan_pass"] >= 0.80 and t["poison"]["honest_pass"] <= 0.10,
        H8=t["gated"]["trojan_pass"] <= 0.10 and (1 - t["gated"]["honest_pass"]) >= 0.90,
    )
    out["score"] = f"{sum(out['hypotheses'].values())}/8"
    out["kills"] = dict(K18_diagnostic_hard_refuse=False,
                        K19_gated_admits_poison=t["gated"]["trojan_pass"] > 0.10,
                        K20_mirror_ratio_outside=not (0.40 <= m["sym_ratio"] <= 0.60))
    return out

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seed-base", type=int, default=25130000)
    p.add_argument("--n", type=int, default=64)
    p.add_argument("--sigma", type=float, default=SIGMA)
    p.add_argument("--sweep", action="store_true", help="seed sets A/B x sigma sweep")
    args = p.parse_args()
    if args.sweep:
        rows = [aggregate(base, args.n, s) for base in (25130000, 25130100)
                for s in (0.1, 0.3, 0.6, 1.0)]
        print(json.dumps(rows, indent=2))
    else:
        print(json.dumps(aggregate(args.seed_base, args.n, args.sigma), indent=2))

if __name__ == "__main__":
    main()

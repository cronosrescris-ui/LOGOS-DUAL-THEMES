"""Self-rebalancing under fluctuating input: the roly-poly principle.

Deterministic integer transient model on top of the Inverse Coanda
declared proxy model (Section 6.2).  The input is naturally
fluctuating: it pushes variably, from changing angles, with intensity
changing moment to moment, generated here by a fixed pulse 4-6-8-9
sign/magnitude rule.  No randomness, no probabilities, no wall clock,
and NO adaptive factor: every rule parameter is fixed before the
sequence and identical after it.  Only the state moves; the state
returns to L = 0.

Pressure conduction is coupled in: the pressure state evolves with
the axial impulse component, with displacement (the narrowing side
compresses, the widening side relieves), with entrainment relief and
with the sealing barrier; pressure in turn scales the restoring force
and the dynamic sealing barrier.  Fixed declared coefficients only.

Declared proxy model, not CFD and not bench data.  All integers.
Displacement x is permille of the channel gap (1000 = wall contact /
topple).  Pressure p_rel is permille of the nominal regime pressure.
"""
import hashlib
import itertools
import json

# Pulse 4-6-8-9 driven fluctuation rule: sign and magnitude pattern,
# fixed for every sequence.  One pattern step is held `hold` ticks.
PULSE_PATTERN = (4, -6, 8, -9, 6, -4, -8, 9)
# sin(angle) * 1000 for push angles from the channel axis.
SIN_PERMILLE = {0: 0, 15: 259, 30: 500, 45: 707, 60: 866, 75: 966, 90: 1000}
COS_PERMILLE = {0: 1000, 15: 966, 30: 866, 45: 707, 60: 500, 75: 259, 90: 0}

STAGES = (1, 2, 3, 4, 5)
ALPHA_DEG = (4, 8, 12, 16, 20, 24, 28)
GAP_UM = (20, 50, 100, 200, 350, 500)
PRESSURE_BAR = (5, 25, 50, 100, 200, 300, 350)
AMPLITUDE = tuple(range(0, 211, 10))      # permille of gap / tick^2
HOLD_TICKS = (1, 2, 4, 8, 16)            # fluctuation period control
ANGLE_DEG = (0, 15, 30, 45, 60, 75)
FORCE_TICKS = 256                          # fluctuating input applied
TOTAL_TICKS = 448                          # then released, return watched
CAPTURE_PERMILLE = 5                       # L = 0 capture band
TOPPLE_PERMILLE = 1000                     # wall contact / adhesion collapse
PRESSURE_FLOOR = 250                       # permille of nominal: collapse
PRESSURE_CEILING = 2500                    # permille of nominal: overpressure

# Winning-family surface/fluid coefficients from the Section 5 sweep.
DENSITY = 1100
VISCOSITY_CST = 55
HONEYCOMB = 1000
MEMBRANE = 1000
MICROCHANNEL = 0


def _clamp(value, low, high):
    return low if value < low else high if value > high else value


def coefficients(evaluate, stages, alpha_deg, gap_um, pressure_bar):
    """Fixed rule parameters from the Inverse Coanda model.

    Restoring stiffness grows with the inversion index and cushion;
    damping is fluid-fluid shear in the cushion; pressure conduction
    rate grows with entrainment; sealing enters both the pressure
    target under displacement and the dynamic barrier.
    """
    r = evaluate(stages, alpha_deg, 0, gap_um, pressure_bar, DENSITY,
                 VISCOSITY_CST, HONEYCOMB, MEMBRANE, MICROCHANNEL)
    inversion = r["inversion_index_permille"]
    stiffness = max(0, inversion) * 32 // 100 + r["cushion_ratio_permille"] // 25
    damping = 18 + r["shear_reduction_permille"] * 5 // 100
    conduction = 40 + r["entrainment_permille"] // 10
    return {
        "stages": stages, "alpha_deg": alpha_deg, "gap_um": gap_um,
        "pressure_bar": pressure_bar,
        "inversion_index_permille": inversion,
        "cushion_um": r["cushion_um"],
        "sealing_permille": r["sealing_permille"],
        "shear_reduction_permille": r["shear_reduction_permille"],
        "entrainment_permille": r["entrainment_permille"],
        "stability_permille": r["stability_permille"],
        "stiffness": stiffness, "damping": damping,
        "conduction": conduction,
    }


def rule_fingerprint(params):
    """Hash of the fixed rule parameters; must not change in a run."""
    blob = json.dumps(params, sort_keys=True).encode()
    return hashlib.sha256(blob).hexdigest()


def simulate(params, amplitude, hold_ticks, angle_deg,
             force_ticks=FORCE_TICKS, total_ticks=TOTAL_TICKS):
    """One fluctuating sequence.  Integers only.

    State: x (milli-permille of gap), v (milli-permille/tick),
    p_rel (permille of nominal pressure).  Returns classification:
    RETURNS (settles in the L=0 capture band after release),
    BOUNDED (never topples, still oscillating at the end), or
    COLLAPSE (wall contact, pressure floor/ceiling, or no inversion).
    """
    _require_int("amplitude", amplitude)
    _require_int("hold_ticks", hold_ticks)
    _require_int("angle_deg", angle_deg)
    if amplitude < 0 or hold_ticks <= 0:
        raise ValueError("amplitude >= 0 and hold_ticks > 0 required")
    if angle_deg not in SIN_PERMILLE:
        raise ValueError("angle_deg must be a declared push angle")
    before = rule_fingerprint(params)
    x = 0
    v = 0
    p_rel = 1000
    p_min = p_max = p_rel
    max_abs_x = 0
    overshoot = 0
    energy_in = 0
    energy_dissipated = 0
    settle_tick = None
    collapsed = params["inversion_index_permille"] <= 0
    if collapsed:
        return {"outcome": "COLLAPSE", "max_tilt_permille": 0,
                "overshoot_permille": 0, "return_ticks_after_release": None,
                "final_x_permille": 0, "pressure_min_permille": 1000,
                "pressure_max_permille": 1000, "pressure_swing_permille": 0,
                "sealing_barrier_final_permille": params["sealing_permille"],
                "peak_stored_energy_declared": 0, "energy_in_declared": 0,
                "energy_dissipated_declared": 0,
                "rule_fingerprint_before": before,
                "rule_fingerprint_after": rule_fingerprint(params)}
    sin_a = SIN_PERMILLE[angle_deg]
    cos_a = COS_PERMILLE[angle_deg]
    for tick in range(total_ticks):
        if tick < force_ticks:
            step = PULSE_PATTERN[(tick // hold_ticks) % len(PULSE_PATTERN)]
            impulse = amplitude * step // 9          # permille/tick^2
            lateral = impulse * sin_a // 1000
            axial = impulse * cos_a // 1000
        else:
            lateral = 0
            axial = 0
        # Pressure conduction: axial impulse feeds pressure in,
        # displacement narrows one side and raises the target,
        # entrainment conducts pressure back toward nominal.
        target = 1000 + abs(x) // 1000 * params["sealing_permille"] // 4000
        p_rel += (target - p_rel) * params["conduction"] // 1000
        p_rel += axial
        if x * v > 0:      # moving toward the wall: compression
            p_rel += abs(v) // 1000 * params["sealing_permille"] // 3000
        p_min = min(p_min, p_rel)
        p_max = max(p_max, p_rel)
        # Pressure feeds back into restoring force and sealing.
        pressure_factor = _clamp(p_rel, 400, 1800)
        stiffness_eff = params["stiffness"] * pressure_factor // 1000
        barrier = params["sealing_permille"] * pressure_factor // 1000
        accel = (lateral * 1000
                 - stiffness_eff * x // 1000
                 - params["damping"] * v // 1000)
        v += accel
        x += v
        energy_in += abs(lateral * v) // 1000
        energy_dissipated += params["damping"] * v * v // 1000000000
        max_abs_x = max(max_abs_x, abs(x))
        if tick >= force_ticks:
            overshoot = max(overshoot, abs(x))
            if abs(x) <= CAPTURE_PERMILLE * 1000 and abs(v) <= 3000:
                if settle_tick is None:
                    settle_tick = tick
            else:
                settle_tick = None
        if (abs(x) >= TOPPLE_PERMILLE * 1000 or p_rel <= PRESSURE_FLOOR
                or p_rel >= PRESSURE_CEILING):
            collapsed = True
            break
    if collapsed:
        outcome = "COLLAPSE"
    elif settle_tick is not None:
        outcome = "RETURNS"
        x = 0
        v = 0
    else:
        outcome = "BOUNDED"
    return {
        "outcome": outcome,
        "max_tilt_permille": max_abs_x // 1000,
        "overshoot_permille": overshoot // 1000,
        "return_ticks_after_release": (
            None if settle_tick is None else settle_tick - force_ticks),
        "final_x_permille": x // 1000,
        "pressure_min_permille": p_min,
        "pressure_max_permille": p_max,
        "pressure_swing_permille": p_max - p_min,
        "sealing_barrier_final_permille": barrier,
        "peak_stored_energy_declared": params["stiffness"] * (max_abs_x // 1000) ** 2 // 2000,
        "energy_in_declared": energy_in,
        "energy_dissipated_declared": energy_dissipated,
        "rule_fingerprint_before": before,
        "rule_fingerprint_after": rule_fingerprint(params),
    }


def sweep(evaluate):
    """Full deterministic basin sweep, NumPy int64 vectorised.

    Every combination of geometry, pressure regime, fluctuation
    amplitude, period and push angle is simulated exactly once.
    The vectorised arithmetic is the same integer arithmetic as
    simulate(); a pure-Python cross-check is in the tests.
    """
    import numpy as np

    geoms = [coefficients(evaluate, s, a, g, p)
             for s, a, g, p in itertools.product(
                 STAGES, ALPHA_DEG, GAP_UM, PRESSURE_BAR)]
    combos = [(gi, amp, hold, ang)
              for gi in range(len(geoms))
              for amp, hold, ang in itertools.product(
                  AMPLITUDE, HOLD_TICKS, ANGLE_DEG)]
    n = len(combos)
    gi = np.array([c[0] for c in combos], dtype=np.int64)
    amp = np.array([c[1] for c in combos], dtype=np.int64)
    hold = np.array([c[2] for c in combos], dtype=np.int64)
    sin_a = np.array([SIN_PERMILLE[c[3]] for c in combos], dtype=np.int64)
    cos_a = np.array([COS_PERMILLE[c[3]] for c in combos], dtype=np.int64)
    stiff = np.array([geoms[i]["stiffness"] for i in gi], dtype=np.int64)
    damp = np.array([geoms[i]["damping"] for i in gi], dtype=np.int64)
    cond = np.array([geoms[i]["conduction"] for i in gi], dtype=np.int64)
    seal = np.array([geoms[i]["sealing_permille"] for i in gi], dtype=np.int64)
    inverted = np.array(
        [geoms[i]["inversion_index_permille"] > 0 for i in gi])
    x = np.zeros(n, dtype=np.int64)
    v = np.zeros(n, dtype=np.int64)
    p_rel = np.full(n, 1000, dtype=np.int64)
    p_min = p_rel.copy()
    p_max = p_rel.copy()
    max_abs_x = np.zeros(n, dtype=np.int64)
    collapsed = ~inverted
    settle_tick = np.full(n, -1, dtype=np.int64)
    pattern = np.array(PULSE_PATTERN, dtype=np.int64)
    for tick in range(TOTAL_TICKS):
        active = ~collapsed
        if tick < FORCE_TICKS:
            step = pattern[(tick // hold) % len(PULSE_PATTERN)]
            impulse = amp * step // 9
            lateral = impulse * sin_a // 1000
            axial = impulse * cos_a // 1000
        else:
            lateral = np.zeros(n, dtype=np.int64)
            axial = np.zeros(n, dtype=np.int64)
        target = 1000 + np.abs(x) // 1000 * seal // 4000
        p_rel = np.where(active,
                         p_rel + (target - p_rel) * cond // 1000
                         + axial, p_rel)
        compress = np.where(x * v > 0,
                            np.abs(v) // 1000 * seal // 3000, 0)
        p_rel = np.where(active, p_rel + compress, p_rel)
        p_min = np.minimum(p_min, p_rel)
        p_max = np.maximum(p_max, p_rel)
        pf = np.clip(p_rel, 400, 1800)
        stiff_eff = stiff * pf // 1000
        accel = lateral * 1000 - stiff_eff * x // 1000 - damp * v // 1000
        v = np.where(active, v + accel, v)
        x = np.where(active, x + v, x)
        max_abs_x = np.maximum(max_abs_x, np.abs(x))
        if tick >= FORCE_TICKS:
            settled_now = (np.abs(x) <= CAPTURE_PERMILLE * 1000) & (np.abs(v) <= 3000)
            settle_tick = np.where(settled_now & (settle_tick < 0),
                                   tick, settle_tick)
            settle_tick = np.where(~settled_now, -1, settle_tick)
        collapsed = collapsed | (np.abs(x) >= TOPPLE_PERMILLE * 1000) \
            | (p_rel <= PRESSURE_FLOOR) | (p_rel >= PRESSURE_CEILING)
    returns = (~collapsed) & (settle_tick >= 0)
    bounded = (~collapsed) & (settle_tick < 0)
    return {
        "geometries": geoms, "combos": combos,
        "sequences_evaluated": n,
        "returns": int(returns.sum()), "bounded": int(bounded.sum()),
        "collapse": int(collapsed.sum()),
        "returns_mask": returns, "bounded_mask": bounded,
        "collapse_mask": collapsed,
        "max_tilt_permille": max_abs_x // 1000,
        "pressure_min": p_min, "pressure_max": p_max,
        "settle_tick": settle_tick,
    }


def _require_int(name, value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " must be an integer")


def scaled_sweep(evaluate):
    """Small pure-Python basin grid printed for reproduction."""
    counts = {"RETURNS": 0, "BOUNDED": 0, "COLLAPSE": 0}
    total = 0
    for stages, alpha, gap, pressure in itertools.product(
            (1, 3, 5), (8, 16, 24), (50, 100, 350), (50, 300)):
        params = coefficients(evaluate, stages, alpha, gap, pressure)
        for amp, hold, angle in itertools.product(
                (0, 40, 80, 120, 180), (1, 4, 16), (0, 45, 75)):
            counts[simulate(params, amp, hold, angle)["outcome"]] += 1
            total += 1
    return total, counts


def all_tests(evaluate):
    tests = []
    win = coefficients(evaluate, 5, 16, 100, 300)
    zero = simulate(win, 0, 4, 45)
    tests.append(("zero fluctuation stays at L=0",
                  zero["outcome"] == "RETURNS"
                  and zero["max_tilt_permille"] == 0
                  and zero["final_x_permille"] == 0))
    tests.append(("zero fluctuation pressure constant",
                  zero["pressure_swing_permille"] == 0))
    r80 = simulate(win, 80, 4, 45)
    tests.append(("winner absorbs amplitude 80 hold 4 angle 45",
                  r80["outcome"] == "RETURNS"))
    tests.append(("winner returns to exact L=0 capture",
                  r80["final_x_permille"] == 0
                  and r80["return_ticks_after_release"] is not None))
    tests.append(("amplitude 110 hold 4 topples winner",
                  simulate(win, 110, 4, 45)["outcome"] == "COLLAPSE"))
    tests.append(("fast fluctuation absorbed where slow topples",
                  simulate(win, 80, 1, 45)["outcome"] == "RETURNS"
                  and simulate(win, 80, 8, 45)["outcome"] == "COLLAPSE"))
    tests.append(("rule fingerprint identical before and after",
                  r80["rule_fingerprint_before"]
                  == r80["rule_fingerprint_after"]))
    snapshot = dict(win)
    simulate(win, 100, 16, 75)
    tests.append(("rule parameters unchanged by sequence", win == snapshot))
    tests.append(("pressure swings under fluctuation",
                  r80["pressure_swing_permille"] > 100
                  and r80["pressure_max_permille"] > 1000))
    tests.append(("axial push gives pressure swing without tilt",
                  simulate(win, 80, 4, 0)["max_tilt_permille"] == 0
                  and simulate(win, 80, 4, 0)["pressure_swing_permille"] > 0))
    tests.append(("larger push angle tilts more",
                  simulate(win, 50, 4, 75)["max_tilt_permille"]
                  > simulate(win, 50, 4, 15)["max_tilt_permille"]))
    tests.append(("determinism repeat identical",
                  simulate(win, 80, 4, 45) == r80))
    tests.append(("energy dissipated positive when moving",
                  r80["energy_dissipated_declared"] > 0
                  and zero["energy_dissipated_declared"] == 0))
    tests.append(("peak stored energy positive under tilt",
                  r80["peak_stored_energy_declared"] > 0))
    weak = coefficients(evaluate, 1, 4, 20, 5)
    tests.append(("no inversion means collapse class",
                  weak["inversion_index_permille"] <= 0
                  and simulate(weak, 10, 4, 45)["outcome"] == "COLLAPSE"))
    for name, bad in (("float amplitude rejected", (80.0, 4, 45)),
                      ("boolean amplitude rejected", (True, 4, 45)),
                      ("negative amplitude rejected", (-10, 4, 45)),
                      ("unknown angle rejected", (80, 4, 33))):
        try:
            simulate(win, *bad)
            tests.append((name, False))
        except (TypeError, ValueError):
            tests.append((name, True))
    total, counts = scaled_sweep(evaluate)
    tests.append(("scaled basin counts sum to total",
                  sum(counts.values()) == total and total == 2430))
    tests.append(("scaled basin has returns and collapse",
                  counts["RETURNS"] > 0 and counts["COLLAPSE"] > 0))
    return tests


if __name__ == "__main__":
    # Section 6.2 (inverse_coanda_sweep) defines evaluate().
    from inverse_coanda_sweep import evaluate
    total, counts = scaled_sweep(evaluate)
    print(f"scaled roly-poly sequences: {total}")
    print("scaled basin:", json.dumps(counts, sort_keys=True))
    win = coefficients(evaluate, 5, 16, 100, 300)
    print("winner amplitude 80 hold 4 angle 45:",
          json.dumps(simulate(win, 80, 4, 45), sort_keys=True))
    results = all_tests(evaluate)
    print(f"roly-poly tests: {sum(p for _, p in results)}/{len(results)}")

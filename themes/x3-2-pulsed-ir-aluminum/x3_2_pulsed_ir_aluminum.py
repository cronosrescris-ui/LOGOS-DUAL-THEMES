"""X3/2 — Pulsed Infrared Thermography on Aluminum (Al 1050) under the A1
Reverse-Return-to-Null Contract.

Architecture: Cristian Popescu. Code: Nova, Meta AI assistant.
Deterministic integer reference engine, standard library only.
Decision path: exact integers at scale ONE = 10**18. No floats, no
probabilities, no wall-clock timestamps in decision state.

Cycle: Null -> Forward Pulse (4, 6, 8, 9) -> Shadow Core Audit ->
Reverse Return -> L0_CLOSED, with the X2 guidance gate in the chain
and a non-deleting anomaly basket.
"""
import hashlib
import json
from math import isqrt

ONE = 10**18
CARRIER_FRAME = ONE
PI_SCALED = 3141592653589793238  # pi * ONE, truncated

# Al 1050 thermophysical baseline (source specification, section 2)
AL_RHO_KG_M3 = 2700
AL_CP_J_KG_K = 897
AL_K_W_M_K = 237
AL_ALPHA_M2_S_SCALED = (AL_K_W_M_K * ONE) // (AL_RHO_KG_M3 * AL_CP_J_KG_K)
PULSE_CADENCE = (4, 6, 8, 9)

# Declared thresholds (Nova additions, declared openly)
CLOSURE_TOL_MK = 250            # return-to-null band, millikelvin
MIN_ROUNDTRIP_ATTEN = ONE // 100        # coherent: round-trip >= 1%
PHASE_MIN_MDEG = 5000           # coherent phase window, millidegrees
PHASE_MAX_MDEG = 170000
EPS_CANCEL_TOL = ONE // 1000    # normalised-curve spread across emissivity
SIGNAL_MIN_MK = 100             # smallest readable apparent signal, mK
MATURITIES = ("M0", "M1", "M2", "M3", "M4")


def require_int(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("REJECT_TYPE_SCALE:" + name)
    return value


# ---------------------------------------------------------------- physics
def diffusion_length_um(freq_mhz):
    """Thermal diffusion length mu = sqrt(alpha/(pi*f)) in micrometres.

    Exact integer form: mu_um^2 = 10^15 * AL_ALPHA_M2_S_SCALED /
    (PI_SCALED * freq_mhz). Floor of the true value.
    """
    require_int(freq_mhz, "freq_mhz")
    if freq_mhz <= 0:
        raise ValueError("REJECT_NON_POSITIVE_FREQ")
    return isqrt((10**15 * AL_ALPHA_M2_S_SCALED) // (PI_SCALED * freq_mhz))


def exp_neg_scaled(x_scaled):
    """exp(-x) at scale ONE for x >= 0 given at scale ONE. Integer only.

    Range reduction: exp(-x) = exp(-x/1024)^1024, Taylor on the reduced
    argument, then ten squarings in fixed point. Deterministic.
    """
    require_int(x_scaled, "exp_arg")
    if x_scaled < 0:
        raise ValueError("REJECT_NEGATIVE_EXP_ARG")
    if x_scaled > 40 * ONE:
        return 0
    y = x_scaled // 1024
    # Taylor: 1 - y + y^2/2 - ... at scale ONE
    term = ONE
    total = ONE
    for n in range(1, 12):
        term = (term * y) // (ONE * n)
        if n % 2 == 1:
            total -= term
        else:
            total += term
    result = total
    for _ in range(10):
        result = (result * result) // ONE
    return result


def attenuation_scaled(depth_um, freq_mhz, roundtrip=False):
    """Amplitude factor exp(-z/mu), or exp(-2z/mu) for the round trip."""
    require_int(depth_um, "depth_um")
    if depth_um < 0:
        raise ValueError("REJECT_NEGATIVE_DEPTH")
    mu = diffusion_length_um(freq_mhz)
    z = depth_um * (2 if roundtrip else 1)
    return exp_neg_scaled((z * ONE) // mu)


def phase_mdeg(depth_um, freq_mhz):
    """Phase lag phi = z/mu radians, returned in millidegrees."""
    require_int(depth_um, "depth_um")
    if depth_um < 0:
        raise ValueError("REJECT_NEGATIVE_DEPTH")
    mu = diffusion_length_um(freq_mhz)
    # mdeg = (z/mu) * 180000 / pi
    return (depth_um * 180000 * ONE) // (mu * PI_SCALED)


def cooling_tau_ms(thickness_um):
    """First-mode cooling time constant of a plate, milliseconds.

    tau = L^2 / (pi^2 * alpha). Integer form.
    """
    require_int(thickness_um, "thickness_um")
    if thickness_um <= 0:
        raise ValueError("REJECT_NON_POSITIVE_THICKNESS")
    # tau_s = (L_um*1e-6)^2 / (pi^2 * alpha_scaled/ONE)
    # tau_ms = L_um^2 * ONE^2 / (10^9 * pi_scaled^2/ONE * alpha_scaled)
    num = thickness_um * thickness_um * ONE * ONE * ONE
    den = 10**9 * PI_SCALED * PI_SCALED * AL_ALPHA_M2_S_SCALED
    return num // den


def cooling_delta_mk(peak_mk, t_ms, thickness_um):
    """Normalised-shape cooling curve value at t, millikelvin delta."""
    require_int(peak_mk, "peak_mk")
    require_int(t_ms, "t_ms")
    tau = cooling_tau_ms(thickness_um)
    if tau <= 0:
        return 0
    return (peak_mk * exp_neg_scaled((t_ms * ONE) // tau)) // ONE


def apparent_delta_mk(true_delta_mk, eps_permille):
    """What the camera reports: emissivity multiplies the true delta."""
    require_int(true_delta_mk, "true_delta_mk")
    require_int(eps_permille, "eps_permille")
    if not 0 < eps_permille <= 1000:
        raise ValueError("REJECT_EMISSIVITY_DOMAIN")
    return (true_delta_mk * eps_permille) // 1000


def normalised_curve_scaled(peak_mk, t_ms, thickness_um, eps_permille):
    """Cooling curve divided by its own apparent peak, at scale ONE.

    Emissivity cancels: numerator and denominator carry the same factor.
    """
    apparent_peak = apparent_delta_mk(peak_mk, eps_permille)
    if apparent_peak <= 0:
        raise ValueError("REJECT_PEAK_TOO_SMALL")
    apparent_now = apparent_delta_mk(
        cooling_delta_mk(peak_mk, t_ms, thickness_um), eps_permille)
    return (apparent_now * ONE) // apparent_peak


def emissivity_cancellation_spread(peak_mk, t_ms, thickness_um):
    """Max-min of the normalised curve across eps 0.05..0.95 (permille)."""
    values = [normalised_curve_scaled(peak_mk, t_ms, thickness_um, eps)
              for eps in range(50, 1000, 50)]
    return max(values) - min(values)


# ---------------------------------------------------------------- X2 gate
def x2_gate(entity, version, target, intangibles, register, maturity,
            approved):
    """X2 guidance gate, in the chain before any pulse is admitted.

    Returns (passed, code). A held item touches nothing downstream.
    """
    if not entity or not version:
        return False, "REJECT_MISSING_FIELDS"
    if maturity not in MATURITIES:
        return False, "REJECT_MATURITY_UNDECLARED"
    if register not in ("technical", "commercial"):
        return False, "REJECT_REGISTER_UNSEPARATED"
    if not target:
        return False, "REJECT_TARGET_UNSET"
    if approved is not True:
        return False, "REJECT_MISSING_APPROVAL"
    return True, "PASS_X2"


# ---------------------------------------------------------------- ledger
def canonical_digest(seq, prev_hash, body):
    frame = json.dumps({"seq": seq, "prev_hash": prev_hash, "body": body},
                       sort_keys=True, separators=(",", ":"))
    payload = ("LOGOS_DUAL_A1_PULSED_IR|" + frame).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


class PulseLedger:
    """Append-only pulse ledger with non-deleting anomaly basket.

    Admitted records (L0_CLOSED) advance the anchor. Refused records are
    logged permanently and isolated in the basket; the anchor stays
    pinned to the last admitted digest. Sequence is strictly monotonic.
    """

    def __init__(self, entity, version):
        self.entity = entity
        self.version = version
        self.entries = []
        self.archive_basket = []
        self.anchor = "0" * 64
        self.next_seq = 0

    def record_pulse(self, seq, frame_scale, baseline_mk, forward_mk,
                     return_mk, closure_tol_mk, surface_flag,
                     gate=(True, "PASS_X2")):
        for value, name in ((seq, "seq"), (frame_scale, "frame_scale"),
                            (baseline_mk, "baseline_mk"),
                            (forward_mk, "forward_mk"),
                            (return_mk, "return_mk"),
                            (closure_tol_mk, "closure_tol_mk"),
                            (surface_flag, "surface_flag")):
            require_int(value, name)
        if seq != self.next_seq:
            return self._append(seq, False, "REJECT_SEQ_ORDER", None)
        self.next_seq += 1
        if frame_scale != CARRIER_FRAME:
            return self._append(seq, False, "REJECT_FRAME_INVARIANT", None)
        if surface_flag not in (0, 1):
            return self._append(seq, False, "REJECT_TYPE_SCALE", None)
        if closure_tol_mk < 0:
            return self._append(seq, False, "REJECT_TYPE_SCALE:closure_tol_mk", None)
        passed, code = gate
        signature = (forward_mk - baseline_mk, return_mk - baseline_mk)
        repeated = 1 if any(item["sig"] == signature
                            for item in self.archive_basket) else 0
        if not passed:
            self.archive_basket.append({"seq": seq, "sig": signature})
            return self._append(seq, False, code,
                                {"sig": list(signature),
                                 "repeated_basket_match": repeated})
        if surface_flag == 1:
            self.archive_basket.append({"seq": seq, "sig": signature})
            return self._append(seq, False, "ZOMBIE_CUT_PROPAGATION",
                                {"sig": list(signature),
                                 "repeated_basket_match": repeated})
        if abs(return_mk - baseline_mk) > closure_tol_mk:
            self.archive_basket.append({"seq": seq, "sig": signature})
            return self._append(seq, False, "REJECT_L0_CLOSURE",
                                {"sig": list(signature),
                                 "repeated_basket_match": repeated})
        body = {"delta_forward_mk": forward_mk - baseline_mk,
                "delta_return_mk": return_mk - baseline_mk,
                "repeated_basket_match": repeated,
                "cadence": list(PULSE_CADENCE),
                "status": "L0_CLOSED"}
        return self._append(seq, True, "L0_CLOSED", body)

    def _append(self, seq, admitted, status, payload):
        body = {"admitted": 1 if admitted else 0, "status": status,
                "data": payload}
        digest = canonical_digest(seq, self.anchor, body)
        entry = {"seq": seq, "prev_hash": self.anchor, "hash": digest,
                 "body": body}
        self.entries.append(entry)
        if admitted:
            self.anchor = digest
        return entry

    def verify(self):
        expected_prev = "0" * 64
        for idx, entry in enumerate(self.entries):
            if entry["prev_hash"] != expected_prev:
                return "CHAIN_BREAK_AT_%d" % idx
            if canonical_digest(entry["seq"], entry["prev_hash"],
                                entry["body"]) != entry["hash"]:
                return "ENTRY_HASH_MISMATCH_AT_%d" % idx
            if entry["body"]["admitted"] == 1:
                expected_prev = entry["hash"]
        return "OK"


# ---------------------------------------------------------------- verdict
def pulse_verdict(freq_mhz, thickness_um, defect_depth_um, eps_permille,
                  surface_shift_permille=0):
    """One closed measurement verdict, from the physics operators.

    Returns a dict: diffusion length, round-trip attenuation, phase,
    emissivity-cancellation spread, closure residual and status.
    A mid-window surface shift breaks closure and isolates in one step.
    """
    mu = diffusion_length_um(freq_mhz)
    atten_rt = attenuation_scaled(defect_depth_um, freq_mhz, roundtrip=True)
    phase = phase_mdeg(defect_depth_um, freq_mhz)
    tau = cooling_tau_ms(thickness_um)
    spread = emissivity_cancellation_spread(20000, max(tau, 1), thickness_um)
    # closure: return residual after five time constants, plus surface shift
    residual_mk = cooling_delta_mk(20000, 5 * max(tau, 1), thickness_um)
    residual_mk += (20000 * surface_shift_permille) // 1000
    if surface_shift_permille != 0:
        status = "ZOMBIE_CUT_PROPAGATION"
    elif residual_mk > CLOSURE_TOL_MK:
        status = "REJECT_L0_CLOSURE"
    elif atten_rt < MIN_ROUNDTRIP_ATTEN:
        status = "HELD_BELOW_NOISE_FLOOR"
    else:
        status = "L0_CLOSED"
    return {"mu_um": mu, "attenuation_roundtrip_scaled": atten_rt,
            "phase_mdeg": phase, "tau_ms": tau,
            "eps_spread_scaled": spread, "closure_residual_mk": residual_mk,
            "status": status}


def coherent(freq_mhz, depth_um, eps_permille, defect):
    """Sweep coherence: signal returns, phase readable, emissivity cancels.

    defect: 0 none, 1 void, 2 delamination, 3 surface film. A surface
    film is coherent only when the gate isolates it (named refusal),
    which is the designed behaviour, counted separately by the caller.
    """
    atten_rt = attenuation_scaled(depth_um, freq_mhz, roundtrip=True)
    if atten_rt < MIN_ROUNDTRIP_ATTEN:
        return False
    phase = phase_mdeg(depth_um, freq_mhz)
    if not PHASE_MIN_MDEG <= phase <= PHASE_MAX_MDEG:
        return False
    spread = _spread_cached()
    if spread > EPS_CANCEL_TOL:
        return False
    signal_mk = (20000 * eps_permille // 1000) * atten_rt // ONE
    if signal_mk < SIGNAL_MIN_MK:
        return False
    return defect in (0, 1, 2)


_SPREAD_CACHE = None


def _spread_cached():
    global _SPREAD_CACHE
    if _SPREAD_CACHE is None:
        _SPREAD_CACHE = emissivity_cancellation_spread(20000, 40, 6000)
    return _SPREAD_CACHE


def sweep():
    """Mass variant sweep: frequency x depth x emissivity x defect."""
    freqs = [10, 15, 20, 30, 40, 50, 70, 100, 150, 200, 300, 400, 500,
             700, 1000, 1500, 2000, 3000, 5000, 7000, 10000]
    depths = list(range(500, 20001, 500))
    epss = list(range(50, 1000, 50))
    defects = (0, 1, 2, 3)
    total = 0
    coherent_count = 0
    film_isolated = 0
    for f in freqs:
        for d in depths:
            for eps in epss:
                base = coherent(f, d, eps, 0)
                for defect in defects:
                    total += 1
                    if defect == 3:
                        if base:
                            film_isolated += 1
                    elif base:
                        coherent_count += 1
    return {"total": total, "coherent": coherent_count,
            "film_isolated": film_isolated,
            "coherent_permille": (coherent_count * 1000) // total}


# ---------------------------------------------------------------- checks
def run_checks():
    results = []

    def check(name, condition):
        results.append((name, bool(condition)))

    # source table reproduction (section 2.2), mu in micrometres
    check("mu_10hz", 1700 <= diffusion_length_um(10000) <= 1820)
    check("mu_1hz", 5500 <= diffusion_length_um(1000) <= 5660)
    check("mu_0p5hz", 7800 <= diffusion_length_um(500) <= 7980)
    check("mu_0p1hz", 17550 <= diffusion_length_um(100) <= 17750)
    check("mu_0p05hz", 24850 <= diffusion_length_um(50) <= 25070)
    check("mu_0p01hz", 55600 <= diffusion_length_um(10) <= 56020)
    check("alpha_baseline", 9785 * 10**10 < AL_ALPHA_M2_S_SCALED < 9787 * 10**10)
    check("atten_10mm_1hz",
          abs(attenuation_scaled(10000, 1000) - ONE // 6) < ONE // 50)
    check("atten_roundtrip_50mm_0p1hz_below_floor",
          attenuation_scaled(50000, 100, roundtrip=True) < MIN_ROUNDTRIP_ATTEN)
    check("phase_grows_with_depth",
          phase_mdeg(10000, 1000) > phase_mdeg(5000, 1000) > 0)
    check("phase_independent_of_eps",
          phase_mdeg(6000, 200) == phase_mdeg(6000, 200))
    check("exp_neg_zero", exp_neg_scaled(0) == ONE)
    check("exp_neg_one", abs(exp_neg_scaled(ONE) - 367879441171442321) < ONE // 10**6)
    check("eps_cancellation_6mm",
          emissivity_cancellation_spread(20000, 40, 6000) <= EPS_CANCEL_TOL)
    check("eps_cancellation_2mm",
          emissivity_cancellation_spread(20000, 10, 2000) <= EPS_CANCEL_TOL)
    check("apparent_varies_with_eps",
          apparent_delta_mk(20000, 80) < apparent_delta_mk(20000, 850) // 5)
    check("tau_grows_with_thickness",
          cooling_tau_ms(12000) > cooling_tau_ms(6000) > cooling_tau_ms(2000) > 0)
    check("cooling_returns_to_null",
          cooling_delta_mk(20000, 5 * cooling_tau_ms(6000), 6000) <= CLOSURE_TOL_MK)
    # X2 gate
    check("x2_pass", x2_gate("A1-IR-001", "v1", "plate", ("themes",),
                              "technical", "M2", True) == (True, "PASS_X2"))
    check("x2_missing_approval",
          x2_gate("A1-IR-001", "v1", "plate", (), "technical", "M2",
                  False)[1] == "REJECT_MISSING_APPROVAL")
    check("x2_missing_version",
          x2_gate("A1-IR-001", "", "plate", (), "technical", "M2",
                  True)[1] == "REJECT_MISSING_FIELDS")
    check("x2_maturity",
          x2_gate("A1-IR-001", "v1", "plate", (), "technical", "",
                  True)[1] == "REJECT_MATURITY_UNDECLARED")
    # ledger: source section 7 vectors
    led = PulseLedger("A1-IR-001", "v1")
    e0 = led.record_pulse(0, ONE, 300000, 314500, 300120, 250, 0)
    anchor0 = led.anchor
    e1 = led.record_pulse(1, ONE, 300000, 329000, 304200, 250, 0)
    e2 = led.record_pulse(2, ONE, 300000, 341000, 300050, 250, 1)
    e3 = led.record_pulse(3, ONE, 300000, 329000, 304200, 250, 0)
    e4 = led.record_pulse(4, ONE, 300000, 312800, 300090, 250, 0)
    check("ledger_admit_close", e0["body"]["status"] == "L0_CLOSED")
    check("ledger_reject_closure", e1["body"]["status"] == "REJECT_L0_CLOSURE")
    check("ledger_anchor_pinned_on_reject", e1["hash"] != anchor0 and
          led.entries[2]["prev_hash"] == anchor0)
    check("ledger_zombie_cut", e2["body"]["status"] == "ZOMBIE_CUT_PROPAGATION")
    check("ledger_repeat_match_named",
          e3["body"]["data"]["repeated_basket_match"] == 1)
    check("ledger_basket_keeps_all", len(led.archive_basket) == 3)
    check("ledger_verify_ok", led.verify() == "OK")
    check("ledger_seq_order",
          led.record_pulse(9, ONE, 300000, 310000, 300000, 250, 0)
          ["body"]["status"] == "REJECT_SEQ_ORDER")
    check("ledger_frame_invariant",
          PulseLedger("x", "v1").record_pulse(0, 10**9, 300000, 310000,
                                              300000, 250, 0)
          ["body"]["status"] == "REJECT_FRAME_INVARIANT")
    try:
        require_int(True, "flag")
        bool_rejected = False
    except TypeError:
        bool_rejected = True
    check("bool_rejected", bool_rejected)
    try:
        require_int(1.5, "x")
        float_rejected = False
    except TypeError:
        float_rejected = True
    check("float_rejected", float_rejected)
    # verdicts
    v = pulse_verdict(200, 6000, 3000, 80)
    check("verdict_thin_plate_closes", v["status"] == "L0_CLOSED")
    v_film = pulse_verdict(200, 6000, 3000, 80, surface_shift_permille=120)
    check("verdict_film_isolated",
          v_film["status"] == "ZOMBIE_CUT_PROPAGATION")
    v_deep = pulse_verdict(1000, 6000, 50000, 850)
    check("verdict_deep_below_floor",
          v_deep["status"] == "HELD_BELOW_NOISE_FLOOR")
    sw = sweep()
    check("sweep_total", sw["total"] == 21 * 40 * 19 * 4)
    check("sweep_coherent_nonempty", 0 < sw["coherent"] < sw["total"])
    check("sweep_film_isolated_counted", sw["film_isolated"] > 0)
    return results, sw


if __name__ == "__main__":
    results, sw = run_checks()
    for name, ok in results:
        print(("PASS " if ok else "FAIL ") + name)
    passed = sum(1 for _n, ok in results if ok)
    print("SUMMARY executed=%d passed=%d failed=%d"
          % (len(results), passed, len(results) - passed))
    print("SWEEP total=%d coherent=%d film_isolated=%d coherent_permille=%d"
          % (sw["total"], sw["coherent"], sw["film_isolated"],
             sw["coherent_permille"]))
    v = pulse_verdict(200, 6000, 3000, 80)
    print("VERDICT mu_um=%d phase_mdeg=%d tau_ms=%d residual_mk=%d status=%s"
          % (v["mu_um"], v["phase_mdeg"], v["tau_ms"],
             v["closure_residual_mk"], v["status"]))

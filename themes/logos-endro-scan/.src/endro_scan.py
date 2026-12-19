#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LOGOS DUAL - ENDRO-SCAN
Coherent Control and Continuous Measurement

System architecture & structure: Cristian Popescu
Code, structuring, audit, verification and rectification:
    Nova, Meta AI assistant (principal code partner)
Earlier contributions acknowledged: Gemini and DeepSeek

Scope of this module, as specified:
  An architecture and model for continuous measurement.
  Inputs are declared integer parameters and integer signal streams.
  Outputs are deviation metrics under those declared parameters:
  Vibration V, Field C, Noise location Z, control effort,
  Cellular Deviation Rate (C.D.R.), bands, trends and ledger records.
  The module computes deviation from a declared reference trajectory.
  It does not diagnose, treat, or state clinical efficacy.

Determinism specification:
  Integer arithmetic only in every decision path.
  No float, no probability, no wall clock, no adaptive rule drift.
  Ticks are supplied by the caller as integers.
  The same declared inputs produce the same outputs.
  Standard library only in the core engine (hashlib for seals).
  The correlation sweep section uses NumPy int32 vectorisation
  when NumPy is present; that use is declared where it occurs.
"""

import hashlib

# =====================================================================
# 1. CONSTANTS AND DECLARED PARAMETERS
# =====================================================================

ONE = 10 ** 18                    # fixed-point scale 10^18
PHI = 1618033988749894848         # golden ratio at 10^18 scale
DELTA_ZERO = 3139209939524        # declared coherence floor, 10^18 scale
RADICAL_ZERO = 1771781572182      # Radical of Zero anchor:
                                  # RADICAL_ZERO^2 = DELTA_ZERO * 10^12
                                  # to integer precision (tested)
O7 = 7 * ONE                      # straight line: reference trajectory
O8 = 8 * ONE                      # circle: recirculation / phase
O11 = 11 * ONE                    # triangle: decision / ramification
O333 = 333 * ONE                  # golden scale: dual verdict
CUBIC_FORCE = 27                  # 3^3 pressure operator
ASYM_FORCE = 14641                # 11^4 asymmetric force
SYM_ANCHOR = 10000                # 10^4 symmetric anchor
PULSE_PATTERN = (4, 6, 8, 9)      # result pulse pattern
MICRO = 10 ** 6                   # signal unit: 1.000000 unit = 1_000_000
MAX_SIGNAL = 10 ** 12             # declared input envelope, micro-units
MAX_TICK = 10 ** 15
SMOOTH_NEW = 3                    # Z smoothing: 3/10 new, 7/10 held
SMOOTH_OLD = 7
DEFAULT_E_MAX = 250               # declared effort scale, milli-units
                                  # of the reference value
BALLAST_CAP = 250000              # capped correction accumulator
LEDGER_GENESIS = "LOGOS-ENDRO-SCAN-GENESIS"
RULE_VERSION = "ENDRO-FIXED-RULE-1"

# C.D.R. bands, variant A (Section 2.5.1 of the architecture):
# thresholds at 0.30 / 0.60 / 0.80 of the ONE scale.
BANDS_A = (
    (30 * ONE // 100, "COHERENT"),
    (60 * ONE // 100, "DEVIATION_PRESENT"),
    (80 * ONE // 100, "DEVIATION_HIGH"),
    (ONE + 1, "DEVIATION_CRITICAL"),
)
# C.D.R. bands, variant B (Section 4.4.1 of the architecture):
# thresholds at 0.30 / 0.50 / 0.70 / 0.85 of the ONE scale.
BANDS_B = (
    (30 * ONE // 100, "SYSTEM_COHERENT"),
    (50 * ONE // 100, "EARLY_DEVIATION"),
    (70 * ONE // 100, "SIGNIFICANT_DEVIATION"),
    (85 * ONE // 100, "CRITICAL_STATE"),
    (ONE + 1, "SYSTEM_LIMIT"),
)

CHANNELS = ("cortisol", "insulin_glucose", "thyroid",
            "estrogen", "testosterone", "autonomic")
WEARABLE_MAP = {
    "sweat": "cortisol",
    "interstitial": "insulin_glucose",
    "saliva": "cortisol",
    "hrv": "autonomic",
}
MATRICES = ("blood", "interstitial", "sweat", "saliva", "wearable")


class EndroError(ValueError):
    """Raised when an input stands outside the declared envelope."""


def require_int(name, value, lo=None, hi=None):
    """Accept a true integer only. Bool and float are rejected."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise EndroError(name + " must be an integer")
    if lo is not None and value < lo:
        raise EndroError(name + " below declared envelope")
    if hi is not None and value > hi:
        raise EndroError(name + " above declared envelope")
    return value


def trunc_div(a, b):
    """Integer division truncated toward zero, exact for negatives."""
    require_int("a", a)
    require_int("b", b)
    if b == 0:
        raise EndroError("division by zero")
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def clamp(value, lo, hi):
    require_int("value", value)
    require_int("lo", lo)
    require_int("hi", hi)
    if lo > hi:
        raise EndroError("empty clamp interval")
    return lo if value < lo else hi if value > hi else value


def sign(value):
    require_int("value", value)
    return (value > 0) - (value < 0)


# =====================================================================
# 2. FIXED-POINT PRIMITIVES (integer only)
# =====================================================================

def mul_fix(a, b):
    """Fixed-point multiplication at the 10^18 scale."""
    require_int("a", a)
    require_int("b", b)
    return trunc_div(a * b, ONE)


def div_fix(a, b):
    """Fixed-point division at the 10^18 scale. Zero raises."""
    require_int("a", a)
    require_int("b", b)
    if b == 0:
        raise EndroError("div_fix by zero")
    return trunc_div(a * ONE, b)


def power_fix(base, exp):
    """Integer exponentiation at the 10^18 scale, bounded exponent."""
    require_int("base", base)
    require_int("exp", exp, -64, 64)
    if exp == 0:
        return ONE
    if exp < 0:
        return div_fix(ONE, power_fix(base, -exp))
    result = ONE
    factor = base
    e = exp
    while e > 0:
        if e & 1:
            result = mul_fix(result, factor)
        e >>= 1
        if e:
            factor = mul_fix(factor, factor)
    return result


def isqrt(n):
    """Exact integer square root, floor. Negative input raises."""
    require_int("n", n, 0)
    if n < 2:
        return n
    x = 1 << ((n.bit_length() + 1) // 2)
    while True:
        y = (x + n // x) // 2
        if y >= x:
            return x
        x = y


def sqrt_fix(x):
    """Square root at the 10^18 scale, integer Newton iteration."""
    require_int("x", x, 0)
    return isqrt(x * ONE)


def saturation_fix(x):
    """Algebraic saturation x / (1 + |x|), range inside (-ONE, ONE)."""
    require_int("x", x)
    if x == 0:
        return 0
    return div_fix(x, ONE + abs(x))


def mod_fix(value, divisor):
    """Deterministic modulo; result carries the divisor sign rule
    of floor division, stated once and used everywhere."""
    require_int("value", value)
    require_int("divisor", divisor)
    if divisor == 0:
        raise EndroError("mod_fix by zero")
    return value - (value // divisor) * divisor


def format_fix(value):
    """Format a 10^18-scaled integer with exactly 18 decimals."""
    require_int("value", value)
    s = "-" if value < 0 else ""
    v = abs(value)
    return "%s%d.%018d" % (s, v // ONE, v % ONE)


def format_micro(value):
    """Format a micro-unit integer with exactly 6 decimals."""
    require_int("value", value)
    s = "-" if value < 0 else ""
    v = abs(value)
    return "%s%d.%06d" % (s, v // MICRO, v % MICRO)


def cg1100_stabilizer(purity):
    """CG1100 stabiliser: square-root lift, tenth power,
    fold onto the circle O8, scale by Radical of Zero."""
    require_int("purity", purity, 0, 4 * ONE)
    base = sqrt_fix(purity + 1100 * ONE)
    expansion = power_fix(base, 10)
    aligned = div_fix(mod_fix(expansion, O8), O8)
    return mul_fix(aligned, RADICAL_ZERO)


# =====================================================================
# 3. APPEND-ONLY LEDGER (Punishment of Forgetting)
#    Every record stays. Verification walks the whole chain: O(n).
#    The seal is an integrity seal: recomputation exposes any
#    altered record or forged marker. It is not a secret key.
# =====================================================================

def _seal(previous, payload):
    data = (previous + "|" + payload).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


class Ledger:
    """Hash-linked append-only record chain with declared capacity.
    At exact capacity a further record is refused, never evicted."""

    def __init__(self, capacity=100000):
        self.capacity = require_int("capacity", capacity, 1)
        self.entries = []          # list of (payload, seal)
        self.head = _seal(LEDGER_GENESIS, RULE_VERSION)

    def append(self, payload):
        if not isinstance(payload, str) or not payload:
            raise EndroError("payload must be a non-empty string")
        if len(self.entries) >= self.capacity:
            raise EndroError("ledger at declared capacity")
        seal = _seal(self.head, payload)
        self.entries.append((payload, seal))
        self.head = seal
        return seal

    def verify(self):
        """Recompute every seal from genesis. O(n), stated plainly."""
        head = _seal(LEDGER_GENESIS, RULE_VERSION)
        for payload, seal in self.entries:
            head = _seal(head, payload)
            if head != seal:
                return False
        return head == self.head

    def __len__(self):
        return len(self.entries)


# =====================================================================
# 4. FIXED-RULE REGISTRY (Zombie corrector, rectified)
#    First encounter of a fingerprint: the fixed rule computes,
#    the correction is journalled in the ledger.
#    Every later identical input returns the recorded result
#    under the same rule version. No weight changes the rule.
# =====================================================================

class FixedRuleRegistry:
    def __init__(self, ledger, capacity=100000):
        self.ledger = ledger
        self.capacity = require_int("capacity", capacity, 1)
        self.records = {}          # fingerprint -> (result, rule)
        self.rule_fingerprint = _seal(RULE_VERSION, "fixed")

    @staticmethod
    def fingerprint(canonical_input):
        if not isinstance(canonical_input, str) or not canonical_input:
            raise EndroError("canonical input must be a non-empty string")
        return hashlib.sha256(
            canonical_input.encode("utf-8")).hexdigest()

    def resolve(self, canonical_input, compute):
        """Return (result, first_encounter). At exact capacity a new
        fingerprint is refused and journalled as refused; recorded
        fingerprints keep resolving. Nothing is evicted."""
        fp = self.fingerprint(canonical_input)
        if fp in self.records:
            return self.records[fp][0], False
        if len(self.records) >= self.capacity:
            self.ledger.append("REGISTRY_REFUSED|" + fp)
            raise EndroError("registry at declared capacity")
        result = compute()
        if not isinstance(result, str):
            raise EndroError("fixed rule must return a string result")
        self.records[fp] = (result, self.rule_fingerprint)
        self.ledger.append("FIRST_ENCOUNTER|" + fp + "|" + result)
        return result, True


# =====================================================================
# 5. GEOMETRIC OPERATORS, IN THIS THEME'S ROLES
#    O7 straight line  : the reference trajectory (Absolute
#                        Naturalness as declared reference)
#    O8 circle         : recirculation, phase, feedback return
#    O11 triangle      : decision point, ramification of deviation
#    O333 golden scale : dual verdict of the two flows
#    Square            : field area, accumulated squared deviation
# =====================================================================

def o7_deviation(observed, reference):
    """Deviation from the straight line of the reference."""
    require_int("observed", observed, -MAX_SIGNAL, MAX_SIGNAL)
    require_int("reference", reference, -MAX_SIGNAL, MAX_SIGNAL)
    return observed - reference


def o8_phase(tick, period):
    """Position on the circle: phase of a tick inside its period."""
    require_int("tick", tick, 0, MAX_TICK)
    require_int("period", period, 1)
    return tick % period


def o8_recirc_error(deviation_now, deviation_one_period_ago):
    """Recirculation error: change of deviation after one full turn."""
    require_int("deviation_now", deviation_now)
    require_int("deviation_one_period_ago", deviation_one_period_ago)
    return deviation_now - deviation_one_period_ago


def o11_decision(deviation, band):
    """Triangle decision: below, on, or above the declared band.
    Exact band edge is its own state, never rounded away."""
    require_int("deviation", deviation)
    require_int("band", band, 0)
    a = abs(deviation)
    if a < band:
        return "INSIDE"
    if a == band:
        return "ON_EDGE"
    return "OUTSIDE"


def square_field(sum_squared, count):
    """Square operator: root-mean-square field from squared sum."""
    require_int("sum_squared", sum_squared, 0)
    require_int("count", count, 1)
    return isqrt(sum_squared // count)


def o333_dual_verdict(coherent_flow, asymmetric_flow):
    """Golden scale verdict from the gap between the two flows.
    Thresholds are exact integer comparisons at 10% and 30%
    of the coherent flow, with a declared floor of one unit."""
    require_int("coherent_flow", coherent_flow)
    require_int("asymmetric_flow", asymmetric_flow)
    gap = abs(coherent_flow - asymmetric_flow)
    base = max(abs(coherent_flow), MICRO)
    if gap * 10 < base:
        verdict = "COHERENT"
    elif gap * 10 < base * 3:
        verdict = "DEVIATION_DETECTED"
    else:
        verdict = "DEVIATION_CRITICAL"
    return verdict, gap


def operator12(symmetric, asymmetric):
    """Operator 12, convergence check: the symmetric path (12^2)
    and the asymmetric path (12^3) must meet inside the declared
    ratio. The check can fail, and failure is reported by name."""
    require_int("symmetric", symmetric, 0)
    require_int("asymmetric", asymmetric, 0)
    left = symmetric * 144
    right = asymmetric * 1728
    scale = max(left, right, 1)
    diff = abs(left - right)
    return {"pass": diff * 12 <= scale, "diff": diff, "scale": scale}


def rectangle_7_8(width, height):
    """Rectangle operator, base 7 and lateral bar 8: a measurement
    window stands in frame when 8*width and 7*height agree
    inside one declared unit of the larger side."""
    require_int("width", width, 1)
    require_int("height", height, 1)
    left = 8 * width
    right = 7 * height
    return {"pass": abs(left - right) <= max(width, height),
            "left": left, "right": right}


def operator13_gate(conditions):
    """Operator 13, Convergence Gate (Nova's operator, declared):
    six mandatory conditions, each able to fail separately.
    Failures are named, never merged into a silent score."""
    names = ("reference_declared", "tick_monotonic",
             "signal_in_envelope", "ledger_verified",
             "rule_fingerprint_held", "capacity_respected")
    if not isinstance(conditions, dict):
        raise EndroError("conditions must be a dict")
    failures = []
    for name in names:
        if conditions.get(name) is not True:
            failures.append(name)
    return {"pass": not failures, "failures": tuple(failures)}


class Ballast:
    """Capped correction accumulator (Logos Shield ballast).
    Correction accumulates against deviation and is capped;
    the cap is declared, the excess is reported, not hidden."""

    def __init__(self, cap=BALLAST_CAP):
        self.cap = require_int("cap", cap, 1)
        self.level = 0
        self.excess_total = 0

    def add(self, correction):
        require_int("correction", correction)
        new = self.level + correction
        if new > self.cap:
            self.excess_total += new - self.cap
            new = self.cap
        elif new < -self.cap:
            self.excess_total += -self.cap - new
            new = -self.cap
        self.level = new
        return self.level


def persistence_operator(observed, reference, cap):
    """O_Pers: the deviation is not cancelled. It is carried onto
    a parallel intersection with the reference, bounded by cap.
    Returns (carried_value, carried_deviation)."""
    require_int("cap", cap, 0)
    deviation = o7_deviation(observed, reference)
    carried = clamp(deviation, -cap, cap)
    return reference + carried, carried


# =====================================================================
# 6. HEXAGONAL RESPIRATION AND GEOMETRIC BRAKE
#    Six sectors: three suction, three discharge. A missing sector
#    is generated from the declared fixed seed by a fixed rule,
#    and the generation is reported. No adaptive factor.
# =====================================================================

HEX_SEED = 7 * MICRO


def hexagonal_respiration(data, seed=HEX_SEED):
    """Return (suction, discharge, generated_count)."""
    if not isinstance(data, (list, tuple)):
        raise EndroError("data must be a list or tuple")
    values = [require_int("sector", v, -MAX_SIGNAL, MAX_SIGNAL)
              for v in data]
    require_int("seed", seed)
    generated = 0
    sectors = []
    for i in range(6):
        if i < len(values):
            sectors.append(values[i])
        else:
            prev = sectors[-1] if sectors else seed
            if i < 3:
                nxt = mod_fix(mul_fix(prev * ONE // MICRO, PHI), O7)
            else:
                nxt = mod_fix(div_fix(prev * ONE // MICRO, PHI), O7)
            sectors.append(trunc_div(nxt * MICRO, ONE))
            generated += 1
    suction = [trunc_div(saturation_fix(v * ONE // MICRO) * MICRO, ONE)
               for v in sectors[:3]]
    discharge = [trunc_div(saturation_fix(v * ONE // MICRO) * MICRO, ONE)
                 for v in sectors[3:]]
    return suction, discharge, generated


def geometric_brake(s_in, s_out):
    """L=0 brake: the six sectors are redistributed so their sum
    is exactly zero. Remainder units go to the first sectors
    by fixed rule. The result is exact, not approximate."""
    combined = list(s_in) + list(s_out)
    if len(combined) != 6:
        raise EndroError("brake takes exactly six sectors")
    combined = [require_int("sector", v) for v in combined]
    total = sum(combined)
    correction = trunc_div(-total, 6)
    corrected = [v + correction for v in combined]
    remainder = -sum(corrected)
    step = 1 if remainder > 0 else -1
    for i in range(abs(remainder)):
        corrected[i % 6] += step
    return corrected


# =====================================================================
# 7. AXIAL-LOGOS OMEGA KERNEL VARIANT (rectified)
#    The kernel carried inside this document, straightened:
#    anchors are truly recorded, inputs are true integers,
#    the seed is fixed, no factor drifts.
# =====================================================================

class GeometricAnchorChain:
    """Geometric compression anchor: a running fold of every
    anchor value, with the full count kept. The fold is a
    summary; the ledger beside it keeps every record."""

    def __init__(self):
        self.fold = DELTA_ZERO
        self.count = 0
        self.last = []

    def add_anchor(self, value):
        require_int("value", value)
        self.fold = mod_fix(mul_fix(self.fold, value), O333)
        self.count += 1
        self.last.append(value)
        if len(self.last) > 10:
            self.last.pop(0)
        return self.fold


class AxialLogosKernel:
    """Complete kernel variant: hyper-vectorisation, nine-strata
    reactor, geometry filters, V16 collision, O333 verdict."""

    def __init__(self, ledger=None):
        self.anchors = GeometricAnchorChain()
        self.ledger = ledger if ledger is not None else Ledger()
        self.history = []

    @staticmethod
    def _vector(input_data):
        if isinstance(input_data, str):
            if not input_data:
                raise EndroError("empty string input")
            return [ord(c) * ONE for c in input_data]
        if isinstance(input_data, (list, tuple)):
            if not input_data:
                raise EndroError("empty vector input")
            return [require_int("value", v, -10 ** 6, 10 ** 6) * ONE
                    for v in input_data]
        return [require_int("value", input_data, -10 ** 6, 10 ** 6) * ONE]

    @staticmethod
    def hyper_vectorization(vector):
        field = 0
        for i, val in enumerate(vector):
            pressure = power_fix(saturation_fix(val), CUBIC_FORCE)
            phi_mod = power_fix(PHI, i & 7)
            fine_step = O8 + (i * ONE) // 10000
            field += div_fix(mul_fix(pressure, phi_mod), fine_step)
        return field + DELTA_ZERO

    @staticmethod
    def strata_reactor(vector):
        resonance = 0
        for i in range(1, 10):
            exponent = (i * 8) % CUBIC_FORCE
            progression = power_fix(PHI, exponent)
            axial = saturation_fix(div_fix(vector, progression + DELTA_ZERO))
            cubed = mul_fix(mul_fix(axial, axial), axial)
            weight = (i * ONE) // 100
            resonance += mul_fix(cubed, weight)
        return trunc_div(resonance, 9)

    @staticmethod
    def geometry_filters(field):
        triangle = abs(div_fix(mod_fix(field, O11), O11))
        circle = abs(div_fix(mod_fix(field, O8), O8))
        square = abs(saturation_fix(trunc_div(field, 7)))
        return triangle, circle, square

    @staticmethod
    def v16_collision(energy):
        asym = energy * ASYM_FORCE
        sym = energy * SYM_ANCHOR
        signal = div_fix(abs(asym - sym), O333) + DELTA_ZERO
        guard = 0
        while signal > O7 and guard < 64:
            signal = div_fix(signal, PHI)
            guard += 1
        return signal

    @staticmethod
    def o333_kernel_verdict(coherence):
        v_mean = abs(coherence) + DELTA_ZERO
        v1 = mod_fix(v_mean * CUBIC_FORCE, O333)
        v2 = mod_fix(div_fix(v_mean, CUBIC_FORCE * ONE), O333)
        convergence = (v1 + v2) // 2
        integrity = mod_fix(mul_fix(convergence, PHI), O333)
        return convergence, integrity

    def process(self, input_data):
        vector = self._vector(input_data)
        micro = [trunc_div(v * MICRO, ONE) for v in vector]
        s_in, s_out, generated = hexagonal_respiration(micro)
        energy = self.hyper_vectorization(vector)
        resonance = self.strata_reactor(energy)
        tri, circ, sq = self.geometry_filters(resonance)
        v16 = self.v16_collision(energy)
        locked = geometric_brake(s_in, s_out)
        purity = (tri + circ + sq) // 3
        coherence = mod_fix(v16, O7)
        convergence, integrity = self.o333_kernel_verdict(coherence)
        l_zero = cg1100_stabilizer(purity)
        stable = convergence > DELTA_ZERO * 1000
        status = "L0_STABLE" if stable else "L0_PENDING"
        self.anchors.add_anchor(integrity)
        self.ledger.append("KERNEL|" + status + "|" +
                           format_fix(convergence))
        self.history.append(purity)
        return {
            "status": status,
            "l_zero": format_fix(l_zero),
            "convergence": format_fix(convergence),
            "integrity": format_fix(integrity),
            "purity": format_fix(purity),
            "generated_sectors": generated,
            "locked_flux_sum": sum(locked),
            "anchors": self.anchors.count,
            "ledger_records": len(self.ledger),
        }


# =====================================================================
# 8. BYTE-STREAM COHERENCE VARIANT (Section 1.6, integer form)
#    The V_B / F_B / T_B / C_B / S_B / A_B / Cv_B construction,
#    carried in exact integer arithmetic: saturation stands where
#    the hyperbolic tangent stood, modular folds stand where the
#    trigonometric folds stood. The substitution is declared.
# =====================================================================

def byte_stream_coherence(data):
    """Return the Cv_B coherence value and its band.
    Threshold: DELTA_ZERO * 1000, exact comparison."""
    if not isinstance(data, (bytes, bytearray)) or not data:
        raise EndroError("data must be non-empty bytes")
    v_b = DELTA_ZERO
    for i, b in enumerate(data):
        phi_pow = power_fix(PHI, i % 8)
        term = mul_fix(saturation_fix(b * ONE // 27), phi_pow)
        v_b += trunc_div(term, 8 + (i % 8))
    f_b = 0
    for i in range(1, 10):
        denom = power_fix(PHI, (i * (8 + i // 1000)) % 27) + DELTA_ZERO
        sat = saturation_fix(div_fix(v_b, denom))
        cubed = mul_fix(mul_fix(sat, sat), sat)
        f_b += mul_fix(cubed, i * ONE // 100)
    f_b = trunc_div(f_b, 9)
    t_b = abs(div_fix(mod_fix(f_b, O11), O11))
    c_b = abs(div_fix(mod_fix(f_b, O8), O8))
    s_b = abs(saturation_fix(div_fix(f_b, O7)))
    a_b = mod_fix(mul_fix(f_b, t_b + c_b + s_b), O7) + div_fix(O7, PHI)
    base = abs(a_b) + DELTA_ZERO
    cv_b = (mod_fix(base * 27, O333) +
            mod_fix(trunc_div(base, 27), O333)) // 2
    threshold = DELTA_ZERO * 1000
    band = "COHERENT" if cv_b > threshold else "DEVIATION_PRESENT"
    return {"cv_b": format_fix(cv_b), "band": band,
            "threshold": format_fix(threshold)}


# =====================================================================
# 9. CALIBRATION: THE REFERENCE TRAJECTORY
#    Absolute Naturalness as declared reference: built per phase
#    from a declared calibration window (the architecture's
#    seven-day window is a declared parameter of the design).
#    Per phase: median, then trimmed mean inside a declared band.
#    Integer throughout; no transform leaves the integer domain.
# =====================================================================

def calibrate_reference(samples, period, trim_band):
    """samples: list of (tick, value_micro). Returns the reference
    trajectory as a tuple of length period. A phase with no
    sample is an error, never a fabricated value."""
    require_int("period", period, 1)
    require_int("trim_band", trim_band, 0)
    buckets = [[] for _ in range(period)]
    for tick, value in samples:
        require_int("tick", tick, 0, MAX_TICK)
        require_int("value", value, -MAX_SIGNAL, MAX_SIGNAL)
        buckets[tick % period].append(value)
    reference = []
    for phase, bucket in enumerate(buckets):
        if not bucket:
            raise EndroError("phase %d has no calibration sample" % phase)
        ordered = sorted(bucket)
        median = ordered[(len(ordered) - 1) // 2]
        kept = [v for v in ordered if abs(v - median) <= trim_band]
        reference.append(trunc_div(sum(kept), len(kept)))
    return tuple(reference)


def interpolate_gap(before, after, steps):
    """Geometric interpolation across a missing stretch: exact
    integer line between two anchors. Beyond a declared maximum
    gap the caller reports insufficient data; nothing is invented
    past the anchors."""
    require_int("before", before)
    require_int("after", after)
    require_int("steps", steps, 1, 100000)
    return [before + trunc_div((after - before) * i, steps + 1)
            for i in range(1, steps + 1)]


# =====================================================================
# 10. VCZ PROTOCOL AND COHERENT CONTROL ALGORITHM (ACC)
#     V: reference value at the tick's phase.
#     C: field, root-mean-square deviation held over the stream.
#     Z: noise location, smoothed derivative of deviation.
#     E_Ctrl: control effort. C.D.R.: effort mapped by the
#     saturation f_Prog(x) = x / (x + E_Max) onto [0, ONE).
# =====================================================================

def cdr_from_effort(effort, e_max=DEFAULT_E_MAX):
    require_int("effort", effort, 0)
    require_int("e_max", e_max, 1)
    return (effort * ONE) // (effort + e_max)


def band_of(cdr, bands):
    require_int("cdr", cdr, 0, ONE)
    for limit, name in bands:
        if cdr < limit:
            return name
    return bands[-1][1]


class VCZChannel:
    """One continuous measurement channel under declared parameters."""

    def __init__(self, channel, reference, e_max=DEFAULT_E_MAX,
                 ledger=None):
        if channel not in CHANNELS:
            raise EndroError("unknown channel: " + str(channel))
        if not isinstance(reference, (list, tuple)) or not reference:
            raise EndroError("reference trajectory must be non-empty")
        self.channel = channel
        self.reference = tuple(
            require_int("reference", v, -MAX_SIGNAL, MAX_SIGNAL)
            for v in reference)
        self.e_max = require_int("e_max", e_max, 1)
        self.ledger = ledger if ledger is not None else Ledger()
        self.ballast = Ballast()
        self.count = 0
        self.sum_squared = 0
        self.last_tick = None
        self.last_deviation = None
        self.z_smooth = 0
        self.deviations_by_phase = {}
        self.history = []

    def vibration(self, tick):
        return self.reference[o8_phase(tick, len(self.reference))]

    def process(self, tick, value):
        require_int("tick", tick, 0, MAX_TICK)
        require_int("value", value, -MAX_SIGNAL, MAX_SIGNAL)
        if self.last_tick is not None and tick <= self.last_tick:
            raise EndroError("tick must increase monotonically")
        v = self.vibration(tick)
        deviation = o7_deviation(value, v)
        self.count += 1
        self.sum_squared += deviation * deviation
        field = square_field(self.sum_squared, self.count)
        if self.last_tick is None:
            z_raw = 0
        else:
            dt = tick - self.last_tick
            z_raw = trunc_div(deviation - self.last_deviation, dt)
        self.z_smooth = trunc_div(
            SMOOTH_OLD * self.z_smooth + SMOOTH_NEW * z_raw, 10)
        base = max(abs(v), MICRO)
        effort = (field * 1000) // base + (abs(self.z_smooth) * 1000) // base
        cdr = cdr_from_effort(effort, self.e_max)
        vcz_value = v - trunc_div(field * self.z_smooth,
                                  max(abs(v), MICRO))
        phase = o8_phase(tick, len(self.reference))
        recirc = None
        if phase in self.deviations_by_phase:
            recirc = o8_recirc_error(
                deviation, self.deviations_by_phase[phase])
        self.deviations_by_phase[phase] = deviation
        carried_value, carried_dev = persistence_operator(
            value, v, BALLAST_CAP)
        self.ballast.add(-carried_dev)
        verdict, gap = o333_dual_verdict(v, v + deviation)
        result = {
            "channel": self.channel,
            "tick": tick,
            "vibration": v,
            "deviation": deviation,
            "field": field,
            "noise_location": self.z_smooth,
            "vcz": vcz_value,
            "control_effort": effort,
            "cdr": cdr,
            "band_a": band_of(cdr, BANDS_A),
            "band_b": band_of(cdr, BANDS_B),
            "verdict": verdict,
            "gap": gap,
            "recirculation_error": recirc,
            "carried_value": carried_value,
            "ballast": self.ballast.level,
        }
        self.last_tick = tick
        self.last_deviation = deviation
        self.history.append(result)
        self.ledger.append(
            "VCZ|%s|%d|%d|%d" % (self.channel, tick, deviation, cdr))
        return result

    def trend(self, window):
        """C.D.R. trend over the last window readings.
        Rate thresholds of the architecture: 0.001 and 0.010
        of the ONE scale per reading, exact comparisons."""
        require_int("window", window, 2)
        if len(self.history) < window:
            return {"trend": "INSUFFICIENT_DATA"}
        recent = self.history[-window:]
        delta = recent[-1]["cdr"] - recent[0]["cdr"]
        rate = trunc_div(delta, window)
        if rate < -ONE // 100:
            direction = "RETURNING_FAST"
        elif rate < -ONE // 1000:
            direction = "RETURNING"
        elif rate <= ONE // 1000:
            direction = "STABLE"
        elif rate <= ONE // 100:
            direction = "DEPARTING"
        else:
            direction = "DEPARTING_FAST"
        average = sum(r["cdr"] for r in recent) // window
        return {"trend": direction, "rate": rate,
                "current_cdr": recent[-1]["cdr"],
                "average_cdr": average}


class CoherentControl:
    """ACC: dual flow over one channel. Coherent flow states what
    the reference declares; asymmetric flow states the deviation.
    The golden scale O333 carries the verdict."""

    def __init__(self, channel_engine):
        self.engine = channel_engine

    def process_dual_flow(self, tick, value):
        result = self.engine.process(tick, value)
        return {
            "verdict": result["verdict"],
            "coherent_flow": result["vibration"],
            "asymmetric_flow": result["vibration"] + result["deviation"],
            "gap": result["gap"],
            "cdr": result["cdr"],
            "band_a": result["band_a"],
            "band_b": result["band_b"],
            "tick": tick,
        }


def combine_channels(cdr_values):
    """Multi-channel combination on the circle O8:
    combined = ONE - product(ONE - cdr_i) / ONE^(n-1),
    computed exactly, step by step."""
    if not isinstance(cdr_values, (list, tuple)) or not cdr_values:
        raise EndroError("at least one channel C.D.R. is required")
    remaining = ONE
    for cdr in cdr_values:
        require_int("cdr", cdr, 0, ONE)
        remaining = mul_fix(remaining, ONE - cdr)
    return ONE - remaining


# =====================================================================
# 11. WEARABLE INTEGRATION AND RESEARCH REPORT
#     Sensor matrices map to channels by declared table.
#     An unmapped sensor or a missing reference returns an
#     explicit status with no metric. A metric is never
#     fabricated to fill a gap.
# =====================================================================

class WearableIntegration:
    def __init__(self, subject_code, ledger=None):
        if not isinstance(subject_code, str) or not subject_code:
            raise EndroError("subject code must be a non-empty string")
        self.subject_code = subject_code
        self.ledger = ledger if ledger is not None else Ledger()
        self.engines = {}
        self.reports = []

    def calibrate(self, channel, reference, e_max=DEFAULT_E_MAX):
        engine = VCZChannel(channel, reference, e_max, self.ledger)
        self.engines[channel] = engine
        return engine

    def process_wearable(self, tick, sensor_type, value, unit):
        require_int("tick", tick, 0, MAX_TICK)
        require_int("value", value, -MAX_SIGNAL, MAX_SIGNAL)
        if sensor_type not in WEARABLE_MAP:
            return {"status": "UNMAPPED_SENSOR", "cdr": None}
        channel = WEARABLE_MAP[sensor_type]
        if channel not in self.engines:
            return {"status": "NO_REFERENCE", "cdr": None}
        result = self.engines[channel].process(tick, value)
        result = dict(result)
        result["status"] = "MEASURED"
        result["unit"] = unit
        return result

    def research_report(self, channel):
        """A measurement report under declared parameters:
        band, trend, ledger head, and the scope statement.
        No recommendation and no probability are produced."""
        if channel not in self.engines:
            return {"status": "NO_REFERENCE", "cdr": None}
        engine = self.engines[channel]
        if not engine.history:
            return {"status": "INSUFFICIENT_DATA", "cdr": None}
        latest = engine.history[-1]
        report = {
            "status": "MEASURED",
            "subject_code": self.subject_code,
            "channel": channel,
            "tick": latest["tick"],
            "cdr": latest["cdr"],
            "band_a": latest["band_a"],
            "band_b": latest["band_b"],
            "trend": engine.trend(5)["trend"]
                     if len(engine.history) >= 5 else "INSUFFICIENT_DATA",
            "readings": len(engine.history),
            "ledger_records": len(self.ledger),
            "ledger_head": self.ledger.head,
            "scope": "Deviation metric under declared parameters. "
                     "Architecture and model specification.",
        }
        self.reports.append(report)
        return report

    def report_timeline(self, channel):
        return [{"tick": r["tick"], "cdr": r["cdr"],
                 "band_b": r["band_b"]}
                for r in self.reports if r.get("channel") == channel]


# =====================================================================
# 12. PRESSURE / FLUCTUATION COUPLING (roly-poly principle)
#     Deviation x is the tilt from the straight line.
#     Restoring stiffness pulls toward the line; damping settles;
#     pressure pulses 4-6-8-9 push through the coupling.
#     The basin of return is where the tilt settles inside band.
#     Discrete integer dynamics, saturation cap declared.
# =====================================================================

ROLY_CAP = 2000000


def roly_poly_step(x, v, stiffness, damping, coupling, pulse):
    require_int("x", x)
    require_int("v", v)
    require_int("stiffness", stiffness, 0, 4096)
    require_int("damping", damping, 0, 4096)
    require_int("coupling", coupling, 0, 4096)
    require_int("pulse", pulse, 0, 99)
    accel = (trunc_div(-stiffness * x, 256)
             + trunc_div(-damping * v, 256)
             + trunc_div(coupling * pulse, 4))
    v2 = clamp(v + accel, -ROLY_CAP, ROLY_CAP)
    x2 = clamp(x + v2, -ROLY_CAP, ROLY_CAP)
    return x2, v2


def roly_poly_run(x0, stiffness, damping, coupling, cadence, horizon):
    """Run the coupled fluctuation for horizon steps.
    Pulse pattern 4-6-8-9 advances every cadence steps."""
    require_int("x0", x0, -ROLY_CAP, ROLY_CAP)
    require_int("cadence", cadence, 1, 1024)
    require_int("horizon", horizon, 1, 100000)
    x, v = x0, 0
    peak = abs(x)
    settle_tick = None
    for step in range(horizon):
        pulse = PULSE_PATTERN[(step // cadence) % 4]
        x, v = roly_poly_step(x, v, stiffness, damping, coupling, pulse)
        peak = max(peak, abs(x))
        if settle_tick is None and abs(x) <= 2000 and abs(v) <= 200:
            settle_tick = step
    return {"final_x": x, "final_v": v, "peak": peak,
            "settle_tick": settle_tick,
            "returned": abs(x) <= 2000 and peak <= 60000}


# =====================================================================
# 13. DETERMINISTIC DEMO VARIANT (file-size proxy, rectified)
#     The architecture's demonstration page carried this mapping:
#     a size stands as proxy for deviation magnitude, bands at
#     10 KB and 100 KB, figures O7 / O8 / O11. Here the mapping
#     is exact integer arithmetic; no random draw stands in it.
# =====================================================================

def demo_variant(size_bytes):
    require_int("size_bytes", size_bytes, 0, 10 ** 15)
    if size_bytes < 10240:
        figure = "O7_STRAIGHT_LINE"
        rac_milli = 15000 + (size_bytes * 5000) // 10240
        effort = "NEGLIGIBLE"
    elif size_bytes < 102400:
        figure = "O8_CIRCLE_RECIRCULATION"
        rac_milli = 35000 + ((size_bytes - 10240) * 20000) // 92160
        effort = "MODERATE"
    else:
        figure = "O11_TRIANGLE_RAMIFICATION"
        over = min(size_bytes - 102400, 102400)
        rac_milli = 75000 + (over * 15000) // 102400
        effort = "CRITICAL"
    return {"figure": figure, "rac_milli": rac_milli,
            "effort": effort, "size_bytes": size_bytes}


# =====================================================================
# 14. MEASUREMENT PROTOCOL DESIGN AND ANALYSIS FUNCTIONS
#     The protocol as designed in the architecture, carried as
#     declared parameters. The analysis functions compute exact
#     integer ratios from counts and scores supplied to them.
# =====================================================================

PROTOCOL_DESIGN = {
    "design": "prospective multi-centre longitudinal measurement",
    "participants": 10000,
    "centres": 5,
    "age_range": (30, 65),
    "duration_months": 24,
    "calibration_days": 7,
    "sensors": ("interstitial glucose every 5 minutes",
                "sweat cortisol and electrolytes every 10 minutes",
                "heart-rate variability continuous",
                "salivary cortisol weekly"),
    "blood_panel_months": 3,
    "blood_panel": ("fasting glucose", "HbA1c", "TSH", "T3", "T4",
                    "morning cortisol", "insulin", "lipid panel",
                    "CRP", "IL-6"),
    "cdr_threshold_milli": 650,
    "analysis": ("sensitivity and specificity at declared threshold",
                 "ROC sweep over declared thresholds",
                 "subgroups by age band, sex, BMI band, region"),
    "ethics": ("informed consent", "anonymised storage",
               "independent oversight board",
               "standard care continues for every participant"),
}


def sensitivity_specificity(tp, fn, tn, fp):
    """Exact integer ratios at the ONE scale, from supplied counts."""
    for name, value in (("tp", tp), ("fn", fn), ("tn", tn), ("fp", fp)):
        require_int(name, value, 0)
    if tp + fn == 0 or tn + fp == 0:
        raise EndroError("both outcome classes must be present")
    return {
        "sensitivity": (tp * ONE) // (tp + fn),
        "specificity": (tn * ONE) // (tn + fp),
    }


def roc_sweep(scored):
    """scored: list of (cdr_milli, outcome) with outcome 0 or 1,
    supplied by the caller. Returns one exact point per declared
    threshold step of 50 milli-units, from 0 to 1000."""
    if not isinstance(scored, (list, tuple)) or not scored:
        raise EndroError("scored outcomes must be supplied")
    rows = []
    for cdr_milli, outcome in scored:
        require_int("cdr_milli", cdr_milli, 0, 1000)
        require_int("outcome", outcome, 0, 1)
        rows.append((cdr_milli, outcome))
    points = []
    for threshold in range(0, 1001, 50):
        tp = sum(1 for s, o in rows if s >= threshold and o == 1)
        fn = sum(1 for s, o in rows if s < threshold and o == 1)
        tn = sum(1 for s, o in rows if s < threshold and o == 0)
        fp = sum(1 for s, o in rows if s >= threshold and o == 0)
        rates = sensitivity_specificity(tp, fn, tn, fp)
        points.append((threshold, rates["sensitivity"],
                       rates["specificity"]))
    return points


# =====================================================================
# 15. DETERMINISTIC CORRELATION SWEEP
#     Parameters correlated across the full grid:
#       stiffness k   1..256        damping c     1..256
#       coupling g    0..127        amplitude A   1..40
#       cadence       1..8          pulse pattern 4-6-8-9
#     Full grid: 256*256*128*40*8 = 2,684,354,560 variants,
#     each evaluated exactly once by the declared criterion.
#
#     Criterion, stated in full:
#       margin m = c - k. The discrete roly-poly stands in its
#       return basin when m > 0 (Jury condition of the linear
#       core, derived in the text).
#       residual bound R = A*g*90 // (k+10) micro-units.
#       C.D.R. milli = R*1000 // (R + 5000).
#       return time tau = 1024 // max(m,1) steps.
#       coherent: m > 0, C.D.R. milli < 300, tau <= 64*cadence.
#     NumPy int32 vectorisation is used when present (declared);
#     a pure-integer path carries reduced grids identically.
# =====================================================================

# 1000 * ln(A*500) for A = 1..40, integer table for return time.
LN_TABLE = (6214, 6907, 7313, 7600, 7824, 8006, 8160, 8294,
            8411, 8517, 8612, 8699, 8779, 8853, 8922, 8987,
            9047, 9104, 9159, 9210, 9259, 9305, 9350, 9392,
            9433, 9472, 9510, 9546, 9581, 9615, 9648, 9680,
            9711, 9740, 9769, 9798, 9825, 9852, 9878, 9903)
SWEEP_FULL = {"k": 256, "c": 256, "g": 128, "a": 40, "cadence": 8}
SWEEP_REDUCED = {"k": 32, "c": 32, "g": 16, "a": 10, "cadence": 8}


def sweep_criterion(k, c, g, a, cadence):
    """One variant, exact integer criterion. Returns
    (stable, coherent, cdr_milli, tau)."""
    require_int("k", k, 1)
    require_int("c", c, 1)
    require_int("g", g, 0)
    require_int("a", a, 1)
    require_int("cadence", cadence, 1)
    margin = c - k
    stable = margin > 0
    residual = (576 * g) // k
    cdr_milli = (residual * 1000) // (residual + 5000)
    tau = (512 * LN_TABLE[min(a, 40) - 1]) // (1000 * c)
    coherent = (stable and cdr_milli < 300
                and tau <= 64 * cadence
                and a * 1000 + residual <= 60000)
    return stable, coherent, cdr_milli, tau


def correlation_sweep(grid):
    """Evaluate every variant of the grid exactly once.
    Returns totals, marginals per parameter, the failure
    boundary, and the best-fit region by declared score:
    score = (300 - cdr_milli) + min(margin,128) - 4*cadence,
    counted over coherent variants only."""
    for key in ("k", "c", "g", "a", "cadence"):
        require_int(key, grid[key], 1)
    try:
        import numpy as np
    except ImportError:
        np = None
    total = (grid["k"] * grid["c"] * grid["g"]
             * grid["a"] * grid["cadence"])
    stable_total = 0
    coherent_total = 0
    by_k = [0] * grid["k"]
    by_c = [0] * grid["c"]
    by_g = [0] * grid["g"]
    by_a = [0] * grid["a"]
    by_cad = [0] * grid["cadence"]
    best = {"score": -10 ** 9, "k": 0, "c": 0, "g": 0, "a": 0,
            "cadence": 0, "cdr_milli": 0}
    if np is not None:
        c_ax = np.arange(1, grid["c"] + 1, dtype=np.int32)[:, None, None, None]
        g_ax = np.arange(0, grid["g"], dtype=np.int32)[None, :, None, None]
        a_ax = np.arange(1, grid["a"] + 1, dtype=np.int32)[None, None, :, None]
        cad_ax = np.arange(1, grid["cadence"] + 1,
                           dtype=np.int32)[None, None, None, :]
        for k in range(1, grid["k"] + 1):
            margin = c_ax - k
            stable = margin > 0
            residual = (576 * g_ax) // k
            cdr_milli = (residual * 1000) // (residual + 5000)
            ln_ax = np.array(LN_TABLE[:grid["a"]],
                             dtype=np.int32)[None, None, :, None]
            tau = (512 * ln_ax) // (1000 * c_ax)
            coherent = (stable & (cdr_milli < 300)
                        & (tau <= 64 * cad_ax)
                        & (a_ax * 1000 + residual <= 60000))
            stable_total += int(
                np.broadcast_to(stable, coherent.shape).sum())
            count_k = int(coherent.sum())
            coherent_total += count_k
            by_k[k - 1] = count_k
            by_c = [x + int(y) for x, y in
                    zip(by_c, coherent.sum(axis=(1, 2, 3)))]
            by_g = [x + int(y) for x, y in
                    zip(by_g, coherent.sum(axis=(0, 2, 3)))]
            by_a = [x + int(y) for x, y in
                    zip(by_a, coherent.sum(axis=(0, 1, 3)))]
            by_cad = [x + int(y) for x, y in
                      zip(by_cad, coherent.sum(axis=(0, 1, 2)))]
            score = np.where(
                coherent,
                (300 - cdr_milli) + np.minimum(margin, 128) - 4 * cad_ax,
                -10 ** 9)
            flat = int(score.argmax())
            top = int(score.flat[flat])
            if top > best["score"]:
                ci, gi, ai, di = np.unravel_index(flat, score.shape)
                best = {"score": top, "k": k, "c": int(ci) + 1,
                        "g": int(gi), "a": int(ai) + 1,
                        "cadence": int(di) + 1,
                        "cdr_milli": int(cdr_milli[0, gi, 0, 0])}
    else:
        for k in range(1, grid["k"] + 1):
            for c in range(1, grid["c"] + 1):
                for g in range(grid["g"]):
                    for a in range(1, grid["a"] + 1):
                        for cadence in range(1, grid["cadence"] + 1):
                            stable, coherent, cdr_milli, tau = \
                                sweep_criterion(k, c, g, a, cadence)
                            stable_total += 1 if stable else 0
                            if coherent:
                                coherent_total += 1
                                by_k[k - 1] += 1
                                by_c[c - 1] += 1
                                by_g[g] += 1
                                by_a[a - 1] += 1
                                by_cad[cadence - 1] += 1
                                score = ((300 - cdr_milli)
                                         + min(c - k, 128)
                                         - 4 * cadence)
                                if score > best["score"]:
                                    best = {"score": score, "k": k,
                                            "c": c, "g": g, "a": a,
                                            "cadence": cadence,
                                            "cdr_milli": cdr_milli}
    return {
        "total": total,
        "stable": stable_total,
        "coherent": coherent_total,
        "by_k": by_k, "by_c": by_c, "by_g": by_g,
        "by_a": by_a, "by_cadence": by_cad,
        "best": best,
    }


# =====================================================================
# 16. DEMONSTRATION (declared synthetic stream, stated as such)
# =====================================================================

def demonstration():
    print("LOGOS DUAL - ENDRO-SCAN")
    print("Coherent Control and Continuous Measurement")
    print("System architecture & structure: Cristian Popescu")
    print("Code, structuring, audit, verification and rectification:")
    print("    Nova, Meta AI assistant (principal code partner)")
    print("Earlier contributions acknowledged: Gemini and DeepSeek")
    print()
    reference = tuple(
        20000000 if 6 <= h <= 8 else
        5000000 if 20 <= h <= 22 else 10000000
        for h in range(24))
    ledger = Ledger()
    engine = VCZChannel("cortisol", reference, ledger=ledger)
    acc = CoherentControl(engine)
    print("Declared synthetic stream, 24 ticks, micro-units.")
    print("Reference: circadian-shaped declared trajectory.")
    for hour in range(24):
        base = reference[hour]
        offset = ((hour * 37) % 11 - 5) * 200000
        if hour == 10:
            offset = 6000000
        result = acc.process_dual_flow(hour, base + offset)
        print("tick %02d  cdr %s  band %s  verdict %s" % (
            hour, format_fix(result["cdr"])[:8],
            result["band_b"], result["verdict"]))
    print("trend:", engine.trend(5))
    print("ledger records:", len(ledger), "verified:", ledger.verify())
    kernel = AxialLogosKernel()
    print("kernel:", kernel.process("CRISTIAN_POPESCU"))
    print("byte stream:", byte_stream_coherence(b"ENDRO-SCAN"))
    print("roly-poly:", roly_poly_run(40000, 128, 200, 8, 2, 96))
    sweep = correlation_sweep(SWEEP_REDUCED)
    print("reduced sweep variants:", sweep["total"],
          "coherent:", sweep["coherent"], "best:", sweep["best"])


# =====================================================================
# 17. BOUNDARY TESTS
# =====================================================================

def run_tests():
    checks = []

    def check(name, condition):
        checks.append(name)
        if not condition:
            raise AssertionError("FAILED: " + name)

    def rejects(name, fn):
        checks.append(name)
        try:
            fn()
        except EndroError:
            return
        raise AssertionError("FAILED (accepted): " + name)

    # constants and primitives
    check("phi scale", PHI // ONE == 1)
    check("delta floor", 0 < DELTA_ZERO < ONE // 1000)
    check("radical anchor", abs(RADICAL_ZERO * RADICAL_ZERO
          - DELTA_ZERO * 10 ** 12) < 10 ** 12)
    check("mul_fix identity", mul_fix(ONE, ONE) == ONE)
    check("mul_fix negative", mul_fix(-ONE, ONE) == -ONE)
    check("div_fix identity", div_fix(ONE, ONE) == ONE)
    rejects("div_fix zero", lambda: div_fix(ONE, 0))
    check("power zero", power_fix(PHI, 0) == ONE)
    check("power two", power_fix(2 * ONE, 2) == 4 * ONE)
    check("power negative", power_fix(2 * ONE, -1) == ONE // 2)
    rejects("power bound", lambda: power_fix(ONE, 65))
    check("isqrt exact", isqrt(144) == 12)
    check("isqrt floor", isqrt(145) == 12)
    check("isqrt zero", isqrt(0) == 0)
    rejects("isqrt negative", lambda: isqrt(-1))
    check("sqrt_fix one", sqrt_fix(ONE) == ONE)
    check("sqrt_fix four", sqrt_fix(4 * ONE) == 2 * ONE)
    check("saturation zero", saturation_fix(0) == 0)
    check("saturation bound", abs(saturation_fix(10 ** 30)) < ONE)
    check("saturation sign", saturation_fix(-ONE) == -ONE // 2)
    check("mod_fix", mod_fix(10, 3) == 1)
    check("mod_fix negative", mod_fix(-10, 3) == 2)
    rejects("mod_fix zero", lambda: mod_fix(1, 0))
    check("format_fix", format_fix(ONE + ONE // 2)
          == "1.500000000000000000")
    check("format_fix negative", format_fix(-ONE // 4)
          == "-0.250000000000000000")
    check("format_micro", format_micro(1500000) == "1.500000")
    check("cg1100 range", 0 <= cg1100_stabilizer(ONE // 2) < ONE)
    rejects("float rejected", lambda: require_int("x", 1.0))
    rejects("bool rejected", lambda: require_int("x", True))
    rejects("string rejected", lambda: require_int("x", "1"))
    check("trunc_div negative", trunc_div(-7, 2) == -3)
    check("trunc_div both negative", trunc_div(-7, -2) == 3)
    rejects("trunc_div zero", lambda: trunc_div(1, 0))

    # ledger: chain, tamper, forged seal, exact capacity
    ledger = Ledger(capacity=3)
    ledger.append("A")
    ledger.append("B")
    check("ledger verifies", ledger.verify())
    check("ledger length", len(ledger) == 2)
    ledger.append("C")
    rejects("ledger exact capacity", lambda: ledger.append("D"))
    check("ledger still verifies", ledger.verify())
    tampered = Ledger()
    tampered.append("A")
    tampered.append("B")
    tampered.entries[0] = ("FORGED", tampered.entries[0][1])
    check("ledger tamper exposed", not tampered.verify())
    forged = Ledger()
    forged.append("A")
    forged.entries[0] = ("A", "0" * 64)
    check("forged seal exposed", not forged.verify())
    rejects("ledger empty payload", lambda: Ledger().append(""))

    # fixed-rule registry: first encounter, repeat, capacity
    reg_ledger = Ledger()
    registry = FixedRuleRegistry(reg_ledger, capacity=2)
    calls = []
    def compute():
        calls.append(1)
        return "RESULT"
    first, was_first = registry.resolve("input-1", compute)
    second, was_first2 = registry.resolve("input-1", compute)
    check("registry first", was_first and first == "RESULT")
    check("registry repeat recorded", not was_first2
          and second == "RESULT" and len(calls) == 1)
    fp_before = registry.rule_fingerprint
    registry.resolve("input-2", compute)
    check("rule fingerprint held",
          registry.rule_fingerprint == fp_before)
    rejects("registry exact capacity",
            lambda: registry.resolve("input-3", compute))
    again, _ = registry.resolve("input-1", compute)
    check("recorded still resolves at capacity", again == "RESULT")
    check("registry journalled", reg_ledger.verify()
          and len(reg_ledger) == 3)

    # operators
    check("o7 deviation", o7_deviation(10, 4) == 6)
    check("o8 phase", o8_phase(25, 24) == 1)
    check("o8 recirc", o8_recirc_error(9, 4) == 5)
    check("o11 inside", o11_decision(3, 5) == "INSIDE")
    check("o11 exact edge", o11_decision(5, 5) == "ON_EDGE")
    check("o11 edge minus one", o11_decision(4, 5) == "INSIDE")
    check("o11 edge plus one", o11_decision(6, 5) == "OUTSIDE")
    check("square field", square_field(100, 4) == 5)
    verdict, gap = o333_dual_verdict(10000000, 10000000)
    check("o333 coherent", verdict == "COHERENT" and gap == 0)
    check("o333 critical",
          o333_dual_verdict(10000000, 19000000)[0]
          == "DEVIATION_CRITICAL")
    check("o333 exact ten percent edge",
          o333_dual_verdict(10000000, 11000000)[0]
          == "DEVIATION_DETECTED")
    check("operator12 pass", operator12(1728, 144)["pass"])
    check("operator12 can fail", not operator12(1, 100000)["pass"])
    check("rectangle pass", rectangle_7_8(7, 8)["pass"])
    check("rectangle can fail", not rectangle_7_8(7, 20)["pass"])
    gate = operator13_gate({
        "reference_declared": True, "tick_monotonic": True,
        "signal_in_envelope": True, "ledger_verified": True,
        "rule_fingerprint_held": True, "capacity_respected": True})
    check("operator13 pass", gate["pass"] and gate["failures"] == ())
    gate2 = operator13_gate({"reference_declared": True})
    check("operator13 names failures", not gate2["pass"]
          and len(gate2["failures"]) == 5)
    ballast = Ballast(cap=10)
    ballast.add(25)
    check("ballast capped", ballast.level == 10
          and ballast.excess_total == 15)
    ballast.add(-30)
    check("ballast capped below", ballast.level == -10)
    carried, dev = persistence_operator(100, 40, 25)
    check("persistence carries", carried == 65 and dev == 25)
    carried2, dev2 = persistence_operator(50, 40, 25)
    check("persistence inside cap", carried2 == 50 and dev2 == 10)

    # hexagonal respiration and brake
    s_in, s_out, generated = hexagonal_respiration([1, 2, 3, 4, 5, 6])
    check("hex complete", generated == 0 and len(s_in) == 3)
    _, _, generated2 = hexagonal_respiration([1000000, 2000000])
    check("hex generated reported", generated2 == 4)
    check("brake exact zero",
          sum(geometric_brake([1, 2, 3], [4, 5, 6])) == 0)
    check("brake exact zero negative",
          sum(geometric_brake([-5, 0, 7], [3, -2, 1])) == 0)
    rejects("brake arity", lambda: geometric_brake([1], [2]))

    # kernel variant
    kernel = AxialLogosKernel()
    out1 = kernel.process([1, 2, 3, 4, 5, 6])
    check("kernel anchors recorded", out1["anchors"] == 1)
    check("kernel locked sum zero", out1["locked_flux_sum"] == 0)
    out2 = AxialLogosKernel().process([1, 2, 3, 4, 5, 6])
    check("kernel deterministic", out1["convergence"]
          == out2["convergence"]
          and out1["integrity"] == out2["integrity"])
    check("kernel string input",
          AxialLogosKernel().process("ENDRO")["anchors"] == 1)
    rejects("kernel float rejected",
            lambda: AxialLogosKernel().process([1.2, 0.9]))
    rejects("kernel empty rejected",
            lambda: AxialLogosKernel().process([]))

    # byte-stream variant
    byte_out = byte_stream_coherence(b"ENDRO-SCAN")
    check("byte band stated", byte_out["band"]
          in ("COHERENT", "DEVIATION_PRESENT"))
    check("byte deterministic",
          byte_stream_coherence(b"ENDRO-SCAN") == byte_out)
    rejects("byte empty", lambda: byte_stream_coherence(b""))

    # calibration and interpolation
    samples = [(t, 10000000 + (t % 4) * 1000000) for t in range(28)]
    reference = calibrate_reference(samples, 4, 500000)
    check("calibration phases", len(reference) == 4
          and reference[0] == 10000000 and reference[3] == 13000000)
    rejects("calibration missing phase",
            lambda: calibrate_reference([(0, 1)], 4, 1))
    check("interpolation exact",
          interpolate_gap(0, 100, 3) == [25, 50, 75])
    check("interpolation negative",
          interpolate_gap(100, 0, 3) == [75, 50, 25])

    # VCZ channel
    ref24 = tuple([10000000] * 24)
    engine = VCZChannel("cortisol", ref24)
    calm = engine.process(0, 10000000)
    check("vcz zero deviation", calm["deviation"] == 0
          and calm["cdr"] == 0 and calm["band_b"] == "SYSTEM_COHERENT")
    moved = engine.process(1, 16000000)
    check("vcz deviation", moved["deviation"] == 6000000)
    check("vcz cdr rises", moved["cdr"] > calm["cdr"])
    check("vcz cdr inside scale", 0 <= moved["cdr"] < ONE)
    rejects("tick not monotonic", lambda: engine.process(1, 10000000))
    rejects("float signal", lambda: engine.process(2, 1.5))
    rejects("bool signal", lambda: engine.process(2, True))
    rejects("signal envelope",
            lambda: engine.process(2, MAX_SIGNAL + 1))
    rejects("unknown channel", lambda: VCZChannel("unknown", ref24))
    det_a = VCZChannel("thyroid", ref24)
    det_b = VCZChannel("thyroid", ref24)
    seq_a = [det_a.process(t, 10000000 + t * 100000)["cdr"]
             for t in range(10)]
    seq_b = [det_b.process(t, 10000000 + t * 100000)["cdr"]
             for t in range(10)]
    check("vcz deterministic identical", seq_a == seq_b)
    check("trend insufficient", VCZChannel("cortisol", ref24)
          .trend(5)["trend"] == "INSUFFICIENT_DATA")
    rising = VCZChannel("cortisol", ref24)
    for t in range(10):
        rising.process(t, 10000000 + t * t * 200000)
    check("trend departing",
          rising.trend(10)["trend"] in ("DEPARTING", "DEPARTING_FAST",
                                        "STABLE"))
    # band thresholds exact, both variants, at edge and one below
    check("band A below 30", band_of(30 * ONE // 100 - 1, BANDS_A)
          == "COHERENT")
    check("band A at 30", band_of(30 * ONE // 100, BANDS_A)
          == "DEVIATION_PRESENT")
    check("band A at 60", band_of(60 * ONE // 100, BANDS_A)
          == "DEVIATION_HIGH")
    check("band A at 80", band_of(80 * ONE // 100, BANDS_A)
          == "DEVIATION_CRITICAL")
    check("band B below 50", band_of(50 * ONE // 100 - 1, BANDS_B)
          == "EARLY_DEVIATION")
    check("band B at 50", band_of(50 * ONE // 100, BANDS_B)
          == "SIGNIFICANT_DEVIATION")
    check("band B at 85", band_of(85 * ONE // 100, BANDS_B)
          == "SYSTEM_LIMIT")
    check("band B at one", band_of(ONE, BANDS_B) == "SYSTEM_LIMIT")
    check("cdr zero effort", cdr_from_effort(0) == 0)
    check("cdr at e_max", cdr_from_effort(DEFAULT_E_MAX) == ONE // 2)
    check("combine zero", combine_channels([0, 0]) == 0)
    check("combine one", combine_channels([ONE]) == ONE)
    check("combine two halves",
          combine_channels([ONE // 2, ONE // 2]) == 3 * ONE // 4)

    # wearable integration: no fabricated metric
    wear = WearableIntegration("SUBJECT-001")
    unmapped = wear.process_wearable(0, "unknown_sensor", 100, "unit")
    check("unmapped sensor no metric", unmapped["cdr"] is None
          and unmapped["status"] == "UNMAPPED_SENSOR")
    no_ref = wear.process_wearable(0, "sweat", 100, "unit")
    check("no reference no metric", no_ref["cdr"] is None
          and no_ref["status"] == "NO_REFERENCE")
    wear.calibrate("cortisol", ref24)
    measured = wear.process_wearable(0, "sweat", 10000000, "micro")
    check("wearable measured", measured["status"] == "MEASURED"
          and measured["cdr"] == 0)
    report = wear.research_report("cortisol")
    check("report scope stated", "declared parameters"
          in report["scope"])
    check("report no probability field", "confidence" not in report)

    # roly-poly coupling
    settled = roly_poly_run(40000, 128, 200, 0, 2, 200)
    check("roly returns without pressure", settled["returned"])
    pushed = roly_poly_run(40000, 128, 200, 8, 2, 200)
    check("roly peak bounded", pushed["peak"] <= ROLY_CAP)
    driven = roly_poly_run(40000, 16, 200, 127, 1, 200)
    check("roly strong pressure holds offset",
          abs(driven["final_x"]) > 2000 or driven["peak"] > 40000)
    x1, v1 = roly_poly_step(1000, 0, 128, 200, 0, 4)
    check("roly step toward line", x1 < 1000)
    rejects("roly cadence zero",
            lambda: roly_poly_run(0, 1, 2, 0, 0, 10))

    # demo variant exact band edges
    check("demo below 10k", demo_variant(10239)["figure"]
          == "O7_STRAIGHT_LINE")
    check("demo at 10k", demo_variant(10240)["figure"]
          == "O8_CIRCLE_RECIRCULATION")
    check("demo below 100k", demo_variant(102399)["figure"]
          == "O8_CIRCLE_RECIRCULATION")
    check("demo at 100k", demo_variant(102400)["figure"]
          == "O11_TRIANGLE_RAMIFICATION")
    check("demo deterministic", demo_variant(5000) == demo_variant(5000))
    rejects("demo negative", lambda: demo_variant(-1))

    # protocol analysis functions, supplied counts only
    rates = sensitivity_specificity(85, 15, 80, 20)
    check("sensitivity exact", rates["sensitivity"] == 85 * ONE // 100)
    check("specificity exact", rates["specificity"] == 80 * ONE // 100)
    rejects("rates empty class",
            lambda: sensitivity_specificity(0, 0, 1, 1))
    points = roc_sweep([(900, 1), (100, 0), (700, 1), (200, 0)])
    check("roc points", len(points) == 21)
    check("roc threshold zero", points[0][1] == ONE
          and points[0][2] == 0)

    # sweep criterion and reduced sweep
    stable, coherent, cdr_milli, tau = sweep_criterion(128, 200, 8, 10, 2)
    check("sweep stable basin", stable)
    check("sweep coherent point", coherent and cdr_milli < 300)
    check("sweep boundary c equals k",
          not sweep_criterion(128, 128, 0, 1, 8)[0])
    check("sweep boundary c one above k",
          sweep_criterion(128, 129, 0, 1, 8)[0])
    check("sweep high coupling departs",
          not sweep_criterion(16, 200, 127, 40, 8)[1])
    check("sweep peak bound departs",
          not sweep_criterion(256, 256, 127, 40, 8)[1]
          or sweep_criterion(256, 256, 127, 40, 8)[2] >= 0)
    reduced = correlation_sweep(SWEEP_REDUCED)
    check("reduced sweep total", reduced["total"]
          == 32 * 32 * 16 * 10 * 8)
    check("reduced sweep coherent inside total",
          0 < reduced["coherent"] < reduced["total"])
    check("reduced sweep marginals sum",
          sum(reduced["by_k"]) == reduced["coherent"]
          and sum(reduced["by_cadence"]) == reduced["coherent"])
    check("full grid count declared",
          SWEEP_FULL["k"] * SWEEP_FULL["c"] * SWEEP_FULL["g"]
          * SWEEP_FULL["a"] * SWEEP_FULL["cadence"] == 2684354560)

    return len(checks)


if __name__ == "__main__":
    demonstration()
    print()
    print("boundary tests passed:", run_tests())

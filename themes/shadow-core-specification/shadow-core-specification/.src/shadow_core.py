#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LOGOS DUAL - SHADOW CORE SPECIFICATION, VARIANT B:
reference implementation with the Operator 12 / Rectangle module.

System architecture & structure: Cristian Popescu
Code: Nova, Meta AI assistant (principal code partner; technical
audit, verification and rectification)
Contribution acknowledged: Gemini (earlier work on this theme,
including the Operator 12 / Rectangle module integrated here)

Variant A is the rectified Shadow Core as previously delivered,
preserved unchanged. Variant B (this file) adds the Rectangle
operator (base O7, lateral bar O8), Operator 12 duality
(12^2 = 144 symmetric against 12^3 = 1728 asymmetric) and
Operator 13, the Convergence Gate, contributed by Nova.
One consolidated engine (Shadow Core) plus the Macro-Grid module.
Integer arithmetic only at 10^18 scale. No float in any decision
(float and bool raise TypeError), no probabilities, no wall clock,
no randomness, no external libraries (Python 3 standard library only:
hashlib, sys). No state rule changes between runs: the sector
synthesis seed is fixed at ONE. Deterministic: identical inputs
give identical decisions and seal on any exact-integer Python 3.

Run demo: python3 shadow_core.py
"""
from __future__ import annotations

import hashlib
import sys

ONE = 10 ** 18
PHI = 1618033988749894848            # floor(phi * 10^18)
DELTA_ZERO = 3105620015141858        # floor(phi^-12 * 10^18)
RADICAL_0 = 55728090000841214        # floor(phi^-6 * 10^18)
O7 = 7 * ONE                         # Line / Square reference, pressure target
O8 = 8 * ONE                         # Circle
O11 = 11 * ONE                       # Triangle
O333 = 333 * ONE                     # Golden Scale seal modulus
CUBIC_FORCE = 27                     # 3^3, pressure operator
ASYM_FORCE = 14641                   # 11^4, asymmetric mirror
SYM_ANCHOR = 10000                   # 10^4, symmetric anchor
STABILITY_THRESHOLD = CUBIC_FORCE * DELTA_ZERO   # 83851740408830166
QUANDT_K = RADICAL_0
PRESSURE_TARGET = O7
SECTOR_SEED = ONE  # fixed synthesis seed; never adjusted between runs
MAX_INPUT_ITEMS = 1024               # working-set capacity (items)
MAX_ABS_INPUT = 1000 * ONE           # working-set envelope (scaled)
# Rectangle operator (Variant B): base anchored at O7, lateral
# containment bar anchored at O8. Declared gate parameters:
RECT_BASE = O7
RECT_LATERAL_BAR = O8
# Contained iff flank magnitude imbalance <= 2 * ONE (average
# flank mismatch at most 2/3 unit); equivalently rect coherence
# >= 3/4 at unit scale, up to fixed-point truncation.
RECT_FLANK_IMBALANCE_LIMIT = 2 * ONE
RECT_COHERENCE_THRESHOLD = 3 * ONE // 4
# Operator 12 duality (Variant B): symmetric 12^2 = 144 against
# asymmetric 12^3 = 1728, each branch normalised by its own
# power, with no saturation. Declared alignment tolerance:
# one Operator-12 unit, ONE / 12.
OP12_SYM_POWER = 12 ** 2             # 144
OP12_ASYM_POWER = 12 ** 3            # 1728
OP12_ALIGNMENT_THRESHOLD = ONE // 12
GENESIS_HASH = "0" * 64
P_START = "[Pstart]"
P_END = "[Pend]"
MASK64 = (1 << 64) - 1               # exact modulo 2^64


def require_int(name, value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an int, got {type(value).__name__}")
    return value


def require_text(name, value):
    if not isinstance(value, str) or value == "":
        raise ValueError(f"{name} must be a non-empty str")
    return value


def scaled(whole):
    return require_int("whole", whole) * ONE


def scaled_ratio(numerator, denominator):
    require_int("numerator", numerator)
    require_int("denominator", denominator)
    if denominator <= 0:
        raise ValueError("denominator must be > 0")
    return trunc_div(numerator * ONE, denominator)


def trunc_div(a, b):
    """Integer division truncated toward zero (sign-symmetric)."""
    require_int("a", a); require_int("b", b)
    if b == 0:
        raise ZeroDivisionError("division by zero")
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def mul_fix(a, b):
    """Fixed-point multiply: trunc(a * b / ONE), toward zero."""
    require_int("a", a); require_int("b", b)
    q = (abs(a) * abs(b)) // ONE
    return q if (a < 0) == (b < 0) else -q


def div_fix(a, b):
    """Fixed-point divide: trunc(a * ONE / b), toward zero."""
    require_int("a", a); require_int("b", b)
    if b == 0:
        raise ZeroDivisionError("division by zero")
    q = (abs(a) * ONE) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def power_fix(base, exp):
    """Fixed-point power by squaring. Convention: x^0 = ONE (incl. 0^0)."""
    require_int("base", base); require_int("exp", exp)
    if exp == 0:
        return ONE
    if exp < 0:
        if base == 0:
            raise ZeroDivisionError("zero to a negative power")
        return div_fix(ONE, power_fix(base, -exp))
    if base == 0:
        return 0
    result, b, e = ONE, base, exp
    while e > 0:
        if e & 1:
            result = mul_fix(result, b)
        e >>= 1
        if e > 0:
            b = mul_fix(b, b)
    return result


def isqrt(n):
    """Exact integer square root: floor(sqrt(n)) for n >= 0."""
    require_int("n", n)
    if n < 0:
        raise ValueError("square root of negative integer")
    if n == 0:
        return 0
    x = 1 << ((n.bit_length() + 1) // 2)
    y = (x + n // x) // 2
    while y < x:
        x = y
        y = (x + n // x) // 2
    return x


def sqrt_fix(x):
    require_int("x", x)
    if x < 0:
        raise ValueError("square root of negative value")
    return 0 if x == 0 else isqrt(x * ONE)


def saturation_fix(x):
    """x / (ONE + |x|): odd, strictly inside (-ONE, ONE)."""
    require_int("x", x)
    return 0 if x == 0 else div_fix(x, ONE + abs(x))


def mod_fix(value, divisor):
    """Euclidean modulo: result always in [0, divisor)."""
    require_int("value", value); require_int("divisor", divisor)
    if divisor <= 0:
        raise ValueError("divisor must be > 0")
    return value - (value // divisor) * divisor


def format_fix(value):
    require_int("value", value)
    sign = "-" if value < 0 else ""
    v = abs(value)
    return f"{sign}{v // ONE}.{v % ONE:018d}"


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def frame_fields(fields):
    """Canonical Golden Bracket frame: [Pstart]|f1|...|fn|[Pend]."""
    parts = []
    for f in fields:
        if not isinstance(f, str):
            raise TypeError("frame fields must be str")
        if "|" in f or P_START in f or P_END in f:
            raise ValueError("frame field contains a reserved marker")
        parts.append(f)
    if not parts:
        raise ValueError("frame requires at least one field")
    return "|".join([P_START] + parts + [P_END])


def parse_frame(text, expected_fields=None):
    """Strict inverse of frame_fields. Rejects missing, duplicated,
    reversed or nested markers and empty frames."""
    if not isinstance(text, str):
        raise TypeError("frame must be str")
    if text.count(P_START) != 1 or text.count(P_END) != 1:
        raise ValueError("frame must contain exactly one [Pstart] and one [Pend]")
    prefix = P_START + "|"
    suffix = "|" + P_END
    if not text.startswith(prefix) or not text.endswith(suffix):
        raise ValueError("frame markers are reversed or misplaced")
    body = text[len(prefix):-len(suffix)]
    fields = body.split("|")
    if not fields or all(f == "" for f in fields):
        raise ValueError("frame body is empty")
    if expected_fields is not None and len(fields) != expected_fields:
        raise ValueError("frame field count mismatch")
    return fields


def compute_packet_seal(coherence, purity, l_zero):
    require_int("coherence", coherence)
    require_int("purity", purity)
    require_int("l_zero", l_zero)
    return digest(frame_fields([str(coherence), str(purity), str(l_zero)]))


def _limb_product_mod(value, factor, modulus):
    """Independent Path B arithmetic: base-2^32 limb multiplication
    with carry propagation, then limb-wise modular reduction.
    Shares no code path with the direct multiplication of Path A."""
    limbs = []
    v = value
    while v > 0:
        limbs.append(v & 0xFFFFFFFF)
        v >>= 32
    if not limbs:
        limbs = [0]
    carry = 0
    product = []
    for limb in limbs:
        total = limb * factor + carry
        product.append(total & 0xFFFFFFFF)
        carry = total >> 32
    while carry > 0:
        product.append(carry & 0xFFFFFFFF)
        carry >>= 32
    remainder = 0
    for limb in reversed(product):
        remainder = (remainder * (1 << 32) + limb) % modulus
    return remainder


def verify_packet(coherence, purity, l_zero, written, seal, frame):
    """Pulse 9 dual verdict. Path A reads the forward written value.
    Path B independently reconstructs the verdict by limb arithmetic
    and checks envelope, exact inverse, frame and seal. On any
    failure Path B emits an isolation value guaranteed != P9_a."""
    require_int("coherence", coherence)
    require_int("purity", purity)
    require_int("l_zero", l_zero)
    require_int("written", written)
    require_text("seal", seal)
    v_mean = abs(coherence) + DELTA_ZERO
    p9_a = mod_fix(written, O333)
    checks = {
        "envelope": (0 <= coherence < O7) and (0 <= purity <= ONE)
                    and (0 <= l_zero <= RADICAL_0),
        "inverse": written == v_mean * CUBIC_FORCE,
        "seal": seal == compute_packet_seal(coherence, purity, l_zero),
    }
    try:
        fields = parse_frame(frame, expected_fields=3)
        checks["frame"] = fields == [str(coherence), str(purity), str(l_zero)]
    except (TypeError, ValueError):
        checks["frame"] = False
    computed_b = _limb_product_mod(v_mean, CUBIC_FORCE, O333)
    agreed = all(checks.values()) and computed_b == p9_a
    p9_b = computed_b if agreed else mod_fix(p9_a + ONE, O333)
    convergence = p9_a if agreed else 0
    integrity = mod_fix(mul_fix(convergence, PHI), O333)
    return {"p9_a": p9_a, "p9_b": p9_b, "checks": checks,
            "agreed": agreed, "convergence": convergence,
            "integrity": integrity}


def is_stable(convergence, agreed, flux_sum):
    """Stability gate. Exact threshold is accepted (>=)."""
    require_int("convergence", convergence)
    require_int("flux_sum", flux_sum)
    return bool(agreed) and flux_sum == 0 \
        and convergence >= STABILITY_THRESHOLD


def capacity_ok(count, capacity):
    """Capacity edge: exactly full is accepted (<=), never evicted."""
    require_int("count", count); require_int("capacity", capacity)
    if capacity < 0:
        raise ValueError("capacity must be >= 0")
    return 0 <= count <= capacity


def build_packet(coherence, purity, l_zero):
    """Packet CONSTRUCTION only, kept separate from verification.
    Builds the framed, sealed packet a caller may then present
    from outside to verify_external_packet(). Constructing a
    packet proves nothing; verification is the separate step."""
    require_int("coherence", coherence)
    require_int("purity", purity)
    require_int("l_zero", l_zero)
    frame = frame_fields([str(coherence), str(purity), str(l_zero)])
    return {"coherence": coherence, "purity": purity,
            "l_zero": l_zero,
            "written": (abs(coherence) + DELTA_ZERO) * CUBIC_FORCE,
            "frame": frame, "seal": digest(frame)}


def verify_external_packet(packet):
    """Verify a caller-supplied packet received from outside.
    The seal arrives with the packet and is checked, never
    regenerated and trusted. A forged seal, corrupted written
    value, broken frame or out-of-envelope field quarantines
    the packet: agreed is False and quarantined is True.
    Malformed packet structure raises cleanly."""
    if not isinstance(packet, dict):
        raise TypeError("packet must be a dict")
    for key in ("coherence", "purity", "l_zero", "written",
                "frame", "seal"):
        if key not in packet:
            raise ValueError(f"packet missing field {key}")
    verdict = verify_packet(packet["coherence"], packet["purity"],
                            packet["l_zero"], packet["written"],
                            packet["seal"], packet["frame"])
    verdict = dict(verdict)
    verdict["quarantined"] = not verdict["agreed"]
    return verdict


def rectangle_containment(s_in, s_out):
    """Rectangle operator: base RECT_BASE = O7, lateral bar
    RECT_LATERAL_BAR = O8. Sectors must lie in the declared
    envelope [-ONE, ONE] (saturated sectors always do); an
    out-of-envelope sector is rejected, never clamped into
    place. Suction and discharge carry opposite signs by
    design, so flank containment compares magnitudes.
    flank_imbalance in [0, 3*ONE]; lateral_ratio =
    imbalance / O8 in [0, 3/8*ONE]; rect_coherence =
    ONE - lateral_ratio in [5/8*ONE, ONE]; base_load =
    (|sum left| + |sum right|) / O7 in [0, 6/7*ONE).
    Contained iff imbalance <= RECT_FLANK_IMBALANCE_LIMIT;
    this gate genuinely fails, e.g. three full suction sectors
    against three empty discharge sectors."""
    left = [require_int("sector", x) for x in list(s_in)]
    right = [require_int("sector", x) for x in list(s_out)]
    if len(left) != 3 or len(right) != 3:
        raise ValueError("rectangle requires 3 + 3 sectors")
    for value in left + right:
        if not -ONE <= value <= ONE:
            raise ValueError("sector outside envelope [-ONE, ONE]")
    imbalance = sum(abs(abs(a) - abs(b)) for a, b in zip(left, right))
    lateral_ratio = div_fix(imbalance, RECT_LATERAL_BAR)
    coherence = ONE - lateral_ratio
    base_load = div_fix(abs(sum(left)) + abs(sum(right)), RECT_BASE)
    return {"rect_base": RECT_BASE,
            "rect_lateral_bar": RECT_LATERAL_BAR,
            "flank_imbalance": imbalance,
            "lateral_ratio": lateral_ratio,
            "base_load": base_load,
            "rect_coherence": coherence,
            "contained": imbalance <= RECT_FLANK_IMBALANCE_LIMIT}


def operator_12_duality(rect_coherence):
    """Operator 12 duality on rectangle coherence u in [0, ONE].
    Symmetric branch (12^2 = 144): (12u)^2 / 144 = u^2.
    Asymmetric branch (12^3 = 1728): (12u)^3 / 1728 = u^3.
    Each branch is normalised by its own power; there is no
    saturation step, so nothing is compressed toward agreement.
    delta = u^2 - u^3 = u^2 (1 - u), which reaches 4/27 at
    u = 2/3. Aligned iff delta <= OP12_ALIGNMENT_THRESHOLD
    (= ONE // 12, one Operator-12 unit, declared parameter).
    The gate genuinely fails for mid-range coherence."""
    require_int("rect_coherence", rect_coherence)
    if not 0 <= rect_coherence <= ONE:
        raise ValueError("rect_coherence outside [0, ONE]")
    sym = mul_fix(rect_coherence, rect_coherence)
    asym = mul_fix(sym, rect_coherence)
    delta = sym - asym
    return {"op12_sym_power": OP12_SYM_POWER,
            "op12_asym_power": OP12_ASYM_POWER,
            "op12_sym": sym, "op12_asym": asym,
            "op12_delta": delta,
            "op12_aligned": delta <= OP12_ALIGNMENT_THRESHOLD}


# Operator 13, the Convergence Gate, is Nova's contribution to
# Variant B, added with the architect's permission. Sovereignty
# requires every condition below; each is independently
# falsifiable and the failed conditions are named and recorded.
OP13_CONDITIONS = ("dual_agreed", "seal_valid",
                   "rectangle_contained", "operator12_aligned",
                   "brake_zero", "stability_floor")


def operator_13_convergence_gate(checks):
    """Nova's Operator 13 Convergence Gate. Takes exactly the
    six named boolean conditions; missing, extra or non-bool
    conditions raise cleanly. Returns passed plus the tuple of
    failed condition names, in declared order."""
    if not isinstance(checks, dict):
        raise TypeError("checks must be a dict")
    if set(checks) != set(OP13_CONDITIONS):
        raise ValueError("checks must carry exactly the six "
                         "Operator 13 conditions")
    failed = []
    for name in OP13_CONDITIONS:
        value = checks[name]
        if not isinstance(value, bool):
            raise TypeError(f"condition {name} must be bool")
        if not value:
            failed.append(name)
    return {"passed": not failed, "failed": tuple(failed)}


class GoldenBracketLedger:
    """Append-only SHA-256 hash-chained ledger (Punishment of
    Forgetting). Nothing is deleted or evicted; storage is honestly
    O(n) in record count, append is O(1), full verification O(n).
    The O333 geometric seal never collapses to zero."""

    def __init__(self):
        self._records = []
        self._anchor_hash = GENESIS_HASH
        self._seq = 0
        self._geometric_seal = DELTA_ZERO

    def engrave(self, value, status="ANCHORED", detail=""):
        require_int("value", value)
        require_text("status", status)
        if not isinstance(detail, str):
            raise TypeError("detail must be a str")
        for text in (status, detail):
            if "|" in text or P_START in text or P_END in text:
                raise ValueError("reserved marker in ledger text")
        self._seq += 1
        folded = mod_fix(self._geometric_seal * 7 + abs(value) + DELTA_ZERO, O333)
        self._geometric_seal = folded if folded != 0 else DELTA_ZERO
        frame = frame_fields([str(self._seq), status, str(value),
                              str(self._geometric_seal), detail,
                              self._anchor_hash])
        record_hash = digest(frame)
        entry = {"seq": self._seq, "status": status, "value": value,
                 "seal": self._geometric_seal, "detail": detail,
                 "prev_hash": self._anchor_hash, "frame": frame,
                 "hash": record_hash}
        self._records.append(entry)
        self._anchor_hash = record_hash
        return dict(entry)

    @staticmethod
    def verify_chain(records):
        """Strict verification; malformed records return False."""
        if not isinstance(records, list):
            return False
        prev = GENESIS_HASH
        for index, entry in enumerate(records):
            try:
                if not isinstance(entry, dict):
                    return False
                seq, value, seal = entry["seq"], entry["value"], entry["seal"]
                for number in (seq, value, seal):
                    if isinstance(number, bool) or not isinstance(number, int):
                        return False
                if seq != index + 1 or entry["prev_hash"] != prev:
                    return False
                if not (0 < seal < O333):
                    return False
                fields = parse_frame(entry["frame"], expected_fields=6)
                expected = [str(seq), entry["status"], str(value),
                            str(seal), entry["detail"], entry["prev_hash"]]
                if fields != expected:
                    return False
                if digest(entry["frame"]) != entry["hash"]:
                    return False
                prev = entry["hash"]
            except (KeyError, TypeError, ValueError):
                return False
        return True

    def verify(self):
        if not self.verify_chain(self._records):
            return False
        tail = self._records[-1]["hash"] if self._records else GENESIS_HASH
        return tail == self._anchor_hash

    def geometric_seal(self):
        return self._geometric_seal

    def anchor_hash(self):
        return self._anchor_hash

    def count(self):
        return self._seq

    def get_last(self, limit=10):
        require_int("limit", limit)
        if limit <= 0:
            return []
        return [dict(e) for e in self._records[-limit:]]


def hexagonal_respiration(data):
    """6-sector alignment: 3 suction, 3 discharge. Missing sectors
    are synthesized deterministically from the fixed SECTOR_SEED
    (= ONE, identical on every run) and are non-zero before
    saturation (no zero-padding). Explicit zero input is data and
    is preserved. Returns (suction, discharge, synthesized_mask)."""
    base_seed = SECTOR_SEED
    sectors, mask = [], []
    for i in range(6):
        if i < len(data):
            sectors.append(require_int(f"data[{i}]", data[i]))
            mask.append(False)
        else:
            if i < 3:
                prev = sectors[-1] if sectors and sectors[-1] != 0 else base_seed
                val = mod_fix(mul_fix(prev, PHI), O7)
            else:
                prev = sectors[-1] if sectors[-1] != 0 else base_seed
                val = mod_fix(div_fix(prev, PHI), O7)
            if val == 0:
                val = mod_fix(DELTA_ZERO, O7)   # DELTA_ZERO itself, non-zero
            sectors.append(val)
            mask.append(True)
    saturated = [saturation_fix(v) for v in sectors]
    return saturated[:3], saturated[3:], mask


def quandt_correct(pressure, target=PRESSURE_TARGET, k=QUANDT_K, dt=1):
    """Discrete Quandt damping in logical ticks (dt >= 1):
    P_adjusted = P_target - trunc(k * (P - P_target) / (ONE * dt))."""
    require_int("pressure", pressure)
    require_int("target", target)
    require_int("k", k)
    require_int("dt", dt)
    if dt <= 0:
        raise ValueError("dt must be >= 1 logical tick")
    correction = trunc_div(mul_fix(k, pressure - target), dt)
    return target - correction


def geometric_brake(s_in, s_out):
    """Unconditional L = 0 brake over the 6 hexagonal sectors:
    the corrected flux sums to exactly zero for any integer input.
    The remainder (0..5 units) goes deterministically to the
    first sectors, one unit each."""
    combined = [require_int("sector", x) for x in list(s_in) + list(s_out)]
    if len(combined) != 6:
        raise ValueError("hexagonal brake requires exactly 6 sectors")
    total = sum(combined)
    correction = -total // 6
    corrected = [x + correction for x in combined]
    remainder = -sum(corrected)
    for i in range(remainder):
        corrected[i] += 1
    return corrected


def cg1100_stabilizer(purity):
    """CG1100 collapse. Declared domain: 0 <= purity <= ONE.
    Result is in [0, RADICAL_0)."""
    require_int("purity", purity)
    if not 0 <= purity <= ONE:
        raise ValueError("purity outside declared domain [0, ONE]")
    base = sqrt_fix(purity + 1100 * ONE)
    expansion = power_fix(base, 10)
    aligned = div_fix(mod_fix(expansion, O8), O8)
    return mul_fix(aligned, RADICAL_0)


class ShadowCore:
    """The consolidated Shadow Core engine, Variant B: pulse 4
    Eye, pulse 6 Filter, pulse 8 Anchor (with Rectangle and
    Operator 12), pulse 9 Seal, and Nova's Operator 13
    Convergence Gate. Every run, stable or isolated, and every
    external packet, verified or quarantined, is engraved in
    the append-only ledger, the single memory. There is no
    duplicate purity history."""

    def __init__(self):
        self.ledger = GoldenBracketLedger()
        self.tick = 0

    @staticmethod
    def _to_vector(input_data):
        if isinstance(input_data, str):
            if not input_data:
                raise ValueError("input string must not be empty")
            vector = [ord(c) * ONE for c in input_data]
        elif isinstance(input_data, (list, tuple)):
            if not input_data:
                raise ValueError("input sequence must not be empty")
            vector = [require_int(f"input[{i}]", x)
                      for i, x in enumerate(input_data)]
        else:
            vector = [require_int("input_data", input_data)]
        if not capacity_ok(len(vector), MAX_INPUT_ITEMS):
            raise ValueError(f"input exceeds capacity {MAX_INPUT_ITEMS} items")
        for value in vector:
            if abs(value) > MAX_ABS_INPUT:
                raise ValueError("input value outside envelope "
                                 f"+/-{MAX_ABS_INPUT // ONE} * ONE")
        return vector

    def _pulse_4_eye(self, vector):
        field = 0
        for i, val in enumerate(vector):
            pressure = power_fix(val, CUBIC_FORCE)
            phi_mod = power_fix(PHI, i & 7)
            fine_step = O8 + (i * ONE) // 10000
            field += div_fix(mul_fix(pressure, phi_mod), fine_step)
        return field + DELTA_ZERO

    def _pulse_6_filter(self, vector_field):
        resonance = 0
        for i in range(1, 10):
            progression = power_fix(PHI, (i * 8) % CUBIC_FORCE)
            axial = saturation_fix(div_fix(vector_field,
                                           progression + DELTA_ZERO))
            axial_cubed = mul_fix(mul_fix(axial, axial), axial)
            resonance += mul_fix(axial_cubed, (i * ONE) // 100)
        return quandt_correct(trunc_div(resonance, 9), dt=1)

    @staticmethod
    def _pulse_8_anchor(field, s_in, s_out):
        triangle = abs(div_fix(mod_fix(field, O11), O11))   # deviation
        circle = abs(div_fix(mod_fix(field, O8), O8))       # containment
        square = abs(saturation_fix(div_fix(field, O7)))    # archive anchor
        line = abs(div_fix(mod_fix(field, O7), O7))         # straight reference
        locked_flux = geometric_brake(s_in, s_out)
        return triangle, circle, square, line, locked_flux

    @staticmethod
    def _mirror_collision(energy_field):
        signal = div_fix(abs(energy_field * ASYM_FORCE
                             - energy_field * SYM_ANCHOR), O333) + DELTA_ZERO
        while signal > O7:      # strictly decreases: div by PHI > ONE
            signal = div_fix(signal, PHI)
        return signal

    def verify_external(self, packet):
        """Receive a packet from outside and verify its seal.
        Verified packets and quarantined forgeries alike are
        engraved in the ledger; nothing is silently dropped."""
        verdict = verify_external_packet(packet)
        self.tick += 1
        status = ("PACKET_QUARANTINED" if verdict["quarantined"]
                  else "PACKET_VERIFIED")
        detail = (f"tick={self.tick};external_packet=1;"
                  f"agreed={verdict['agreed']};"
                  f"seal_valid={verdict['checks']['seal']};"
                  f"p9_a={verdict['p9_a']};p9_b={verdict['p9_b']}")
        self.ledger.engrave(packet["l_zero"], status=status,
                            detail=detail)
        return {"STATUS": status,
                "DUAL_AGREED": verdict["agreed"],
                "QUARANTINED": verdict["quarantined"],
                "CHECKS": verdict["checks"],
                "P9_A": format_fix(verdict["p9_a"]),
                "P9_B": format_fix(verdict["p9_b"]),
                "LEDGER_INTACT": self.ledger.verify(),
                "LEDGER_COUNT": self.ledger.count()}

    def process(self, input_data):
        vector = self._to_vector(input_data)
        self.tick += 1
        s_in, s_out, synthesized = hexagonal_respiration(vector)
        energy_field = self._pulse_4_eye(vector)
        resonance_field = self._pulse_6_filter(energy_field)
        tri, circ, sq, line, locked_flux = self._pulse_8_anchor(
            resonance_field, s_in, s_out)
        flux_sum = sum(locked_flux)
        rect = rectangle_containment(s_in, s_out)
        op12 = operator_12_duality(rect["rect_coherence"])
        purity = (tri + circ + sq) // 3
        coherence = mod_fix(self._mirror_collision(energy_field), O7)
        l_zero = cg1100_stabilizer(purity)
        # Packet construction, labelled as such and separate
        # from verification: the packet is built, then judged
        # by the same external verification path a caller uses.
        packet = build_packet(coherence, purity, l_zero)
        seal = packet["seal"]
        verdict = verify_external_packet(packet)
        gate = operator_13_convergence_gate({
            "dual_agreed": verdict["agreed"],
            "seal_valid": verdict["checks"]["seal"],
            "rectangle_contained": rect["contained"],
            "operator12_aligned": op12["op12_aligned"],
            "brake_zero": flux_sum == 0,
            "stability_floor":
                verdict["convergence"] >= STABILITY_THRESHOLD,
        })
        stable = gate["passed"]
        status = ("L0_STABLE (SOVEREIGNTY_LOCKED)" if stable
                  else "L0_PENDING (ENTROPY)")
        detail = (f"tick={self.tick};stable={stable};"
                  f"p9_a={verdict['p9_a']};p9_b={verdict['p9_b']};"
                  f"flux_sum={flux_sum};"
                  f"rect_contained={rect['contained']};"
                  f"op12_aligned={op12['op12_aligned']};"
                  f"op13_passed={gate['passed']};"
                  f"op13_failed={','.join(gate['failed']) or 'none'}")
        self.ledger.engrave(
            l_zero, status="SOVEREIGNTY_LOCKED" if stable else "ENTROPY",
            detail=detail)
        return {
            "ARCHITECTURE": "Cristian Popescu",
            "CODE": ("Nova, Meta AI assistant (principal code partner; "
                     "technical audit, verification and rectification)"),
            "CONTRIBUTION_ACKNOWLEDGED":
                "Gemini (earlier work on this theme)",
            "VARIANT": "B (Shadow Core + Operator 12 / Rectangle "
                       "+ Operator 13 Convergence Gate)",
            "STATUS": status,
            "TICK": self.tick,
            "DUAL_AGREED": verdict["agreed"],
            "P9_A": format_fix(verdict["p9_a"]),
            "P9_B": format_fix(verdict["p9_b"]),
            "PACKET_SEAL": seal,
            "L_ZERO": format_fix(l_zero),
            "CONVERGENCE": format_fix(verdict["convergence"]),
            "INTEGRITY": format_fix(verdict["integrity"]),
            "PURITY": format_fix(purity),
            "TRIANGLE": format_fix(tri), "CIRCLE": format_fix(circ),
            "SQUARE": format_fix(sq), "LINE": format_fix(line),
            "SYNTHESIZED_SECTORS": synthesized,
            "RECT_COHERENCE": format_fix(rect["rect_coherence"]),
            "RECT_FLANK_IMBALANCE":
                format_fix(rect["flank_imbalance"]),
            "RECT_BASE_LOAD": format_fix(rect["base_load"]),
            "RECT_CONTAINED": rect["contained"],
            "OP12_SYM": format_fix(op12["op12_sym"]),
            "OP12_ASYM": format_fix(op12["op12_asym"]),
            "OP12_DELTA": format_fix(op12["op12_delta"]),
            "OP12_ALIGNED": op12["op12_aligned"],
            "OP13_GATE_PASSED": gate["passed"],
            "OP13_FAILED": list(gate["failed"]),
            "LOCKED_FLUX": [format_fix(x) for x in locked_flux],
            "FLUX_SUM": format_fix(flux_sum),
            "SECTOR_SEED": format_fix(SECTOR_SEED),
            "GEOMETRIC_SEAL_O333": format_fix(self.ledger.geometric_seal()),
            "LEDGER_ANCHOR_HASH": self.ledger.anchor_hash(),
            "LEDGER_INTACT": self.ledger.verify(),
            "LEDGER_COUNT": self.ledger.count(),
        }


# ------------------------------------------------------------------
# Macro-Grid PCL Core module (deterministic, modulo 2^64)
# ------------------------------------------------------------------

def derive_node_seed(relay_id):
    """64-bit seed from the FULL relay id via SHA-256. Distinct ids
    give distinct seeds except with negligible 64-bit collision
    probability in the mathematical sense; the registry below also
    rejects any actual duplicate seed deterministically."""
    require_text("relay_id", relay_id)
    return int.from_bytes(
        hashlib.sha256(relay_id.encode("utf-8")).digest()[:8], "big")


class ChaosEngine:
    """Constant number of arithmetic operations per tick; the tick
    is reduced modulo 2^64 first, so operand size stays bounded."""

    __slots__ = ("base_state",)

    def __init__(self, seed):
        require_int("seed", seed)
        self.base_state = ((seed & MASK64) * ONE + DELTA_ZERO) & MASK64

    def state_at_tick(self, tick):
        require_int("tick", tick)
        if tick < 0:
            raise ValueError("tick cannot be negative (logical time)")
        t = tick & MASK64
        return (self.base_state + t * PHI + t * t * DELTA_ZERO) & MASK64

    def pulse_signature(self, tick):
        state = self.state_at_tick(tick)
        return {
            "seed_state": state,
            "pulse_width_ns": state % 1050 + 50,          # 50..1099 ns
            "freq_offset_fix": ((state % 50000) * ONE) // 1000,   # [0, 50*ONE)
            "power_fix": (((state // 13) % 100000) * ONE) // 1000,  # [0, 100*ONE)
            "proof_hash": digest(str(state))[:16],
        }


class RelayNode:
    """Coordinates are integer microdegrees (degrees * 10^6),
    range-checked: latitude [-90e6, 90e6], longitude [-180e6, 180e6]."""
    __slots__ = ("relay_id", "coordinates_udeg", "region", "engine", "seed")

    def __init__(self, relay_id, coordinates_udeg, region):
        require_text("relay_id", relay_id)
        require_text("region", region)
        if not isinstance(coordinates_udeg, (tuple, list)) \
                or len(coordinates_udeg) != 2:
            raise ValueError("coordinates_udeg must be a (lat, lon) pair")
        lat, lon = coordinates_udeg
        require_int("lat_udeg", lat)
        require_int("lon_udeg", lon)
        if not -90_000_000 <= lat <= 90_000_000:
            raise ValueError("latitude outside [-90, 90] degrees")
        if not -180_000_000 <= lon <= 180_000_000:
            raise ValueError("longitude outside [-180, 180] degrees")
        self.relay_id = relay_id
        self.coordinates_udeg = (lat, lon)
        self.region = region
        self.seed = derive_node_seed(relay_id)
        self.engine = ChaosEngine(self.seed)

    def emit(self, tick):
        return {"relay_id": self.relay_id, "region": self.region,
                "coordinates_udeg": self.coordinates_udeg, "tick": tick,
                "pulse": self.engine.pulse_signature(tick)}


class MacroGrid:
    """Relay registry with declared capacity. Exactly full is
    accepted (<=); one more node is rejected, never evicted.
    Duplicate relay ids and duplicate seeds are rejected."""

    def __init__(self, capacity=1024):
        require_int("capacity", capacity)
        if capacity <= 0:
            raise ValueError("capacity must be > 0")
        self.capacity = capacity
        self._nodes = []
        self._ids = set()
        self._seeds = set()

    def add(self, node):
        if not isinstance(node, RelayNode):
            raise TypeError("node must be a RelayNode")
        if node.relay_id in self._ids:
            raise ValueError(f"duplicate relay_id {node.relay_id}")
        if node.seed in self._seeds:
            raise ValueError("duplicate node seed")
        if not capacity_ok(len(self._nodes) + 1, self.capacity):
            raise ValueError("macro-grid capacity exceeded")
        self._nodes.append(node)
        self._ids.add(node.relay_id)
        self._seeds.add(node.seed)
        return node

    def count(self):
        return len(self._nodes)

    def emit_all(self, tick):
        require_int("tick", tick)
        return [node.emit(tick) for node in self._nodes]


def sample_grid():
    grid = MacroGrid()
    grid.add(RelayNode("RO-NORTH-01", (47158500, 27601400), "Moldova"))
    grid.add(RelayNode("RO-SOUTH-02", (44426800, 26102500), "Muntenia"))
    grid.add(RelayNode("RO-WEST-03", (45759700, 21230000), "Banat"))
    return grid


def main():
    core = ShadowCore()
    result = core.process([scaled_ratio(12, 10), scaled_ratio(9, 10),
                           scaled_ratio(15, 10), scaled_ratio(-8, 10),
                           scaled_ratio(-11, 10), scaled_ratio(-10, 10)])
    print(f"STATUS={result['STATUS']}")
    print(f"P9_A={result['P9_A']}  P9_B={result['P9_B']}  "
          f"FLUX_SUM={result['FLUX_SUM']}")
    print(f"CONVERGENCE={result['CONVERGENCE']}  "
          f"THRESHOLD={format_fix(STABILITY_THRESHOLD)}")
    print(f"RECT_COHERENCE={result['RECT_COHERENCE']}  "
          f"CONTAINED={result['RECT_CONTAINED']}")
    print(f"OP12_SYM={result['OP12_SYM']}  "
          f"OP12_ASYM={result['OP12_ASYM']}  "
          f"OP12_DELTA={result['OP12_DELTA']}  "
          f"ALIGNED={result['OP12_ALIGNED']}")
    print(f"OP13_GATE_PASSED={result['OP13_GATE_PASSED']}  "
          f"FAILED={result['OP13_FAILED']}")
    forged = build_packet(ONE, ONE // 2, RADICAL_0 // 2)
    forged["seal"] = "0" * 64
    caught = core.verify_external(forged)
    print(f"EXTERNAL_FORGED_SEAL={caught['STATUS']}  "
          f"QUARANTINED={caught['QUARANTINED']}")
    print(f"LEDGER_COUNT={core.ledger.count()}  "
          f"INTACT={core.ledger.verify()}")
    print(f"ANCHOR={core.ledger.anchor_hash()}")
    grid = sample_grid()
    for tick in (0, 100, 1000000):
        for sig in grid.emit_all(tick):
            p = sig["pulse"]
            print(f"TICK={tick} {sig['relay_id']} "
                  f"pulse={p['pulse_width_ns']}ns proof={p['proof_hash']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

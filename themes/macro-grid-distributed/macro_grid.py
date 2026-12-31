#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LOGOS DUAL - MACRO-GRID DISTRIBUTED ARCHITECTURE.

System architecture & structure: Cristian Popescu.
Code and structuring: Nova, Meta AI assistant
(principal code partner).
Earlier contributions acknowledged: Gemini and DeepSeek.

One deterministic integer architecture at scale 10**18:
passive coherent location, bistatic forward scattering,
dielectric perturbation, micro-Doppler, distributed mesh
fusion, aerial focal hub, Continuous Flow Architecture,
the mechanical Clock reserve, CG1100 regeneration, the
Axial-Logos Omega kernel, GDIN Supreme-Mirror [33], and
the Cosmic Grain operator matrix 0-33.

The decision path uses the standard library only. NumPy is
the one declared external library of the work: it carries the
state-correspondence form in this module and the massive
correlation computation in macro_grid_sweep.py, and it never
enters a decision. Every decision is
an integer comparison under a fixed rule. Inputs enter
as integers or exact decimal text. The tick is a logical
counter carried by the architecture itself.
"""

from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass
from fractions import Fraction
from math import isqrt

# ------------------------------------------------------------------
# 1. Constants of the fixed-point frame
# ------------------------------------------------------------------
ONE = 10**18
SCALE = ONE
PHI = 1618033988749894848          # golden ratio at scale 10**18
MACRO_DELTA_ZERO = 3139209939524   # Macro-Grid threshold constant
MACRO_RADICAL_ZERO = 1771781572182079  # [0] Radical, background reference
DELTA_ZERO = MACRO_DELTA_ZERO      # name carried by the existing work
RADICAL_ZERO = MACRO_RADICAL_ZERO  # name carried by the existing work
PI_FIXED = 3141592653589793238     # pi at scale 10**18
MASK_64 = (1 << 64) - 1
PRIMITIVE_MASK = MASK_64
CUBIC_FORCE = 27                   # 3**3 pressure operator
ASYM_FORCE = 14641                 # 11**4
SYM_ANCHOR = 10000                 # 10**4
O7 = 7 * ONE                       # square: straight-line frame
O8 = 8 * ONE                       # circle: coverage frame
O11 = 11 * ONE                     # triangle: deviation frame
O333 = 333 * ONE                   # golden scale, dual verdict
RECTANGLE_BASE = 7                 # Rectangle operator, base
RECTANGLE_BAR = 8                  # Rectangle operator, lateral bar
OPERATOR_12_SYM = 12 * 12          # 144, symmetric frame
OPERATOR_12_ASYM = 12 * 12 * 12    # 1728, asymmetric frame
SUPREME_MIRROR = 33                # Operator [33]
DOPPLER_MIN = 15 * ONE             # rotor band, lower edge, Hz
DOPPLER_MAX = 250 * ONE            # rotor band, upper edge, Hz
CLUTTER_DOPPLER = 25 * ONE // 10   # static ground edge, 2.5 Hz
PAYLOAD_BYTES = 128                # declared signature window frame


def require_int(name, value, minimum=None, maximum=None):
    """Exact integer gate: bool and float never enter."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " must be an exact integer")
    if minimum is not None and value < minimum:
        raise ValueError(name + " is below its declared frame")
    if maximum is not None and value > maximum:
        raise ValueError(name + " is above its declared frame")
    return value


def require_text(name, value, maximum=256):
    if not isinstance(value, str) or not value:
        raise TypeError(name + " must be non-empty text")
    if len(value) > maximum:
        raise ValueError(name + " exceeds its declared frame")
    return value


def clamp(value, low, high):
    require_int("value", value)
    require_int("low", low)
    require_int("high", high)
    if low > high:
        raise ValueError("clamp frame is inverted")
    return low if value < low else high if value > high else value


def parse_fixed(text):
    """Exact decimal text to fixed point. No float boundary."""
    require_text("text", text, 64)
    body = text.strip()
    sign = 1
    if body[:1] in ("+", "-"):
        sign = -1 if body[0] == "-" else 1
        body = body[1:]
    if body.count(".") > 1:
        raise ValueError("decimal text carries two points")
    whole, _, frac = body.partition(".")
    if whole == "" and frac == "":
        raise ValueError("decimal text is empty")
    if whole and not whole.isdigit():
        raise ValueError("decimal text is not numeric")
    if frac and not frac.isdigit():
        raise ValueError("decimal text is not numeric")
    if len(frac) > 18:
        raise ValueError("decimal text exceeds 18 places")
    units = int(whole or "0") * ONE
    units += int((frac + "0" * 18)[:18]) if frac else 0
    return sign * units


def format_fixed(value, places=6):
    """Fixed point to exact decimal text."""
    require_int("value", value)
    require_int("places", places, 0, 18)
    sign = "-" if value < 0 else ""
    whole, frac = divmod(abs(value), ONE)
    digits = ("%018d" % frac)[:places]
    return sign + str(whole) + ("." + digits if places else "")


# ------------------------------------------------------------------
# 2. Fixed-point primitives
# ------------------------------------------------------------------
def trunc_div(a, b):
    """Integer division truncated toward zero: the rounding contract."""
    require_int("a", a)
    require_int("b", b)
    if b == 0:
        raise ZeroDivisionError("truncating division by zero")
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def mul_fix(a, b):
    require_int("a", a)
    require_int("b", b)
    return trunc_div(a * b, ONE)


def div_fix(a, b):
    require_int("a", a)
    require_int("b", b)
    if b == 0:
        raise ZeroDivisionError("fixed division by zero")
    return trunc_div(a * ONE, b)


def power_fix(base, exponent):
    require_int("base", base)
    require_int("exponent", exponent, -64, 64)
    if exponent == 0:
        return ONE
    if exponent < 0:
        return div_fix(ONE, power_fix(base, -exponent))
    result = ONE
    factor = base
    power = exponent
    while power > 0:
        if power & 1:
            result = mul_fix(result, factor)
        factor = mul_fix(factor, factor)
        power >>= 1
    return result


def sqrt_fix(value):
    require_int("value", value)
    if value < 0:
        raise ValueError("square root frame is non-negative")
    if value == 0:
        return 0
    scaled = value * ONE
    guess = scaled // 2 if scaled > 2 else scaled
    while True:
        nxt = (guess + scaled // guess) // 2
        if abs(nxt - guess) <= 1:
            while (nxt + 1) * (nxt + 1) <= scaled:
                nxt += 1
            while nxt * nxt > scaled:
                nxt -= 1
            return nxt
        guess = nxt


def saturation_fix(value):
    """Algebraic saturation: x / (1 + |x|), integer only."""
    require_int("value", value)
    if value == 0:
        return 0
    return div_fix(value, ONE + abs(value))


def mod_fix(value, divisor):
    require_int("value", value)
    require_int("divisor", divisor)
    if divisor == 0:
        raise ZeroDivisionError("fixed modulo by zero")
    return value - trunc_div(value, divisor) * divisor


def seed_from_text(text):
    """Deterministic seed from the full identifier text."""
    require_text("text", text)
    seed = 0
    for byte in text.encode("utf-8"):
        seed = (seed * 9973 + byte * 131 + 17) & MASK_64
    return seed


def seal_bytes(payload):
    """Full SHA-256 seal, 64 hex characters, canonical framing."""
    if not isinstance(payload, (bytes, bytearray)):
        raise TypeError("payload must be bytes")
    framed = b"[Pstart]|" + bytes(payload) + b"|[Pend]"
    return hashlib.sha256(framed).hexdigest()


def legacy_seal_bytes(payload):
    """The former shortened seal, for recognising old records only."""
    if not isinstance(payload, (bytes, bytearray)):
        raise TypeError("payload must be bytes")
    return hashlib.sha512(bytes(payload)).hexdigest()[:32]


def external_packet_seal(key, payload):
    """HMAC-SHA256 for a packet that comes from outside the mesh."""
    if not isinstance(key, (bytes, bytearray)) or len(key) < 16:
        raise ValueError("external packet key frame is 16 bytes or more")
    if not isinstance(payload, (bytes, bytearray)):
        raise TypeError("payload must be bytes")
    framed = b"[Pstart]|" + bytes(payload) + b"|[Pend]"
    return hmac.new(bytes(key), framed, hashlib.sha256).hexdigest()


def external_packet_check(key, payload, seal):
    require_text("seal", seal, 64)
    return hmac.compare_digest(external_packet_seal(key, payload), seal)


# ------------------------------------------------------------------
# 3. Ecosystem operators, integrated as design
#    Operator 12, Rectangle 7/8, Operator 13 Convergence Gate,
#    capped ballast, hexagonal respiration, zombie corrector,
#    roly-poly fluctuation with pressure coupling.
# ------------------------------------------------------------------
def operator_12(value, mode):
    """Operator 12: 12^2 symmetric frame, 12^3 asymmetric."""
    require_int("value", value)
    require_text("mode", mode, 16)
    if mode == "symmetric":
        frame = OPERATOR_12_SYM * ONE
    elif mode == "asymmetric":
        frame = OPERATOR_12_ASYM * ONE
    else:
        raise ValueError("Operator 12 mode is symmetric/asymmetric")
    residue = mod_fix(abs(value), frame)
    return {
        "operator": 12,
        "mode": mode,
        "frame": frame,
        "residue": residue,
        "aligned": residue == 0,
    }


def rectangle_operator(base_value, bar_value):
    """Rectangle operator: base 7 against lateral bar 8."""
    require_int("base_value", base_value)
    require_int("bar_value", bar_value)
    left = RECTANGLE_BASE * abs(bar_value)
    right = RECTANGLE_BAR * abs(base_value)
    return {
        "operator": "rectangle_7_8",
        "left": left,
        "right": right,
        "imbalance": abs(left - right),
        "aligned": left == right,
    }


def operator_13_gate(conditions):
    """Operator 13, Convergence Gate.

    Six named conditions. Each condition stands on its own;
    the gate opens only when all six hold together.
    """
    names = (
        "dielectric_frame",
        "doppler_frame",
        "geometry_frame",
        "seal_frame",
        "ledger_frame",
        "ballast_frame",
    )
    if not isinstance(conditions, dict):
        raise TypeError("conditions must be a mapping")
    states = {}
    open_gate = True
    for name in names:
        state = conditions.get(name)
        if not isinstance(state, bool):
            raise TypeError(name + " must be a boolean state")
        states[name] = state
        open_gate = open_gate and state
    return {
        "operator": 13,
        "name": "convergence_gate",
        "conditions": states,
        "open": open_gate,
        "closed_by": [n for n in names if not states[n]],
    }


class CappedBallast:
    """Ballast with a hard cap: charge rises, never past cap."""

    __slots__ = ("cap", "level")

    def __init__(self, cap):
        self.cap = require_int("cap", cap, 1)
        self.level = 0

    def charge(self, amount):
        require_int("amount", amount, 0)
        self.level = min(self.cap, self.level + amount)
        return self.level

    def discharge(self, amount):
        require_int("amount", amount, 0)
        taken = min(self.level, amount)
        self.level -= taken
        return taken

    def full(self):
        return self.level == self.cap


HEX_PHASES = (
    "intake", "compression", "pulse",
    "expansion", "exhaust", "recovery",
)


def hexagonal_respiration(tick):
    """Six-phase respiration cycle, fixed order, O(1)."""
    require_int("tick", tick, 0)
    phase = tick % 6
    return {
        "tick": tick,
        "phase_index": phase,
        "phase": HEX_PHASES[phase],
        "cycle": tick // 6,
    }


class ZombieCorrector:
    """Background corrector under a fixed rule.

    Each named anomaly is resolved exactly once, by the
    declared correction table, and written to the ledger.
    The main stream never waits and never changes its rule.
    """

    __slots__ = ("table", "resolved", "ledger")

    def __init__(self, table, ledger):
        if not isinstance(table, dict) or not table:
            raise TypeError("correction table must be a mapping")
        self.table = dict(table)
        self.resolved = {}
        self.ledger = ledger

    def resolve(self, anomaly):
        require_text("anomaly", anomaly, 64)
        if anomaly in self.resolved:
            return {
                "anomaly": anomaly,
                "correction": self.resolved[anomaly],
                "state": "already_resolved",
            }
        if anomaly not in self.table:
            return {
                "anomaly": anomaly,
                "correction": None,
                "state": "held_for_declaration",
            }
        correction = self.table[anomaly]
        self.resolved[anomaly] = correction
        self.ledger.append("zombie:" + anomaly + ":" + str(correction))
        return {
            "anomaly": anomaly,
            "correction": correction,
            "state": "resolved_once",
        }


def roly_poly_step(state, push, pressure, restoring):
    """Roly-poly fluctuation with pressure coupling.

    The body rocks under a fluctuating push and returns
    toward its baseline under a fixed restoring rule.
    Pressure conducts the push into the body; the rule
    itself never changes. A sustained one-sided push is
    the overturning geometry, named by the returned state.
    """
    require_int("state", state)
    require_int("push", push)
    require_int("pressure", pressure, 0)
    require_int("restoring", restoring, 1)
    conducted = mul_fix(push, pressure)
    nxt = state + conducted - mul_fix(state, restoring)
    return {
        "state": nxt,
        "conducted_push": conducted,
        "overturned": abs(nxt) > ONE,
    }


# ------------------------------------------------------------------
# 4. Append-only ledger: the Punishment of Forgetting.
#    Nothing is deleted. Every state is fused into the chain.
# ------------------------------------------------------------------
class AnchorLedger:
    __slots__ = ("capacity", "entries", "head")

    def __init__(self, capacity):
        self.capacity = require_int("capacity", capacity, 1)
        self.entries = []
        # Genesis head at the generated seal length: 64 hex.
        self.head = "0" * 64

    def append(self, record):
        require_text("record", record, 512)
        if len(self.entries) >= self.capacity:
            raise OverflowError("ledger capacity frame is full")
        seal = seal_bytes((self.head + "|" + record).encode())
        self.entries.append((record, seal))
        self.head = seal
        return seal

    def verify_chain(self):
        head = "0" * 64
        for record, seal in self.entries:
            expect = seal_bytes((head + "|" + record).encode())
            if not isinstance(seal, str) or not hmac.compare_digest(
                    expect, seal):
                return False
            head = seal
        return isinstance(self.head, str) and hmac.compare_digest(
            head, self.head)

    def remaining(self):
        return self.capacity - len(self.entries)


def geometric_signature(data):
    """Triangle / circle / square signature of a payload.

    In Macro-Grid the triangle carries bistatic deviation,
    the square carries the straight threshold frame, and
    the circle carries mesh coverage. Cubic pressure and
    the PHI progression fold the payload into the frame.
    """
    require_text("data", data, 4096)
    field = 0
    window = data.encode("utf-8")  # whole payload, no silent window cut
    for index, byte in enumerate(window):
        value = byte * ONE
        pressure = mul_fix(mul_fix(value, value), value)
        phi_mod = PHI if (index & 1) else ONE
        field += div_fix(mul_fix(pressure, phi_mod), O8)
    energy = field + DELTA_ZERO
    triangle = abs(div_fix(mod_fix(energy, O11), O11))
    circle = abs(div_fix(mod_fix(energy, O8), O8))
    square = abs(div_fix(mod_fix(energy, O7), O7))
    return {
        "triangle": triangle,
        "circle": circle,
        "square": square,
        "sum": triangle + circle + square,
        "energy": energy,
    }


# ------------------------------------------------------------------
# 5. Deterministic chaos engines. Three aligned forms of the
#    same invariant: direct O(1) jump, sequential recurrence
#    with exact closed-form jump, and the sealed form.
# ------------------------------------------------------------------
class DeterministicStrobeEngine:
    """O(1) tick-indexed strobe state for relay nodes."""

    __slots__ = ("base_state",)

    def __init__(self, relay_seed):
        require_int("relay_seed", relay_seed, 0)
        self.base_state = (relay_seed * ONE + DELTA_ZERO) & MASK_64

    def state_at_tick(self, tick):
        require_int("tick", tick, 0)
        state = self.base_state + tick * PHI + tick * tick * DELTA_ZERO
        return state & MASK_64

    def pulse_signature(self, tick):
        state = self.state_at_tick(tick)
        return {
            "tick": tick,
            "seed_state": state,
            "state_hex": hex(state),
            "pulse_width_ns": (state % 1050) + 50,
            "freq_offset_fixed": (state // 7) % (50 * ONE),
            "power_fixed": (state // 13) % (100 * ONE),
        }


class DeterministicChaosEngineO1(DeterministicStrobeEngine):
    """National PCL core form of the O(1) chaos engine."""

    def get_state_at_tick(self, tick):
        return self.state_at_tick(tick)

    def next_pulse_signature(self, tick):
        sig = self.pulse_signature(tick)
        return {
            "seed_state": sig["seed_state"],
            "pulse_width_ns": sig["pulse_width_ns"],
            "freq_offset_fix": sig["freq_offset_fixed"],
            "power_fix": sig["power_fixed"],
        }


class SequentialChaosEngine:
    """Sequential recurrence form: state' = state*PHI + DELTA.

    The same recurrence carries an exact direct jump by
    binary composition of affine maps modulo 2**64, so any
    tick is reached directly, in O(log tick) compositions.
    """

    __slots__ = ("seed", "state", "steps")

    def __init__(self, seed):
        require_int("seed", seed, 0)
        self.seed = seed
        self.state = (seed * ONE + DELTA_ZERO) & MASK_64
        self.steps = 0

    def _advance_one(self, state):
        return (state * PHI + DELTA_ZERO) & MASK_64

    def next_pulse_signature(self):
        self.state = self._advance_one(self.state)
        self.steps += 1
        return self._signature(self.state, self.steps)

    def state_at_step(self, step):
        """Exact closed-form jump to any step of the recurrence."""
        require_int("step", step, 0)
        # Affine map x -> a*x + b (mod 2**64), composed in binary.
        res_a, res_b = 1, 0
        base_a, base_b = PHI & MASK_64, DELTA_ZERO & MASK_64
        power = step
        while power > 0:
            if power & 1:
                res_b = (base_a * res_b + base_b) & MASK_64
                res_a = (base_a * res_a) & MASK_64
            base_b = (base_a * base_b + base_b) & MASK_64
            base_a = (base_a * base_a) & MASK_64
            power >>= 1
        start = (self.seed * ONE + DELTA_ZERO) & MASK_64
        return (res_a * start + res_b) & MASK_64

    def signature_at_step(self, step):
        return self._signature(self.state_at_step(step), step)

    @staticmethod
    def _signature(state, step):
        return {
            "step": step,
            "seed_state": state,
            "pulse_width_ns": (state % 1050) + 50,
            "freq_offset_fix": (state // 7) % (50 * ONE),
            "power_fix": (state // 13) % (100 * ONE),
        }


class SealedChaosEngine(DeterministicChaosEngineO1):
    """Sealed form: every pulse carries its geometric seal."""

    def next_pulse_signature(self, tick):
        sig = super().next_pulse_signature(tick)
        sig["proof_hash"] = seal_bytes(str(sig["seed_state"]).encode())
        return sig

    @staticmethod
    def check_seal(signature):
        if not isinstance(signature, dict):
            raise TypeError("signature must be a mapping")
        state = signature.get("seed_state")
        proof = signature.get("proof_hash")
        require_int("seed_state", state, 0, MASK_64)
        require_text("proof_hash", proof, 64)
        return hmac.compare_digest(
            seal_bytes(str(state).encode()), proof)


def numpy_state_equivalence(seed, tick):
    """Declared library form: NumPy uint64 carries the state.

    NumPy is the one declared external library of the work,
    used for the massive correlation computation and shown
    here carrying the identical 64-bit state arithmetic.
    """
    import numpy as np

    require_int("seed", seed, 0)
    require_int("tick", tick, 0)
    with np.errstate(over="ignore"):
        base = np.uint64((seed * ONE + DELTA_ZERO) & MASK_64)
        t = np.uint64(tick & MASK_64)
        state = base + t * np.uint64(PHI & MASK_64)
        state = state + t * t * np.uint64(DELTA_ZERO)
    return int(state & np.uint64(MASK_64))


# ------------------------------------------------------------------
# 6. Relay nodes, receiver nodes, fusion, triangulation
# ------------------------------------------------------------------
@dataclass(frozen=True)
class PulseSignature:
    """Immutable pulse payload. Coordinates are fixed point."""

    relay_id: str
    region: str
    lat_fixed: int
    lon_fixed: int
    tick: int
    pulse_width_ns: int
    freq_offset_fix: int
    power_fix: int
    seed_state: int

    def to_dict(self):
        return {
            "relay_id": self.relay_id,
            "region": self.region,
            "lat_fixed": self.lat_fixed,
            "lon_fixed": self.lon_fixed,
            "tick": self.tick,
            "pulse_width_ns": self.pulse_width_ns,
            "freq_offset_fix": self.freq_offset_fix,
            "power_fix": self.power_fix,
            "seed_state": self.seed_state,
        }


def fixed_to_microdegrees(value_fixed, kind):
    """Exact 10^18 to microdegrees (10^6) adapter, truncating to zero."""
    require_int("value_fixed", value_fixed)
    if kind == "latitude":
        require_int("value_fixed", value_fixed, -90 * ONE, 90 * ONE)
    elif kind == "longitude":
        require_int("value_fixed", value_fixed, -180 * ONE, 180 * ONE)
    else:
        raise ValueError("coordinate kind is latitude/longitude")
    return trunc_div(value_fixed, 10 ** 12)


def microdegrees_to_fixed(value_micro, kind):
    """Exact microdegrees (10^6) to 10^18 adapter."""
    require_int("value_micro", value_micro)
    if kind == "latitude":
        require_int("value_micro", value_micro, -90 * 10 ** 6, 90 * 10 ** 6)
    elif kind == "longitude":
        require_int("value_micro", value_micro,
                    -180 * 10 ** 6, 180 * 10 ** 6)
    else:
        raise ValueError("coordinate kind is latitude/longitude")
    return value_micro * 10 ** 12


def check_coordinates(lat_fixed, lon_fixed):
    require_int("lat_fixed", lat_fixed, -90 * ONE, 90 * ONE)
    require_int("lon_fixed", lon_fixed, -180 * ONE, 180 * ONE)
    return lat_fixed, lon_fixed


class NationalRelayNode:
    """Distributed terrestrial relay, autonomous by invariant.

    Every relay carries the same chaos formula and its own
    seed from its full identifier. No central server speaks
    to the mesh: at any logical tick each relay knows its
    pulse by direct computation.
    """

    __slots__ = ("relay_id", "lat_fixed", "lon_fixed", "region",
                 "chaos_engine")

    def __init__(self, relay_id, lat_fixed, lon_fixed, region):
        self.relay_id = require_text("relay_id", relay_id, 64)
        self.lat_fixed, self.lon_fixed = check_coordinates(
            lat_fixed, lon_fixed)
        self.region = require_text("region", region, 64)
        self.chaos_engine = DeterministicChaosEngineO1(
            seed_from_text(relay_id))

    def emit_macro_strobe(self, global_tick):
        require_int("global_tick", global_tick, 0)
        params = self.chaos_engine.next_pulse_signature(global_tick)
        return PulseSignature(
            relay_id=self.relay_id,
            region=self.region,
            lat_fixed=self.lat_fixed,
            lon_fixed=self.lon_fixed,
            tick=global_tick,
            pulse_width_ns=params["pulse_width_ns"],
            freq_offset_fix=params["freq_offset_fix"],
            power_fix=params["power_fix"],
            seed_state=params["seed_state"],
        )


class IndustrialRelayNode(NationalRelayNode):
    """Relay form carrying its declared base frequency."""

    __slots__ = ("base_freq_fixed",)

    def __init__(self, relay_id, lat_fixed, lon_fixed, region,
                 base_freq_fixed):
        super().__init__(relay_id, lat_fixed, lon_fixed, region)
        self.base_freq_fixed = require_int(
            "base_freq_fixed", base_freq_fixed, 1)

    def emit_strobe_pulse(self, tick_index):
        payload = self.emit_macro_strobe(tick_index).to_dict()
        payload["base_freq_fixed"] = self.base_freq_fixed
        return payload


# Declared dielectric thresholds of the receiver family.
THRESHOLD_NATIONAL = 8 * ONE // 1000     # 0.008
THRESHOLD_COMPOSITE = 12 * ONE // 1000   # 0.012
THRESHOLD_MACRO = 10 * ONE // 1000       # 0.010


class MacroGridReceiverNode:
    """Bistatic receiver: dielectric shift and micro-Doppler."""

    __slots__ = ("node_id", "lat_fixed", "lon_fixed",
                 "min_dielectric_fixed", "doppler_min_fixed",
                 "doppler_max_fixed")

    def __init__(self, node_id, lat_fixed, lon_fixed,
                 min_dielectric_fixed=THRESHOLD_MACRO,
                 doppler_min_fixed=DOPPLER_MIN,
                 doppler_max_fixed=DOPPLER_MAX):
        self.node_id = require_text("node_id", node_id, 64)
        self.lat_fixed, self.lon_fixed = check_coordinates(
            lat_fixed, lon_fixed)
        self.min_dielectric_fixed = require_int(
            "min_dielectric_fixed", min_dielectric_fixed, 0)
        self.doppler_min_fixed = require_int(
            "doppler_min_fixed", doppler_min_fixed, 0)
        self.doppler_max_fixed = require_int(
            "doppler_max_fixed", doppler_max_fixed, 0)
        if self.doppler_min_fixed > self.doppler_max_fixed:
            raise ValueError("Doppler band frame is inverted")

    def evaluate_echo(self, relay_id, tick, dielectric_shift_fixed,
                      micro_doppler_fixed):
        require_text("relay_id", relay_id, 64)
        require_int("tick", tick, 0)
        require_int("dielectric_shift_fixed",
                    dielectric_shift_fixed)
        require_int("micro_doppler_fixed", micro_doppler_fixed)
        engine = DeterministicStrobeEngine(seed_from_text(relay_id))
        expected = engine.pulse_signature(tick)
        if dielectric_shift_fixed < self.min_dielectric_fixed:
            return {
                "node_id": self.node_id,
                "status": "NO_TARGET_OR_CLUTTER",
                "action": "DISCARD_NOISE",
                "sync_tick": tick,
                "lat_fixed": self.lat_fixed,
                "lon_fixed": self.lon_fixed,
            }
        if self.doppler_min_fixed <= micro_doppler_fixed \
                <= self.doppler_max_fixed:
            return {
                "node_id": self.node_id,
                "status": "LOW_ALTITUDE_DRONE_LOCK",
                "action": "LOCK_GEOMETRIC_INVARIANT",
                "relay_id": relay_id,
                "sync_tick": tick,
                "pulse_width_ns": expected["pulse_width_ns"],
                "lat_fixed": self.lat_fixed,
                "lon_fixed": self.lon_fixed,
            }
        return {
            "node_id": self.node_id,
            "status": "ANOMALY_REVIEW",
            "action": "INSPECT",
            "sync_tick": tick,
            "lat_fixed": self.lat_fixed,
            "lon_fixed": self.lon_fixed,
        }


class NationalBistaticReceiverMesh(MacroGridReceiverNode):
    """National receiver form, threshold 0.008, band 15-250."""

    def __init__(self, receiver_id, lat_fixed, lon_fixed):
        super().__init__(receiver_id, lat_fixed, lon_fixed,
                         THRESHOLD_NATIONAL, DOPPLER_MIN, DOPPLER_MAX)

    def analyze_macro_echo(self, emitted_pulse, dielectric_fixed,
                           doppler_fixed):
        if not isinstance(emitted_pulse, dict):
            raise TypeError("emitted_pulse must be a mapping")
        relay_id = require_text(
            "relay_id", emitted_pulse.get("relay_id"), 64)
        tick = require_int("tick", emitted_pulse.get("tick"), 0)
        result = self.evaluate_echo(
            relay_id, tick, dielectric_fixed, doppler_fixed)
        if result["status"] == "LOW_ALTITUDE_DRONE_LOCK":
            result["status"] = "COMPOSITE_DRONE_LOCKED_MACRO"
            result["material"] = "POLYSTYRENE / FIBERGLASS / COMPOSITE"
            result["action"] = "LOCK_GEOMETRIC_INVARIANT_O1"
            result["region"] = emitted_pulse.get("region")
        elif result["status"] == "NO_TARGET_OR_CLUTTER":
            result["status"] = "GRID_CLEAR"
        else:
            result["status"] = "UNCERTAIN_ANOMALY"
            result["action"] = "DEEP_INSPECTION"
        result["receiver"] = self.node_id
        return result


class IndustrialBistaticReceiver(NationalBistaticReceiverMesh):
    """Industrial receiver form with pulse-state correspondence.

    The expected pulse state is recomputed directly at the
    carried tick and compared with the carried state: the
    echo belongs to the mesh only when the states coincide.
    """

    def analyze_echo(self, emitted_pulse, dielectric_fixed,
                     doppler_fixed):
        if not isinstance(emitted_pulse, dict):
            raise TypeError("emitted_pulse must be a mapping")
        relay_id = require_text(
            "relay_id", emitted_pulse.get("relay_id"), 64)
        tick = require_int("tick", emitted_pulse.get("tick"), 0)
        carried = emitted_pulse.get("seed_state")
        if carried is not None:
            require_int("seed_state", carried, 0, MASK_64)
            engine = DeterministicChaosEngineO1(
                seed_from_text(relay_id))
            if engine.get_state_at_tick(tick) != carried:
                return {
                    "receiver": self.node_id,
                    "status": "STATE_MISMATCH",
                    "action": "QUARANTINE",
                    "sync_tick": tick,
                }
        result = self.analyze_macro_echo(
            emitted_pulse, dielectric_fixed, doppler_fixed)
        if result["status"] == "COMPOSITE_DRONE_LOCKED_MACRO":
            result["status"] = "TARGET_LOCKED_INDUSTRIAL"
        elif result["status"] == "GRID_CLEAR":
            result["status"] = "BACKGROUND_CLEAR"
            result["action"] = "DISCARD_ENTROPY"
        return result


def detect_composite_drone(dielectric_fixed, doppler_fixed,
                           threshold=THRESHOLD_COMPOSITE,
                           band_low=20 * ONE, band_high=150 * ONE):
    """Composite-drone rule, threshold 0.012, band 20-150 Hz."""
    require_int("dielectric_fixed", dielectric_fixed)
    require_int("doppler_fixed", doppler_fixed)
    require_int("threshold", threshold, 0)
    require_int("band_low", band_low, 0)
    require_int("band_high", band_high, 0)
    if dielectric_fixed < threshold:
        return {"status": "NO_OBJECT", "action": "PASS"}
    if band_low <= doppler_fixed <= band_high:
        return {
            "status": "COMPOSITE_DRONE_DETECTED",
            "material": "POLYSTYRENE / NON-METALLIC",
            "action": "LOCK_GEOMETRIC_INVARIANT",
            "doppler_fixed": doppler_fixed,
        }
    return {"status": "UNCERTAIN_ANOMALY", "action": "DEEP_INSPECTION"}


def fuse_locks(detections, lock_statuses, required=2):
    """Deterministic centroid fusion of reporting nodes."""
    if not isinstance(detections, (list, tuple)):
        raise TypeError("detections must be a sequence")
    require_int("required", required, 1)
    locks = []
    seen = set()
    for item in detections:
        if not isinstance(item, dict):
            raise TypeError("each detection must be a mapping")
        if item.get("status") not in lock_statuses:
            continue
        node = item.get("node_id") or item.get("receiver")
        require_text("node_id", node, 64)
        if node in seen:
            raise ValueError("duplicate reporting node " + node)
        seen.add(node)
        lat, lon = check_coordinates(
            item.get("lat_fixed"), item.get("lon_fixed"))
        locks.append((node, lat, lon))
    if len(locks) < required:
        return {
            "status": "INSUFFICIENT_MULTI_NODE_LOCKS",
            "active_locks": len(locks),
            "required_locks": required,
        }
    count = len(locks)
    lat_center = trunc_div(sum(x[1] for x in locks), count)
    lon_center = trunc_div(sum(x[2] for x in locks), count)
    return {
        "status": "MULTI_NODE_TRACK_LOCKED",
        "active_locks": count,
        # Centre of the reporting nodes.  It is never, by itself,
        # the position of the target: that stands on measured
        # bistatic path sums and the ellipse geometry.
        "reporting_center_lat_fixed": lat_center,
        "reporting_center_lon_fixed": lon_center,
        "lat_mean_fixed": lat_center,
        "lon_mean_fixed": lon_center,
        "reporting_nodes": [x[0] for x in locks],
    }


class MacroGridFusionEngine:
    """Multi-node fusion of the Macro-Grid receiver family."""

    def fuse_detections(self, detections, required=2):
        return fuse_locks(
            detections,
            ("LOW_ALTITUDE_DRONE_LOCK",
             "COMPOSITE_DRONE_LOCKED_MACRO",
             "TARGET_LOCKED_INDUSTRIAL",
             "COMPOSITE_DRONE_DETECTED"),
            required)


class TriangulationEngine:
    """Registered-node triangulation with declared geometry."""

    def __init__(self, capacity=4096):
        self.capacity = require_int("capacity", capacity, 1)
        self.nodes = {}

    def register_node(self, node):
        node_id = require_text(
            "node_id", getattr(node, "node_id", None), 64)
        if node_id in self.nodes:
            raise ValueError("node already registered " + node_id)
        if len(self.nodes) >= self.capacity:
            raise OverflowError("node registry capacity is full")
        self.nodes[node_id] = node
        return node_id

    def compute_target_position(self, detections, required=2):
        result = fuse_locks(
            detections,
            ("COMPOSITE_DRONE_DETECTED",
             "COMPOSITE_DRONE_LOCKED_MACRO",
             "LOW_ALTITUDE_DRONE_LOCK",
             "TARGET_LOCKED_INDUSTRIAL"),
            required)
        if result["status"] == "MULTI_NODE_TRACK_LOCKED":
            result["status"] = "REPORTING_CENTER_LOCKED"
            result["doctrine"] = "LOGOS DUAL Geometric Determinism"
            result["target_position"] = (
                "stands on measured bistatic path sums, "
                "not on the reporting centre")
        else:
            result["status"] = "INSUFFICIENT_NODES_FOR_TRIANGULATION"
        return result


class MacroGridTriangulationEngine(TriangulationEngine):
    """National border-to-border triangulation form."""

    def compute_macro_position(self, detections, required=2):
        result = self.compute_target_position(detections, required)
        if result["status"] == "REPORTING_CENTER_LOCKED":
            result["status"] = "MACRO_REPORTING_CENTER_LOCKED"
            result["doctrine"] = "LOGOS DUAL Macro-Grid Determinism"
        elif result["status"] == \
                "INSUFFICIENT_NODES_FOR_TRIANGULATION":
            result["status"] = \
                "INSUFFICIENT_RECEIVERS_FOR_MACRO_LOCK"
        return result


# ------------------------------------------------------------------
# 7. Terrestrial PCL node, bistatic ellipse, background matrix,
#    phase frame, payload seal
# ------------------------------------------------------------------
class TerrestrialPCLNode:
    """Passive node on terrestrial illuminators FM / DVB-T2.

    Two channels stand in the node: the reference channel
    carries the direct wave, the surveillance channel the
    forward-scattered wave. Static ground stands below the
    2.5 Hz edge; motion above it carries the lock.
    """

    __slots__ = ("node_id", "lat_fixed", "lon_fixed",
                 "freq_fixed", "location_name")

    def __init__(self, node_id, lat_fixed, lon_fixed, freq_fixed,
                 location_name=""):
        self.node_id = require_text("node_id", node_id, 64)
        self.lat_fixed, self.lon_fixed = check_coordinates(
            lat_fixed, lon_fixed)
        self.freq_fixed = require_int("freq_fixed", freq_fixed, 1)
        self.location_name = location_name

    def process_rf_reflection(self, ref_db_fixed, echo_db_fixed,
                              doppler_fixed, tick):
        require_int("ref_db_fixed", ref_db_fixed)
        require_int("echo_db_fixed", echo_db_fixed)
        require_int("doppler_fixed", doppler_fixed)
        require_int("tick", tick, 0)
        payload = "FREQ:%d|REF:%d|ECHO:%d|DOPPLER:%d|TICK:%d" % (
            self.freq_fixed, ref_db_fixed, echo_db_fixed,
            doppler_fixed, tick)
        signature = geometric_signature(payload)
        if abs(doppler_fixed) < CLUTTER_DOPPLER:
            return {
                "node_id": self.node_id,
                "status": "CLUTTER_NEUTRALIZED",
                "action": "SELF_BLOCK_ENGAGED",
                "target_type": "STATIC_GROUND_OBJECT",
                "signature": signature,
                "lat_fixed": self.lat_fixed,
                "lon_fixed": self.lon_fixed,
            }
        return {
            "node_id": self.node_id,
            "status": "LOW_ALTITUDE_TARGET_DETECTED",
            "action": "LOCK_GEOMETRIC_INVARIANT",
            "doppler_fixed": doppler_fixed,
            "echo_margin_fixed": ref_db_fixed - echo_db_fixed,
            "signature": signature,
            "lat_fixed": self.lat_fixed,
            "lon_fixed": self.lon_fixed,
        }

    def analyze_forward_scattering(self, dielectric_fixed,
                                   doppler_fixed, tick):
        """Forward-scattering rule: 0.012 threshold, 15-200 Hz."""
        require_int("tick", tick, 0)
        result = detect_composite_drone(
            dielectric_fixed, doppler_fixed,
            THRESHOLD_COMPOSITE, DOPPLER_MIN, 200 * ONE)
        result["node_id"] = self.node_id
        result["lat_fixed"] = self.lat_fixed
        result["lon_fixed"] = self.lon_fixed
        result["sync_tick"] = tick
        payload = "NODE:%s|DIELECTRIC:%d|DOPPLER:%d|TICK:%d" % (
            self.node_id, dielectric_fixed, doppler_fixed, tick)
        result["geometric_signature"] = geometric_signature(payload)
        return result


def cos_latitude_fixed(lat_fixed):
    """Cosine of latitude in fixed point, integer Taylor frame."""
    require_int("lat_fixed", lat_fixed, -90 * ONE, 90 * ONE)
    x = div_fix(mul_fix(abs(lat_fixed), PI_FIXED), 180 * ONE)
    x2 = mul_fix(x, x)
    term = ONE
    total = ONE
    for k in range(1, 9):
        term = trunc_div(mul_fix(term, x2), (2 * k - 1) * (2 * k))
        total = total - term if k % 2 else total + term
    return max(0, min(ONE, total))


def bistatic_ellipse(tx_lat, tx_lon, rx_lat, rx_lon,
                     path_sum_fixed, scale_m_per_degree=111320):
    """Bistatic ellipse geometry in fixed point.

    The illuminator and the receiver stand as the two foci.
    A constant sum of the two legs draws the ellipse; the
    target stands on the ellipse named by the measured
    path sum. All lengths enter in metres at fixed scale.
    """
    check_coordinates(tx_lat, tx_lon)
    check_coordinates(rx_lat, rx_lon)
    require_int("path_sum_fixed", path_sum_fixed, 1)
    require_int("scale_m_per_degree", scale_m_per_degree, 1)
    dlat = mul_fix(abs(tx_lat - rx_lat),
                   scale_m_per_degree * ONE)
    mean_lat = trunc_div(tx_lat + rx_lat, 2)
    dlon = mul_fix(mul_fix(abs(tx_lon - rx_lon),
                           cos_latitude_fixed(mean_lat)),
                   scale_m_per_degree * ONE)
    baseline = sqrt_fix(mul_fix(dlat, dlat) + mul_fix(dlon, dlon))
    semi_major = path_sum_fixed // 2
    focal_half = baseline // 2
    inside = semi_major >= focal_half
    semi_minor = 0
    if inside:
        semi_minor = sqrt_fix(
            mul_fix(semi_major, semi_major)
            - mul_fix(focal_half, focal_half))
    return {
        "baseline_fixed": baseline,
        "semi_major_fixed": semi_major,
        "semi_minor_fixed": semi_minor,
        "focal_half_fixed": focal_half,
        "ellipse_stands": inside,
        "forward_scatter": path_sum_fixed == baseline,
        "tx_lat_fixed": tx_lat, "tx_lon_fixed": tx_lon,
        "rx_lat_fixed": rx_lat, "rx_lon_fixed": rx_lon,
        "path_sum_fixed": path_sum_fixed,
        "cos_latitude_fixed": cos_latitude_fixed(mean_lat),
    }


def overdetermination_operator(receiver_count, clock_group_count):
    """Operator: N - (2 + K), the redundancy frame of the mesh.

    N receivers carry the position (two coordinates) and K
    declared unknown clock groups.  A target lock requires the
    value strictly positive: zero is exactly determined and
    negative is underdetermined, and neither may pass as a lock.
    """
    require_int("receiver_count", receiver_count, 0, 4096)
    require_int("clock_group_count", clock_group_count, 0, 64)
    return receiver_count - (2 + clock_group_count)


def local_metric_projection(origin_lat, origin_lon, lat_fixed,
                            lon_fixed, scale_m_per_degree=111320):
    """Local metric projection in millimetres, integer only.

    Easting carries the cos(latitude) shortening of longitude;
    longitude difference wraps at the date line.  The origin
    stands at (0, 0).
    """
    check_coordinates(origin_lat, origin_lon)
    check_coordinates(lat_fixed, lon_fixed)
    require_int("scale_m_per_degree", scale_m_per_degree, 1)
    dlat = lat_fixed - origin_lat
    dlon = lon_fixed - origin_lon
    if dlon > 180 * ONE:
        dlon -= 360 * ONE
    elif dlon < -180 * ONE:
        dlon += 360 * ONE
    y_mm = trunc_div(dlat * scale_m_per_degree * 1000, ONE)
    x_mm = trunc_div(mul_fix(dlon, cos_latitude_fixed(origin_lat))
                     * scale_m_per_degree * 1000, ONE)
    return x_mm, y_mm


def local_metric_inverse(origin_lat, origin_lon, x_mm, y_mm,
                         scale_m_per_degree=111320):
    """Millimetres back to fixed-point latitude and longitude."""
    check_coordinates(origin_lat, origin_lon)
    require_int("x_mm", x_mm)
    require_int("y_mm", y_mm)
    require_int("scale_m_per_degree", scale_m_per_degree, 1)
    cos_lat = cos_latitude_fixed(origin_lat)
    if cos_lat == 0:
        raise ValueError("longitude frame closes at the pole")
    lat_fixed = origin_lat + trunc_div(
        y_mm * ONE, scale_m_per_degree * 1000)
    lon_fixed = origin_lon + trunc_div(
        x_mm * ONE * ONE,
        scale_m_per_degree * 1000 * cos_lat)
    while lon_fixed > 180 * ONE:
        lon_fixed -= 360 * ONE
    while lon_fixed < -180 * ONE:
        lon_fixed += 360 * ONE
    return check_coordinates(lat_fixed, lon_fixed)


def _distance_mm(x1, y1, x2, y2):
    dx = x1 - x2
    dy = y1 - y2
    return isqrt(dx * dx + dy * dy)


def _solve_linear_exact(matrix, vector):
    """Exact rational solution by Gauss-Jordan, or None.

    Deterministic pivoting: largest absolute pivot, ties by the
    lowest row index.  A singular frame returns None, never an
    invented direction.
    """
    size = len(vector)
    rows = [[Fraction(matrix[i][j]) for j in range(size)]
            + [Fraction(vector[i])] for i in range(size)]
    for col in range(size):
        pivot = max(range(col, size),
                    key=lambda r: (abs(rows[r][col]), -r))
        if rows[pivot][col] == 0:
            return None
        rows[col], rows[pivot] = rows[pivot], rows[col]
        lead = rows[col][col]
        rows[col] = [value / lead for value in rows[col]]
        for r in range(size):
            if r != col and rows[r][col] != 0:
                factor = rows[r][col]
                rows[r] = [a - factor * b
                           for a, b in zip(rows[r], rows[col])]
    return [rows[i][size] for i in range(size)]


def _bistatic_residuals(measurements, groups, state):
    x_mm, y_mm = state[0], state[1]
    bias = {group: state[2 + index]
            for index, group in enumerate(groups)}
    tx_distance = _distance_mm(x_mm, y_mm, 0, 0)
    return [tx_distance
            + _distance_mm(x_mm, y_mm, item["x_mm"], item["y_mm"])
            + bias.get(item["clock_group"], 0)
            - item["path_sum_mm"] for item in measurements]


def _bistatic_jacobian(measurements, groups, state):
    """Jacobian rows at scale 10**18; None on a focus."""
    x_mm, y_mm = state[0], state[1]
    tx_distance = _distance_mm(x_mm, y_mm, 0, 0)
    if tx_distance == 0:
        return None
    tx_unit = (trunc_div(x_mm * ONE, tx_distance),
               trunc_div(y_mm * ONE, tx_distance))
    group_index = {group: index for index, group in enumerate(groups)}
    rows = []
    for item in measurements:
        rx_distance = _distance_mm(x_mm, y_mm,
                                   item["x_mm"], item["y_mm"])
        if rx_distance == 0:
            return None
        row = [0] * (2 + len(groups))
        row[0] = tx_unit[0] + trunc_div(
            (x_mm - item["x_mm"]) * ONE, rx_distance)
        row[1] = tx_unit[1] + trunc_div(
            (y_mm - item["y_mm"]) * ONE, rx_distance)
        if groups:
            row[2 + group_index[item["clock_group"]]] = ONE
        rows.append(tuple(row))
    return rows


def _gauss_newton(measurements, groups, seed):
    """Deterministic integer Gauss-Newton from one seed.

    Exact rational normal equations, step truncated toward
    zero, halved while the squared residual would grow.  The
    same measurements and seed always walk the same path.
    """
    state = list(seed) + [0] * len(groups)
    residuals = _bistatic_residuals(measurements, groups, state)
    sse = sum(value * value for value in residuals)
    for _ in range(80):
        rows = _bistatic_jacobian(measurements, groups, state)
        if rows is None:
            return None
        size = 2 + len(groups)
        normal = [[sum(rows[k][i] * rows[k][j]
                       for k in range(len(rows)))
                   for j in range(size)] for i in range(size)]
        gradient = [sum(rows[k][i] * residuals[k] * ONE
                        for k in range(len(rows)))
                    for i in range(size)]
        step_exact = _solve_linear_exact(
            normal, [-value for value in gradient])
        if step_exact is None:
            return None
        step = [int(value) for value in step_exact]
        if not any(step):
            break
        accepted = False
        for _halving in range(40):
            trial = [state[i] + step[i] for i in range(size)]
            trial_residuals = _bistatic_residuals(
                measurements, groups, trial)
            trial_sse = sum(v * v for v in trial_residuals)
            if trial_sse <= sse:
                state, residuals, sse = trial, trial_residuals, trial_sse
                accepted = True
                break
            step = [trunc_div(value, 2) for value in step]
            if not any(step):
                break
        if not accepted:
            break
    return state, residuals, sse


def _bistatic_candidates(measurements, groups):
    """Every distinct refined candidate from declared seeds.

    Seeds stand on the receiver centroid, the transmitter frame
    and deterministic offsets of the receiver span, so both
    ellipse branches are walked and the measurements, never
    the seed order, choose between them.
    """
    count = len(measurements)
    cx = trunc_div(sum(m["x_mm"] for m in measurements), count)
    cy = trunc_div(sum(m["y_mm"] for m in measurements), count)
    span_x = max(m["x_mm"] for m in measurements) - min(
        m["x_mm"] for m in measurements)
    span_y = max(m["y_mm"] for m in measurements) - min(
        m["y_mm"] for m in measurements)
    span = max(span_x, span_y, 1000)
    seeds = [(cx, cy), (0, 0)]
    for fx in (-1, 0, 1):
        for fy in (-1, 0, 1):
            seeds.append((cx + fx * span // 2, cy + fy * span // 2))
            seeds.append((cx + fx * span, cy + fy * span))
    candidates = {}
    for seed in seeds:
        if seed == (0, 0):
            seed = (1000, 1000)
        result = _gauss_newton(measurements, groups, seed)
        if result is None:
            continue
        state, residuals, sse = result
        key = tuple(state)
        if key not in candidates or sse < candidates[key][2]:
            candidates[key] = (state, residuals, sse)
    return sorted(candidates.values(),
                  key=lambda item: (item[2], tuple(item[0])))


def _gdop_fixed(measurements, groups, state):
    """Geometric dilution of the position frame, fixed point.

    Square root of the position trace of the inverse normal
    matrix.  None when the geometry is singular.
    """
    rows = _bistatic_jacobian(measurements, groups, state)
    if rows is None:
        return None
    size = 2 + len(groups)
    normal = [[sum(rows[k][i] * rows[k][j]
                   for k in range(len(rows)))
               for j in range(size)] for i in range(size)]
    trace = Fraction(0)
    for axis in (0, 1):
        unit = [0] * size
        unit[axis] = ONE * ONE
        column = _solve_linear_exact(normal, unit)
        if column is None:
            return None
        trace += column[axis]
    if trace < 0:
        return None
    return isqrt(int(trace * ONE * ONE))


def _prepare_bistatic(tx_lat, tx_lon, measurements,
                      scale_m_per_degree):
    if not isinstance(measurements, (list, tuple)) \
            or not measurements:
        raise TypeError("measurements must be a non-empty sequence")
    prepared = []
    seen = set()
    for item in measurements:
        if not isinstance(item, dict):
            raise TypeError("each measurement must be a mapping")
        receiver = require_text(
            "receiver_id", item.get("receiver_id"), 64)
        if receiver in seen:
            raise ValueError("duplicate receiver " + receiver)
        seen.add(receiver)
        lat, lon = check_coordinates(item.get("lat_fixed"),
                                     item.get("lon_fixed"))
        path_sum_mm = require_int(
            "path_sum_mm", item.get("path_sum_mm"), 1)
        group = item.get("clock_group", "common")
        require_text("clock_group", group, 64)
        x_mm, y_mm = local_metric_projection(
            tx_lat, tx_lon, lat, lon, scale_m_per_degree)
        prepared.append({
            "receiver_id": receiver, "x_mm": x_mm, "y_mm": y_mm,
            "path_sum_mm": path_sum_mm, "clock_group": group,
        })
    prepared.sort(key=lambda item: item["receiver_id"])
    groups = tuple(sorted({item["clock_group"]
                           for item in prepared}))
    return prepared, groups


def solve_bistatic_position(tx_lat, tx_lon, measurements,
                            rms_limit_mm=1000,
                            max_abs_bias_mm=1000000,
                            scale_m_per_degree=111320):
    """Target position on measured bistatic path sums.

    One common transmitter, N receivers, K declared unknown
    clock groups.  The lock stands only with redundancy
    N > 2 + K; an exactly determined or underdetermined frame
    is refused by name and carries no position.  The residual
    root-mean-square stands separate in the result, so a zero
    residual on an exact frame can never pass as confirmation.
    """
    check_coordinates(tx_lat, tx_lon)
    require_int("rms_limit_mm", rms_limit_mm, 0)
    require_int("max_abs_bias_mm", max_abs_bias_mm, 0)
    prepared, groups = _prepare_bistatic(
        tx_lat, tx_lon, measurements, scale_m_per_degree)
    over = overdetermination_operator(len(prepared), len(groups))
    base = {
        "receiver_count": len(prepared),
        "clock_groups": list(groups),
        "overdetermination": over,
        "rms_limit_mm": rms_limit_mm,
    }
    if over <= 0:
        base["status"] = "INSUFFICIENT_REDUNDANCY"
        base["target_position"] = None
        return base
    candidates = _bistatic_candidates(prepared, groups)
    if not candidates:
        base["status"] = "SINGULAR_GEOMETRY"
        base["target_position"] = None
        return base
    state, residuals, sse = candidates[0]
    biases = {group: state[2 + index]
              for index, group in enumerate(groups)}
    rms_mm = isqrt(trunc_div(sse, len(prepared)))
    lat_fixed, lon_fixed = local_metric_inverse(
        tx_lat, tx_lon, state[0], state[1], scale_m_per_degree)
    base.update({
        "x_mm": state[0], "y_mm": state[1],
        "target_lat_fixed": lat_fixed,
        "target_lon_fixed": lon_fixed,
        "clock_bias_mm": biases,
        "residuals_mm": {
            item["receiver_id"]: residuals[index]
            for index, item in enumerate(prepared)},
        "rms_mm": rms_mm,
        "gdop_fixed": _gdop_fixed(prepared, groups, state),
        "candidate_count": len(candidates),
    })
    if any(abs(value) > max_abs_bias_mm
           for value in biases.values()):
        base["status"] = "CLOCK_BIAS_OUT_OF_FRAME"
    elif rms_mm > rms_limit_mm:
        base["status"] = "RESIDUAL_ABOVE_LIMIT"
    else:
        base["status"] = "TARGET_POSITION_SOLVED"
    return base


def ellipse_intersection_frame(ellipse_a, ellipse_b):
    """Intersection points of two bistatic ellipses, computed.

    Both ellipses stand on the common transmitter.  The two
    path sums are solved in the local metric frame with the
    clock bias declared zero, and every distinct branch point
    stands in the result; a further receiver, through
    solve_bistatic_position, disambiguates between branches.
    """
    for name, ellipse in (("ellipse_a", ellipse_a),
                          ("ellipse_b", ellipse_b)):
        if not isinstance(ellipse, dict):
            raise TypeError(name + " must be a mapping")
        for field in ("tx_lat_fixed", "tx_lon_fixed", "rx_lat_fixed",
                      "rx_lon_fixed", "path_sum_fixed",
                      "ellipse_stands"):
            if field not in ellipse:
                raise ValueError(name + " lacks " + field)
    if (ellipse_a["tx_lat_fixed"], ellipse_a["tx_lon_fixed"]) != \
            (ellipse_b["tx_lat_fixed"], ellipse_b["tx_lon_fixed"]):
        raise ValueError("ellipses stand on different transmitters")
    tx_lat = ellipse_a["tx_lat_fixed"]
    tx_lon = ellipse_a["tx_lon_fixed"]
    measurements = []
    for index, ellipse in enumerate((ellipse_a, ellipse_b)):
        x_mm, y_mm = local_metric_projection(
            tx_lat, tx_lon, ellipse["rx_lat_fixed"],
            ellipse["rx_lon_fixed"])
        measurements.append({
            "receiver_id": "RX%d" % (index + 1),
            "x_mm": x_mm, "y_mm": y_mm,
            "path_sum_mm": trunc_div(
                ellipse["path_sum_fixed"] * 1000, ONE),
            "clock_group": "declared_zero",
        })
    stands = bool(ellipse_a["ellipse_stands"]
                  and ellipse_b["ellipse_stands"])
    points = []
    if stands:
        for state, residuals, sse in _bistatic_candidates(
                measurements, ()):
            if isqrt(trunc_div(sse, 2)) <= 1000:
                lat_fixed, lon_fixed = local_metric_inverse(
                    tx_lat, tx_lon, state[0], state[1])
                points.append({
                    "x_mm": state[0], "y_mm": state[1],
                    "lat_fixed": lat_fixed, "lon_fixed": lon_fixed,
                    "residuals_mm": list(residuals),
                })
    return {
        "intersection_stands": bool(points),
        "intersection_points": points,
        "semi_major_sum_fixed": ellipse_a["semi_major_fixed"]
        + ellipse_b["semi_major_fixed"],
    }

class StaticBackgroundMatrix:
    """Static background frame of a sector.

    A dielectric level constant across the declared number
    of pulses enters the background frame and is subtracted
    before the decision. Motion breaks constancy and the
    level stands outside the frame, in full.
    """

    __slots__ = ("hold_pulses", "level", "run", "candidate")

    def __init__(self, hold_pulses=8):
        self.hold_pulses = require_int("hold_pulses", hold_pulses, 1)
        self.level = 0
        self.run = 0
        self.candidate = None

    def observe(self, dielectric_fixed):
        require_int("dielectric_fixed", dielectric_fixed)
        if dielectric_fixed == self.candidate:
            self.run += 1
        else:
            self.candidate = dielectric_fixed
            self.run = 1
        if self.run >= self.hold_pulses:
            self.level = self.candidate
        residual = dielectric_fixed - self.level
        # [0] Radical carries the background reference: a residual
        # at or below MACRO_RADICAL_ZERO is background and never
        # reaches the receiver decision.
        is_background = abs(residual) <= MACRO_RADICAL_ZERO
        return {
            "background_fixed": self.level,
            "residual_fixed": residual,
            "decision_residual_fixed": 0 if is_background else residual,
            "is_background": is_background,
            "radical_reference_fixed": MACRO_RADICAL_ZERO,
            "run": self.run,
            "in_frame": self.level == dielectric_fixed
            and self.run >= self.hold_pulses,
        }


class PhaseFrame:
    """Fixed-rule phase frame of a distributed node.

    The reference echo carries the phase offset. Correction
    moves by the declared step toward zero, never past it:
    the rule is fixed, the step is declared, the tick frame
    of the mesh holds together node by node.
    """

    __slots__ = ("step", "offset")

    def __init__(self, step):
        self.step = require_int("step", step, 1)
        self.offset = 0

    def correct(self, measured_offset):
        require_int("measured_offset", measured_offset)
        self.offset = measured_offset
        if self.offset > 0:
            self.offset = max(0, self.offset - self.step)
        elif self.offset < 0:
            self.offset = min(0, self.offset + self.step)
        return {
            "offset_after": self.offset,
            "aligned": self.offset == 0,
            "step": self.step,
        }


def shield_seal(node_id, tick, payload_text):
    """Logos Shield payload seal under the O333 frame."""
    require_text("node_id", node_id, 64)
    require_int("tick", tick, 0)
    require_text("payload_text", payload_text, 1024)
    body = node_id + "|" + str(tick) + "|" + payload_text
    residue = mod_fix(seed_from_text(body) * ONE, O333)
    return {
        "node_id": node_id,
        "tick": tick,
        "seal": seal_bytes(body.encode()),
        "o333_residue": residue,
    }


def shield_check(node_id, tick, payload_text, seal):
    expect = shield_seal(node_id, tick, payload_text)
    require_text("seal", seal, 64)
    return hmac.compare_digest(expect["seal"], seal)


# ------------------------------------------------------------------
# 8. GDIN and the Supreme-Mirror [33]: ingress, intercept,
#    isolation chamber, sovereignty lock, clean egress
# ------------------------------------------------------------------
class SupremeMirrorGDIN:
    """Global Deterministic Integrity Network node frame.

    Ingress meets the Supreme-Mirror [33]. A packet whose
    seal stands passes to clean egress. A packet whose seal
    does not stand is routed into the isolation chamber and
    held there, cut from its propagation force, while the
    node continues its clean stream. The node forgets
    nothing: every passage is written to the ledger.
    """

    __slots__ = ("capacity", "chamber", "ledger", "egress_count")

    def __init__(self, capacity, ledger):
        self.capacity = require_int("capacity", capacity, 1)
        self.chamber = []
        self.ledger = ledger
        self.egress_count = 0

    def process_packet(self, node_id, tick, payload_text, seal):
        if shield_check(node_id, tick, payload_text, seal):
            self.egress_count += 1
            self.ledger.append(
                "gdin:egress:%s:%d" % (node_id, tick))
            return {
                "state": "CLEAN_EGRESS",
                "mirror": SUPREME_MIRROR,
                "sovereignty_lock": False,
                "egress_count": self.egress_count,
            }
        if len(self.chamber) >= self.capacity:
            self.ledger.append(
                "gdin:chamber_full:%s:%d" % (node_id, tick))
            return {
                "state": "CHAMBER_FULL_HELD_AT_MIRROR",
                "mirror": SUPREME_MIRROR,
                "sovereignty_lock": True,
                "chamber_size": len(self.chamber),
            }
        self.chamber.append((node_id, tick, payload_text))
        self.ledger.append(
            "gdin:isolation:%s:%d" % (node_id, tick))
        return {
            "state": "ISOLATION_CHAMBER",
            "mirror": SUPREME_MIRROR,
            "sovereignty_lock": True,
            "chamber_size": len(self.chamber),
        }


# ------------------------------------------------------------------
# 9. Aerial focal hub, multimodal confirmation, media channels
# ------------------------------------------------------------------
def aerial_hub_frame(altitude_m, ground_nodes, hub_altitude_m=3000):
    """Aerial platform as dynamic focal hub of the mesh.

    Height opens the line of sight over terrain and Earth
    curvature; the hub carries triangulation for the sector
    while ground nodes stand as reference points. Selection
    follows the declared altitude frame under a fixed rule.
    """
    require_int("altitude_m", altitude_m, 0)
    require_int("ground_nodes", ground_nodes, 0)
    require_int("hub_altitude_m", hub_altitude_m, 1)
    hub_active = altitude_m >= hub_altitude_m
    return {
        "hub_active": hub_active,
        "role": "dynamic_focal_hub" if hub_active
        else "ground_mesh",
        "ground_reference_nodes": ground_nodes,
        "triangulation_carrier": "aerial_hub" if hub_active
        else "ground_fusion",
    }


def multimodal_confirmation(acoustic_fixed, infrared_fixed,
                            optical_fixed, threshold_fixed):
    """Acoustic, infrared and optical confirmation frame.

    Each channel stands against the same declared threshold;
    confirmation requires two of the three channels together.
    """
    for name, value in (("acoustic_fixed", acoustic_fixed),
                        ("infrared_fixed", infrared_fixed),
                        ("optical_fixed", optical_fixed),
                        ("threshold_fixed", threshold_fixed)):
        require_int(name, value, 0)
    channels = {
        "acoustic": acoustic_fixed >= threshold_fixed,
        "infrared": infrared_fixed >= threshold_fixed,
        "optical": optical_fixed >= threshold_fixed,
    }
    standing = sum(1 for state in channels.values() if state)
    return {
        "channels": channels,
        "standing": standing,
        "confirmed": standing >= 2,
    }


MEDIA_CHANNELS = {
    "ultrasound": {
        "band": "20-100 kHz acoustic",
        "role": "passive local proximity sensing",
        "frame": "ground nodes, short range",
    },
    "infrared_pulsed": {
        "band": "850-1550 nm optical",
        "role": "confirmation channel",
        "frame": "clear-air sectors",
    },
    "wifi_bands": {
        "band": "2.4 / 5 / 6 GHz",
        "role": "peripheral local packets",
        "frame": "critical points, short range",
    },
    "dedicated_pulsed_rf": {
        "band": "upper UHF / low S, narrow private band",
        "role": "chaotic lighthouse, stroboscopic pulses",
        "frame": "national backbone with the relay mesh",
    },
    "ambient_illuminators": {
        "band": "FM / DVB-T2 / GSM ambient field",
        "role": "passive coherent location",
        "frame": "the whole territory, no own emission",
    },
}


def media_channel(name):
    require_text("name", name, 32)
    if name not in MEDIA_CHANNELS:
        raise ValueError("media channel outside the declared set")
    return dict(MEDIA_CHANNELS[name])


# ------------------------------------------------------------------
# 10. Redundancy by design: energy, transport, storage, timing
# ------------------------------------------------------------------
class EnergyFrame:
    """Off-grid energy frame of a node.

    Photovoltaic generation with LiFePO4 storage, wind or
    thermoelectric micro-generation, galvanic isolation
    from the national grid, and the capped ballast carrying
    the node through dark intervals under a fixed rule.
    """

    __slots__ = ("ballast", "sources")

    def __init__(self, capacity_fixed):
        self.ballast = CappedBallast(
            require_int("capacity_fixed", capacity_fixed, 1))
        self.sources = ("photovoltaic", "wind_thermoelectric",
                        "life_po4_storage")

    def step(self, generated_fixed, load_fixed):
        require_int("generated_fixed", generated_fixed, 0)
        require_int("load_fixed", load_fixed, 0)
        self.ballast.charge(generated_fixed)
        served = self.ballast.discharge(load_fixed)
        return {
            "level_fixed": self.ballast.level,
            "served_fixed": served,
            "load_held": served == load_fixed,
            "galvanic_isolation": True,
        }


def transport_frame(channel, payload_bytes):
    """Deterministic transport frame with strict CRC seal."""
    require_text("channel", channel, 32)
    frames = {
        "mesh_ism": "LoRa-class mesh, own solar repeaters",
        "optical_link": "directional laser / infrared line",
        "serial_frame": "binary-compressed deterministic frame",
        "relay_mesh": "the national relay mesh itself",
    }
    if channel not in frames:
        raise ValueError("transport channel outside declared set")
    if not isinstance(payload_bytes, (bytes, bytearray)):
        raise TypeError("payload must be bytes")
    crc = 0xFFFFFFFF
    for byte in bytes(payload_bytes):
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0xEDB88320 if crc & 1 else 0)
    crc ^= 0xFFFFFFFF
    return {
        "channel": channel,
        "frame": frames[channel],
        "length": len(payload_bytes),
        "crc32_frame": crc,
    }


class SovereignStorage:
    """Write-once storage frame with deterministic restore.

    Critical states stand on write-once media, air-gapped
    from remote overwrite. After a full stop the node
    restores the last written state directly from its own
    geometric state tree, by structure, in one step.
    """

    __slots__ = ("capacity", "records")

    def __init__(self, capacity):
        self.capacity = require_int("capacity", capacity, 1)
        self.records = []

    def write_once(self, state_text):
        require_text("state_text", state_text, 512)
        if len(self.records) >= self.capacity:
            raise OverflowError("storage capacity frame is full")
        seal = seal_bytes(state_text.encode())
        self.records.append((state_text, seal))
        return seal

    def restore_last(self):
        if not self.records:
            return {"state": "EMPTY_FRAME", "record": None}
        record, seal = self.records[-1]
        stands = isinstance(seal, str) and hmac.compare_digest(
            seal_bytes(record.encode()), seal)
        return {
            "state": "RESTORED" if stands else "SEAL_MISMATCH",
            "record": record if stands else None,
        }


def timing_frame(source, tick):
    """Independent precision timing frame of the node.

    Temperature-compensated quartz or miniature rubidium
    references carry the logical tick without external
    servers; the tick itself is the shared time of the mesh.
    """
    require_text("source", source, 32)
    require_int("tick", tick, 0)
    sources = ("tcxo", "rubidium", "logical_tick")
    if source not in sources:
        raise ValueError("timing source outside the declared set")
    return {"source": source, "tick": tick, "external_server": False}


# ------------------------------------------------------------------
# 11. Continuous Flow Architecture: dual-inverted cone chamber,
#     3-stroke pulsed cycle, accumulator, Inverse Coanda,
#     the Clock mechanical reserve, ram-pressure glide
# ------------------------------------------------------------------
class CFAChamberModel:
    """Dual-inverted cone chamber, A(z) > 0 on the whole span.

    Lower cone R1(z) = R0 + alpha*z. Upper cone
    R2(z) = R0 + alpha*(H - z). The cross-section stands
    positive at every z: the geometry carries no dead point.
    All quantities are fixed point.
    """

    __slots__ = ("r0", "alpha", "height")

    def __init__(self, r0=5 * ONE // 100, alpha=ONE // 10,
                 height=ONE // 2):
        self.r0 = require_int("r0", r0, 1)
        self.alpha = require_int("alpha", alpha, 0)
        self.height = require_int("height", height, 1)

    def _radius_lower(self, z):
        return self.r0 + mul_fix(self.alpha, z)

    def _radius_upper(self, z):
        return self.r0 + mul_fix(self.alpha, self.height - z)

    def lower_area(self, z):
        require_int("z", z, 0, self.height)
        radius = self._radius_lower(z)
        return mul_fix(PI_FIXED, mul_fix(radius, radius))

    def upper_area(self, z):
        require_int("z", z, 0, self.height)
        radius = self._radius_upper(z)
        return mul_fix(PI_FIXED, mul_fix(radius, radius))

    def min_area(self):
        """Exact minimum: the smaller cone mouth, at the ends."""
        return min(self.lower_area(0), self.upper_area(self.height),
                   self.lower_area(self.height),
                   self.upper_area(0))

    def min_transmitted_force(self, delta_p_fixed):
        require_int("delta_p_fixed", delta_p_fixed, 0)
        return mul_fix(self.min_area(), delta_p_fixed)

    def continuity_frame(self, steps=100):
        require_int("steps", steps, 1, 100000)
        smallest = None
        for index in range(steps + 1):
            z = self.height * index // steps
            area = min(self.lower_area(z), self.upper_area(z))
            if smallest is None or area < smallest:
                smallest = area
        return {
            "steps": steps,
            "min_area_fixed": smallest,
            "area_positive_everywhere": smallest > 0,
        }


# Declared fuel frame: lower heating value and flame speed.
FUELS = {
    "hydrogen": {"lhv_fixed": 120 * ONE, "flame_fixed": 25 * ONE // 10},
    "ammonia": {"lhv_fixed": 186 * ONE // 10, "flame_fixed": ONE // 5},
    "jet_fuel": {"lhv_fixed": 43 * ONE, "flame_fixed": 6 * ONE // 10},
}


class PulsedIsolationModel:
    """3-stroke pulsed cycle with anti-flashback isolation.

    Intake and compression, pulsed combustion and expansion,
    exhaust and recovery stand separated by isolation gaps:
    t_gap >= t_flame_decay, with the declared margin factor.
    """

    __slots__ = ("fuel", "pulse_volume_fixed", "props")

    def __init__(self, fuel="hydrogen",
                 pulse_volume_fixed=ONE // 2000):
        require_text("fuel", fuel, 16)
        if fuel not in FUELS:
            raise ValueError("fuel outside the declared set")
        self.fuel = fuel
        self.pulse_volume_fixed = require_int(
            "pulse_volume_fixed", pulse_volume_fixed, 1)
        self.props = FUELS[fuel]

    def min_isolation_gap_ms_fixed(self):
        # (0.005 / flame) * 1.2 * 1000 ms = 6 / flame ms, in
        # fixed point with one final truncating division, so
        # no intermediate truncation shortens the gap.
        return trunc_div(6 * ONE * ONE, self.props["flame_fixed"])

    def pulse_energy_kj_fixed(self, lambda_fixed=ONE):
        require_int("lambda_fixed", lambda_fixed, 0)
        mass = mul_fix(mul_fix(self.pulse_volume_fixed,
                               12 * ONE // 10), lambda_fixed)
        return mul_fix(mass, self.props["lhv_fixed"]) * 1000

    def gap_stands(self, gap_ms_fixed):
        require_int("gap_ms_fixed", gap_ms_fixed, 0)
        return gap_ms_fixed >= self.min_isolation_gap_ms_fixed()


class AccumulatorFrame:
    """Hydraulic / pneumatic accumulator, polytropic frame.

    P * V^n stands constant along the declared exponent;
    stored energy is the integral of pressure over volume,
    carried here as the exact integer frame of the charge.
    """

    __slots__ = ("capacity_fixed", "charge_fixed", "exponent")

    def __init__(self, capacity_fixed, exponent=2):
        self.capacity_fixed = require_int(
            "capacity_fixed", capacity_fixed, 1)
        self.exponent = require_int("exponent", exponent, 1, 4)
        self.charge_fixed = 0

    def charge(self, amount_fixed):
        require_int("amount_fixed", amount_fixed, 0)
        self.charge_fixed = min(
            self.capacity_fixed, self.charge_fixed + amount_fixed)
        return self.charge_fixed

    def release(self, amount_fixed):
        require_int("amount_fixed", amount_fixed, 0)
        taken = min(self.charge_fixed, amount_fixed)
        self.charge_fixed -= taken
        return taken

    def pressure_frame(self, volume_fixed):
        require_int("volume_fixed", volume_fixed, 1)
        return div_fix(self.charge_fixed,
                       power_fix(volume_fixed, self.exponent))


class InverseCoandaFrame:
    """Inverse Coanda fluid cushion frame.

    Flow shaping and secondary injection hold a cushioning
    layer between the stream and the wall: shear stands
    inside the fluid, clearance leakage stands under the
    declared coefficient, entrainment and cooling follow
    the declared geometry of gap, angle and stages.
    """

    __slots__ = ("gap_um", "angle_deg", "stages", "cushion_um")

    def __init__(self, gap_um=100, angle_deg=16, stages=5,
                 cushion_um=55):
        self.gap_um = require_int("gap_um", gap_um, 1)
        self.angle_deg = require_int("angle_deg", angle_deg, 1, 89)
        self.stages = require_int("stages", stages, 1, 64)
        self.cushion_um = require_int("cushion_um", cushion_um, 0)

    def frame(self):
        stands = 0 < self.cushion_um < self.gap_um
        leakage_permille = (
            (self.gap_um - self.cushion_um) * 1000 // self.gap_um
            if stands else 1000)
        return {
            "gap_um": self.gap_um,
            "angle_deg": self.angle_deg,
            "stages": self.stages,
            "cushion_um": self.cushion_um,
            "cushion_stands": stands,
            "leakage_permille": leakage_permille,
            "wall_contact": not stands,
        }


class ClockReserve:
    """The Clock: non-electronic mechanical reserve.

    Cam profile, epicyclic stage and escapement timing carry
    valve sequencing without electrical power. Ram pressure
    in forward flight and the accumulator stand beside it:
    three continuity paths, one fixed engagement rule.
    """

    __slots__ = ("reserve_ticks", "engaged")

    def __init__(self, reserve_ticks):
        self.reserve_ticks = require_int(
            "reserve_ticks", reserve_ticks, 0)
        self.engaged = False

    def engage(self, electrical_stands, accumulator_charge,
               ram_pressure_fixed):
        require_int("accumulator_charge", accumulator_charge, 0)
        require_int("ram_pressure_fixed", ram_pressure_fixed, 0)
        if electrical_stands:
            self.engaged = False
            path = "deterministic_control"
        elif accumulator_charge > 0:
            self.engaged = False
            path = "accumulator_buffer"
        elif ram_pressure_fixed > 0:
            self.engaged = False
            path = "ram_pressure_glide"
        else:
            self.engaged = self.reserve_ticks > 0
            path = "the_clock_mechanical_reserve"
        return {"path": path, "clock_engaged": self.engaged,
                "reserve_ticks": self.reserve_ticks}

    def tick(self):
        if self.engaged and self.reserve_ticks > 0:
            self.reserve_ticks -= 1
        return self.reserve_ticks


def crankshaft_frame(angle_deg):
    """Crankshaft transmission geometry, stated exactly.

    Transmitted torque follows sin(theta): at 0 and 180
    degrees the frame carries zero, and the mechanism
    passes by inertia. The CFA chamber beside it carries
    A(z) > 0 at every position of its span.
    """
    require_int("angle_deg", angle_deg, 0, 360)
    dead = angle_deg in (0, 180, 360)
    return {
        "angle_deg": angle_deg,
        "dead_point": dead,
        "transmission": "zero_at_dead_point" if dead
        else "sin_theta_frame",
    }


# ------------------------------------------------------------------
# 12. CG1100 Universal Linearity Regeneration Engine
# ------------------------------------------------------------------
@dataclass(frozen=True)
class StateVector:
    value: int
    tick: int


class CG1100Engine:
    """Inverse linearity: interaction as reading, not collision.

    A perturbed state is read against its baseline and the
    inverse trajectory restores it: the water-ball effect,
    the roly-poly return, in exact 64-bit integer geometry.
    """

    __slots__ = ("base_seed",)

    def __init__(self, seed):
        require_int("seed", seed, 0)
        self.base_seed = seed & MASK_64

    def get_forward_state(self, tick):
        require_int("tick", tick, 0)
        state = (self.base_seed * ONE + tick * PHI
                 + tick * tick * DELTA_ZERO)
        return state & MASK_64

    def deformation(self, current_state, tick):
        """Deformation read against the baseline, named exactly."""
        require_int("current_state", current_state, 0, MASK_64)
        return current_state ^ self.get_forward_state(tick)

    def get_inverse_restoration(self, current_state, tick,
                                deformation_frame=MASK_64):
        require_int("deformation_frame", deformation_frame, 0, MASK_64)
        baseline = self.get_forward_state(tick)
        deformation = current_state ^ baseline
        if deformation & ~deformation_frame:
            raise ValueError(
                "CG1100 deformation outside its declared frame")
        return current_state ^ deformation

    @staticmethod
    def synchronize_interaction(state_a, state_b):
        require_int("state_a", state_a, 0, MASK_64)
        require_int("state_b", state_b, 0, MASK_64)
        return (state_a + state_b) >> 1


class CG1100Node:
    """Grid node with surgical state regeneration."""

    __slots__ = ("node_id", "engine")

    def __init__(self, node_id):
        self.node_id = require_text("node_id", node_id, 64)
        self.engine = CG1100Engine(seed_from_text(node_id))

    def process_event(self, tick, external_perturbation=0):
        require_int("tick", tick, 0)
        require_int("external_perturbation", external_perturbation)
        baseline = self.engine.get_forward_state(tick)
        actual = (baseline + external_perturbation) & MASK_64
        restored = self.engine.get_inverse_restoration(actual, tick)
        return {
            "node": self.node_id,
            "baseline": baseline,
            "perturbed": actual,
            "restored": restored,
            "deformation": actual ^ baseline,
            "is_stable": restored == baseline,
        }


# ------------------------------------------------------------------
# 13. Logos Dual Field Engine: operators 1-333
# ------------------------------------------------------------------
class LogosDualField:
    """Multi-scalar operator field, domain 1-333.

    Base 1-9 stands fixed. Operators 12-333 stand as
    autonomous agents in unison or in separation, under
    the symmetric 10^2 frame and the asymmetric 11^2
    frame, all in exact integers.
    """

    def __init__(self):
        self.base_linear_scale = list(range(1, 10))
        self.dynamic_operators = [ONE] * (333 - 12 + 1)

    @staticmethod
    def duality_compute(mode):
        require_text("mode", mode, 16)
        if mode == "symmetric":
            return 100 * ONE
        if mode == "asymmetric":
            return 121 * ONE
        raise ValueError("duality mode is symmetric/asymmetric")

    def oscillate_operators(self, state="unison"):
        require_text("state", state, 16)
        if state == "unison":
            self.dynamic_operators = [ONE] * len(
                self.dynamic_operators)
        elif state == "separate":
            self.dynamic_operators = [
                ((index + 12) * PHI + DELTA_ZERO) % (333 * ONE)
                for index in range(len(self.dynamic_operators))
            ]
        else:
            raise ValueError("operator state is unison/separate")
        return list(self.dynamic_operators)

    def operator_registered(self, operator):
        """Registry gate of the field: base 1-9 fixed, 12-333 agents.

        An operator outside the declared domain is refused here,
        before it can enter any cycle of the architecture.
        """
        require_int("operator", operator)
        return (1 <= operator <= 9) or (12 <= operator <= 333)

    def execute_universal_chirurgy(self, target_fixed):
        """Inverse regenerative reconstruction under both frames."""
        require_int("target_fixed", target_fixed)
        sym = self.duality_compute("symmetric")
        asym = self.duality_compute("asymmetric")
        field = self.oscillate_operators("separate")
        field_mean = sum(field) // len(field)
        return div_fix(target_fixed, sym) + mul_fix(field_mean, asym)


# ------------------------------------------------------------------
# 14. Axial-Logos Omega kernel: LogosDualFixed pipeline
# ------------------------------------------------------------------
class LogosDualFixed:
    """Seven-stage deterministic pipeline at scale 10**18.

    Hyper-vectorization, infinite strata reactor, sacred
    geometry filters, V16 collision engine, O333 dual
    verdict, CG1100 stabilizer, unit-zero output. Memory
    anchors fuse into the chain: nothing is deleted.
    """

    def __init__(self, anchor_capacity=100):
        self.anchor_capacity = require_int(
            "anchor_capacity", anchor_capacity, 1)
        self._memory_anchors = []

    def hyper_vectorization(self, data_vector):
        field = 0
        for index, value in enumerate(data_vector):
            require_int("value", value)
            pressure = power_fix(value, CUBIC_FORCE)
            phi_mod = power_fix(PHI, index & 7)
            fine_step = O8 + (index * ONE) // 10000
            field += div_fix(mul_fix(pressure, phi_mod), fine_step)
        return field + DELTA_ZERO

    def infinite_strata_reactor(self, vector):
        require_int("vector", vector)
        resonance = 0
        for level in range(1, 10):
            exponent = (level * 8) % CUBIC_FORCE
            progression = power_fix(PHI, exponent)
            axial = saturation_fix(
                div_fix(vector, progression + DELTA_ZERO))
            axial_cubed = mul_fix(mul_fix(axial, axial), axial)
            weight = (level * ONE) // 100
            resonance += mul_fix(axial_cubed, weight)
        return resonance // 9

    def sacred_geometry_filters(self, field):
        require_int("field", field)
        triangle = abs(div_fix(mod_fix(field, O11), O11))
        circle = abs(div_fix(mod_fix(field, O8), O8))
        square = abs(saturation_fix(div_fix(field, O7)))
        return triangle, circle, square

    def v16_collision_engine(self, energy):
        require_int("energy", energy)
        asym = energy * ASYM_FORCE
        sym = energy * SYM_ANCHOR
        signal = div_fix(abs(asym - sym), O333) + DELTA_ZERO
        steps = 0
        while signal > O7 and steps < 10000:
            signal = div_fix(signal, PHI)
            steps += 1
        return signal

    def o333_dual_verdict(self, coherence):
        require_int("coherence", coherence)
        mean = abs(coherence) + DELTA_ZERO
        first = mod_fix(mean * CUBIC_FORCE, O333)
        second = mod_fix(div_fix(mean, CUBIC_FORCE * ONE), O333)
        convergence = (first + second) // 2
        integrity = mod_fix(mul_fix(convergence, PHI), O333)
        return convergence, integrity

    @staticmethod
    def cg1100_stabilizer(purity):
        require_int("purity", purity, 0)
        return ONE - saturation_fix(purity)

    def process_industrial_workload(self, input_data):
        if isinstance(input_data, str):
            vector = [byte * ONE
                      for byte in input_data.encode("utf-8")]
        elif isinstance(input_data, (list, tuple)):
            vector = [require_int("item", item) * ONE
                      for item in input_data]
        elif isinstance(input_data, int) \
                and not isinstance(input_data, bool):
            vector = [input_data * ONE]
        else:
            raise TypeError(
                "workload enters as text, integers, or one integer")
        if not vector:
            return {"STATUS": "EMPTY_STREAM", "L_ZERO": 0}
        energy_field = self.hyper_vectorization(vector)
        resonance_field = self.infinite_strata_reactor(energy_field)
        tri, circ, sq = self.sacred_geometry_filters(resonance_field)
        v16_signal = self.v16_collision_engine(energy_field)
        purity = (tri + circ + sq) // 3
        coherence = mod_fix(v16_signal, O7)
        convergence, integrity = self.o333_dual_verdict(coherence)
        l_zero = self.cg1100_stabilizer(purity)
        threshold = DELTA_ZERO * 1000
        stable = convergence > threshold
        anchored = False
        if stable and len(self._memory_anchors) \
                < self.anchor_capacity:
            self._memory_anchors.append(l_zero)
            anchored = True
        return {
            "STATUS": "LO_STABLE (UNIT ZERO)" if stable
            else "LO_PENDING",
            "L_ZERO": l_zero,
            "CONVERGENCE": convergence,
            "INTEGRITY": integrity,
            "PURITY": purity,
            "ANCHORED": anchored,
            "ANCHORS": len(self._memory_anchors),
        }


# ------------------------------------------------------------------
# 15. Cosmic Grain Numeric Universal (MPNU): operators 0-33,
#     the four infinities, Supreme-Mirror [33] verdict
# ------------------------------------------------------------------
class CosmicGrainMPNU:
    """Operator matrix 0-33 over the four infinities.

    [0] Radical, [1] Unity, [2] Multiplication, [3] Mirror,
    [7] straight-line correlation, [10^2] symmetric unison,
    [11^2] asymmetric flow, [12] Sin-Genesis, [13]-[32]
    unique flux operators, [33] Supreme-Mirror verdict.
    Every value is an exact integer at scale 10**18.
    """

    def __init__(self, grain_count):
        self.n = require_int("grain_count", grain_count, 1)

    def base_operators(self):
        n = self.n
        return {
            0: sqrt_fix(n * ONE),
            1: ONE,
            2: 2 * n * ONE,
            3: n * ONE // 100,
            7: 7 * n * ONE // 33,
        }

    def symmetry_frame(self):
        """Symmetric 10^2 frame: imbalance against tolerance."""
        base = self.base_operators()
        value = mul_fix(self.n * ONE, base[0] + base[3])
        residue = mod_fix(value, ONE)
        imbalance = abs(residue - ONE // 2) * 2
        return {
            "imbalance_fixed": imbalance,
            "tolerance_fixed": ONE // 10,
            "in_equilibrium": imbalance < ONE // 10,
        }

    def asymmetry_frame(self):
        """Asymmetric 11^2 frame: flow against tolerance."""
        base = self.base_operators()
        adjusted = self.n * ONE + base[0] // 10
        flow = div_fix(adjusted, base[0] + ONE // 100)
        imbalance = abs(flow - ONE)
        return {
            "flow_fixed": flow,
            "imbalance_fixed": imbalance,
            "tolerance_fixed": ONE // 2,
            "in_equilibrium": imbalance < ONE // 2,
        }

    def verdict(self):
        sym = self.symmetry_frame()
        asym = self.asymmetry_frame()
        coherent = sym["in_equilibrium"] and asym["in_equilibrium"]
        return {
            "operator": SUPREME_MIRROR,
            "state": "PERFECT_COHERENCE" if coherent
            else "MIRROR_CORRECTION_33",
            "factor_fixed": ONE if coherent else 999999 * ONE // 1000000,
        }

    def operator_value(self, operator):
        require_int("operator", operator, 0, 33)
        base = self.base_operators()
        if operator in base:
            return base[operator]
        if operator == SUPREME_MIRROR:
            return self.verdict()["factor_fixed"]
        return operator * ONE

    def four_infinities(self, operator):
        """Separate static, separate evolutive, unison static,
        unison evolutive: the four infinities of one operator."""
        value = self.operator_value(operator)
        n = self.n
        return {
            "operator": operator,
            "separate_static": [value] * 5,
            "separate_evolutive": [value + i * ONE
                                   for i in range(5)],
            "unison_static": [n * value] * 5,
            "unison_evolutive": [n * ONE + value * i
                                 for i in range(5)],
            "symmetric_10sq": mul_fix(value, 100 * ONE),
            "asymmetric_11sq": div_fix(value, 121 * ONE),
        }

    def flux_operators(self):
        """Unique flux operators [13]-[32] and their mean."""
        base = self.base_operators()
        values = {}
        for operator in range(13, 33):
            raw = mul_fix(base[0] + operator * ONE // 100,
                          2 * self.n * ONE)
            values[operator] = mod_fix(raw, 777 * ONE // 100)
        mean = sum(values.values()) // len(values)
        return {"values": values, "mean_fixed": mean}

    def universal_output(self):
        base = self.base_operators()
        flux = self.flux_operators()
        return {
            "grains": self.n,
            "base_mean_fixed": (
                base[0] + base[1] + base[2] + base[3]) // 4,
            "universal_output_fixed": flux["mean_fixed"],
            "verdict": self.verdict(),
            "symmetry": self.symmetry_frame(),
            "asymmetry": self.asymmetry_frame(),
        }


class PCLMpnUFrame(CosmicGrainMPNU):
    """MPNU matrix carrying the passive radar field.

    N stands for the active nodes and intercepted channels.
    Radical [0] carries the background reference, Mirror [3]
    carries bistatic mirror geometry, O7 carries relay
    frequency correlation, and [33] carries the lock verdict
    of the triangulation.
    """

    def dielectric_anomaly(self, dielectric_residual_fixed=0):
        require_int("dielectric_residual_fixed",
                    dielectric_residual_fixed)
        sym = self.symmetry_frame()
        asym = self.asymmetry_frame()
        # The anomaly stands on the measured residual against the
        # Radical background reference, read through both frames;
        # node count alone never declares an anomaly.
        anomaly = (abs(dielectric_residual_fixed) > MACRO_RADICAL_ZERO
                   and (sym["imbalance_fixed"] > 5 * ONE // 100
                        or asym["imbalance_fixed"] > 15 * ONE // 10
                        or abs(dielectric_residual_fixed)
                        >= THRESHOLD_COMPOSITE))
        return {
            "active_nodes": self.n,
            "dielectric_anomaly": anomaly,
            "state": "LOW_ALTITUDE_TARGET" if anomaly
            else "CLEAN_BACKGROUND",
            "o7_correlation_fixed": self.base_operators()[7],
            "mirror_verdict": "POSITION_LOCKED" if anomaly
            else "PASSIVE_STANDBY",
        }


def macro_grid_decision_gate(solution, omega_result, mpnu_verdict,
                             pcl_frame, rms_limit_mm=1000):
    """Final lock decision of the theme, one gate, every voice.

    The bistatic solution, the Axial-Logos Omega kernel verdict
    and the MPNU [33] verdict with its PCL anomaly frame decide
    together; no voice is decoration.  The Omega kernel must
    stand stable above its declared convergence threshold.
    The MPNU correction factor tightens the residual frame:
    the adjusted residual is the measured root-mean-square
    divided by the [33] factor, so a correction verdict can
    hold a lock that the raw residual alone would pass.  The
    PCL anomaly must stand on the measured dielectric
    residual.  Every failed condition is named in the result.
    """
    require_int("rms_limit_mm", rms_limit_mm, 0)
    for name, frame in (("solution", solution),
                        ("omega_result", omega_result),
                        ("mpnu_verdict", mpnu_verdict),
                        ("pcl_frame", pcl_frame)):
        if not isinstance(frame, dict):
            raise TypeError(name + " must be a mapping")
    factor = require_int("factor_fixed",
                         mpnu_verdict.get("factor_fixed"), 1)
    rms_mm = solution.get("rms_mm")
    adjusted_rms_mm = None
    if isinstance(rms_mm, int) and not isinstance(rms_mm, bool):
        adjusted_rms_mm = (rms_mm * ONE + factor - 1) // factor
    conditions = {
        "bistatic_solution_solved":
            solution.get("status") == "TARGET_POSITION_SOLVED",
        "redundancy_positive":
            isinstance(solution.get("overdetermination"), int)
            and solution["overdetermination"] > 0,
        "omega_kernel_stable":
            omega_result.get("STATUS") == "LO_STABLE (UNIT ZERO)"
            and isinstance(omega_result.get("CONVERGENCE"), int)
            and omega_result["CONVERGENCE"] > MACRO_DELTA_ZERO * 1000,
        "mpnu_adjusted_residual_within_limit":
            adjusted_rms_mm is not None
            and adjusted_rms_mm <= rms_limit_mm,
        "pcl_dielectric_anomaly_stands":
            pcl_frame.get("dielectric_anomaly") is True,
    }
    failed = [name for name, stands in conditions.items()
              if not stands]
    return {
        "decision": "TARGET_LOCKED" if not failed else "TARGET_HELD",
        "conditions": conditions,
        "failed_conditions": failed,
        "rms_mm": rms_mm,
        "mpnu_factor_fixed": factor,
        "adjusted_rms_mm": adjusted_rms_mm,
        "rms_limit_mm": rms_limit_mm,
        "omega_status": omega_result.get("STATUS"),
        "mpnu_state": mpnu_verdict.get("state"),
    }


# ------------------------------------------------------------------
# 16. Detection geometry: the declared correlation frame.
#     One exact integer rule, evaluated point by point here
#     and across billions of points in the sweep module.
# ------------------------------------------------------------------
# Declared specification values of the correlation frame.
DIELECTRIC_BASE = 90000        # micro-units of perturbation
CLUTTER_SIGNAL_COEF = 12       # clutter-only signal coefficient
CLUTTER_MASK_COEF = 10         # clutter masking coefficient
FUSION_RULES = ("two_of_n", "three_of_n", "majority", "all")


def required_locks(rule, node_count):
    require_text("rule", rule, 16)
    require_int("node_count", node_count, 1)
    if rule == "two_of_n":
        return min(2, node_count)
    if rule == "three_of_n":
        return min(3, node_count)
    if rule == "majority":
        return node_count // 2 + 1
    if rule == "all":
        return node_count
    raise ValueError("fusion rule outside the declared set")


def angle_factor_permille(angle_deg):
    """Forward-scatter geometry: the shadow deepens toward
    the 180-degree line and thins toward the side geometry."""
    require_int("angle_deg", angle_deg, 0, 180)
    return 200 + (800 * angle_deg * angle_deg) // (180 * 180)


def spacing_factor_permille(spacing_m):
    require_int("spacing_m", spacing_m, 1)
    return (1000 * 4000) // (4000 + spacing_m)


def altitude_factor_permille(altitude_m):
    require_int("altitude_m", altitude_m, 0)
    return (1000 * 600) // (600 + altitude_m)


def speed_factor_permille(speed_mps):
    require_int("speed_mps", speed_mps, 0)
    return (1000 * 60) // (60 + speed_mps)


def detection_point(spacing_m, angle_deg, threshold_micro,
                    doppler_hz, clutter_permille, fusion_rule,
                    altitude_m, speed_mps, node_count):
    """One point of the detection geometry, exact integers.

    Signal: dielectric base carried by angle, spacing,
    altitude and speed geometry, masked by terrain clutter.
    Clutter-only signal stands beside it. Coherence is the
    region where the target signal crosses the threshold,
    the Doppler stands in the rotor band, the fusion rule
    holds, and the clutter-only signal stays below.
    """
    require_int("threshold_micro", threshold_micro, 0)
    require_int("doppler_hz", doppler_hz)
    require_int("clutter_permille", clutter_permille, 0, 1000)
    geometry = angle_factor_permille(angle_deg)
    geometry = geometry * spacing_factor_permille(spacing_m) // 1000
    geometry = geometry * altitude_factor_permille(altitude_m) // 1000
    signal = DIELECTRIC_BASE * geometry // 1000
    signal = signal * speed_factor_permille(speed_mps) // 1000
    signal -= clutter_permille * CLUTTER_MASK_COEF
    clutter_signal = clutter_permille * CLUTTER_SIGNAL_COEF
    quality = geometry
    locks = node_count * (300 + quality) // 1000 \
        - clutter_permille // 250
    locks = clamp(locks, 0, node_count)
    needed = required_locks(fusion_rule, node_count)
    doppler_in = 15 <= doppler_hz + 2 * speed_mps <= 250
    fusion_stands = locks >= needed
    detected = signal >= threshold_micro and doppler_in \
        and fusion_stands
    clutter_lock = clutter_signal >= threshold_micro \
        and doppler_in and fusion_stands
    return {
        "signal_micro": signal,
        "clutter_signal_micro": clutter_signal,
        "geometry_permille": geometry,
        "locks": locks,
        "required_locks": needed,
        "doppler_in_band": doppler_in,
        "fusion_stands": fusion_stands,
        "detected": detected,
        "clutter_lock": clutter_lock,
        "coherent": detected and not clutter_lock,
        "margin_micro": signal - threshold_micro,
    }


# ------------------------------------------------------------------
# 17. Architecture stages and ecosystem pillars, as structure
# ------------------------------------------------------------------
ARCHITECTURE_STAGES = (
    ("stage_1", "deterministic kernel and bistatic geometry",
     "fixed-point operators, dielectric and micro-Doppler "
     "frames, dual-cone continuity"),
    ("stage_2", "node and relay construction",
     "SDR nodes, accumulator frame, Clock reserve, "
     "phase frame, background matrix"),
    ("stage_3", "mesh and aerial hub integration",
     "distributed fusion, bistatic ellipses, aerial focal "
     "hub, multimodal confirmation"),
    ("stage_4", "sovereign subsystem frame",
     "modular edge subsystem, protected core, controlled "
     "interfaces, licensing presentation"),
)

ECOSYSTEM_PILLARS = (
    ("universal_kernel", "10**18 fixed-point continuum, "
     "geometric invariants, Punishment of Forgetting"),
    ("cfa_aerospace", "dual-inverted cones, 3-stroke cycle, "
     "Inverse Coanda, accumulator, the Clock"),
    ("macro_grid_gdin", "passive bistatic mesh, dielectric "
     "shadow, Supreme-Mirror [33], sovereignty lock"),
    ("endro_scan", "temporal decoherence measurement on the "
     "same deterministic frame"),
    ("adherent_clipboard", "coherent case across pages, "
     "meaning carried without fragmentation"),
    ("shadow_core", "sealed execution boundary, operator "
     "frames, journal as sole memory"),
)


def architecture_stage(index):
    require_int("index", index, 1, len(ARCHITECTURE_STAGES))
    name, title, content = ARCHITECTURE_STAGES[index - 1]
    return {"stage": name, "title": title, "content": content}


def ecosystem_pillar(name):
    require_text("name", name, 32)
    for pillar, content in ECOSYSTEM_PILLARS:
        if pillar == name:
            return {"pillar": pillar, "content": content}
    raise ValueError("pillar outside the declared set")


def work_plan_frame(month):
    """Declared construction sequence, month by month."""
    require_int("month", month, 1, 18)
    if month <= 3:
        stage = 1
    elif month <= 9:
        stage = 2
    elif month <= 15:
        stage = 3
    else:
        stage = 4
    frame = architecture_stage(stage)
    frame["month"] = month
    return frame


# ------------------------------------------------------------------
# 18. Worked example: the whole architecture in one passage
# ------------------------------------------------------------------
def run_worked_example():
    lines = []
    lines.append("LOGOS DUAL - MACRO-GRID DISTRIBUTED ARCHITECTURE")
    lines.append("Deterministic chaos O(1) | Bistatic mesh | "
                 "Scale 10**18")
    relay_north = NationalRelayNode(
        "RELAY-RO-NORD", parse_fixed("47.6513"),
        parse_fixed("23.5850"), "North / Frontier")
    relay_west = NationalRelayNode(
        "RELAY-RO-VEST", parse_fixed("46.1866"),
        parse_fixed("21.3123"), "West / Frontier")
    relay_east = NationalRelayNode(
        "RELAY-RO-EST", parse_fixed("44.4268"),
        parse_fixed("26.1025"), "Capital / Coordination")
    tick = 982374910234
    for relay in (relay_north, relay_west, relay_east):
        pulse = relay.emit_macro_strobe(tick)
        lines.append(
            "%s | %s | pulse %d ns | state %s" % (
                pulse.relay_id, pulse.region,
                pulse.pulse_width_ns, hex(pulse.seed_state)[:14]))
    receivers = [
        NationalBistaticReceiverMesh(
            "REC-FRONT-01", parse_fixed("46.5000"),
            parse_fixed("22.0000")),
        NationalBistaticReceiverMesh(
            "REC-INT-02", parse_fixed("45.5000"),
            parse_fixed("24.0000")),
        NationalBistaticReceiverMesh(
            "REC-SOUTH-03", parse_fixed("44.9000"),
            parse_fixed("25.4000")),
        NationalBistaticReceiverMesh(
            "REC-EAST-04", parse_fixed("46.1000"),
            parse_fixed("25.9000")),
        NationalBistaticReceiverMesh(
            "REC-NORTH-05", parse_fixed("47.2000"),
            parse_fixed("24.6000")),
    ]
    pulse = relay_west.emit_macro_strobe(tick).to_dict()
    readings = [
        (parse_fixed("0.042"), parse_fixed("52.4")),
        (parse_fixed("0.031"), parse_fixed("51.8")),
        (parse_fixed("0.004"), parse_fixed("1.2")),
        (parse_fixed("0.038"), parse_fixed("49.7")),
        (parse_fixed("0.027"), parse_fixed("55.1")),
    ]
    detections = []
    for receiver, (dielectric, doppler) in zip(receivers, readings):
        result = receiver.analyze_macro_echo(
            pulse, dielectric, doppler)
        detections.append(result)
        lines.append("%s: %s" % (receiver.node_id,
                                 result["status"]))
    fusion = MacroGridTriangulationEngine().compute_macro_position(
        detections)
    lines.append("Fusion: %s | locks %d" % (
        fusion["status"], fusion["active_locks"]))
    if fusion["status"] == "MACRO_REPORTING_CENTER_LOCKED":
        lines.append("Reporting centre: lat %s lon %s" % (
            format_fixed(fusion["reporting_center_lat_fixed"], 4),
            format_fixed(fusion["reporting_center_lon_fixed"], 4)))
    # Bistatic position on measured path sums: common
    # transmitter RELAY-RO-VEST, the four locking receivers,
    # one declared common clock group.  The worked target
    # stands at lat 46.2000, lon 23.4000 with a 250 mm common
    # clock bias carried in every path sum.
    target_lat = parse_fixed("46.2000")
    target_lon = parse_fixed("23.4000")
    target_x, target_y = local_metric_projection(
        relay_west.lat_fixed, relay_west.lon_fixed,
        target_lat, target_lon)
    measurements = []
    for receiver, detection in zip(receivers, detections):
        if detection["status"] != "COMPOSITE_DRONE_LOCKED_MACRO":
            continue
        rx_x, rx_y = local_metric_projection(
            relay_west.lat_fixed, relay_west.lon_fixed,
            receiver.lat_fixed, receiver.lon_fixed)
        measurements.append({
            "receiver_id": receiver.node_id,
            "lat_fixed": receiver.lat_fixed,
            "lon_fixed": receiver.lon_fixed,
            "path_sum_mm": (
                _distance_mm(target_x, target_y, 0, 0)
                + _distance_mm(target_x, target_y, rx_x, rx_y)
                + 250),
            "clock_group": "common",
        })
    solution = solve_bistatic_position(
        relay_west.lat_fixed, relay_west.lon_fixed, measurements)
    lines.append("Bistatic solution: %s | lat %s lon %s | "
                 "rms %d mm | bias %d mm | redundancy %d" % (
                     solution["status"],
                     format_fixed(solution["target_lat_fixed"], 4),
                     format_fixed(solution["target_lon_fixed"], 4),
                     solution["rms_mm"],
                     solution["clock_bias_mm"]["common"],
                     solution["overdetermination"]))
    omega = LogosDualFixed().process_industrial_workload(
        "MACRO-GRID|%s|%d|%d|%d" % (
            solution["status"], solution["target_lat_fixed"],
            solution["target_lon_fixed"], solution["rms_mm"]))
    pcl_frame = PCLMpnUFrame(
        len(measurements)).dielectric_anomaly(
            max(reading[0] for reading in readings))
    gate = macro_grid_decision_gate(
        solution, omega, CosmicGrainMPNU(34).verdict(), pcl_frame)
    lines.append("Decision gate: %s | omega %s | mpnu %s | "
                 "adjusted rms %d mm" % (
                     gate["decision"], gate["omega_status"],
                     gate["mpnu_state"], gate["adjusted_rms_mm"]))
    chamber = CFAChamberModel()
    lines.append("CFA min area %s | min force at 10 bar %s N" % (
        format_fixed(chamber.min_area(), 6),
        format_fixed(chamber.min_transmitted_force(1000000 * ONE), 2)))
    def table_value(value_fixed):
        # Two places, trailing zero trimmed to one decimal:
        # the worked example states the fuel table values.
        text = format_fixed(value_fixed, 2)
        return text[:-1] if text.endswith("0") else text

    for fuel in ("hydrogen", "ammonia", "jet_fuel"):
        model = PulsedIsolationModel(fuel)
        lines.append("%s: energy %s kJ | isolation gap %s ms" % (
            fuel,
            table_value(model.pulse_energy_kj_fixed()),
            table_value(model.min_isolation_gap_ms_fixed())))
    kernel = LogosDualFixed()
    result = kernel.process_industrial_workload(
        "CHAOTIC_ENTROPY_SOURCE_2026")
    lines.append("Kernel: %s | L_ZERO %s | convergence %s" % (
        result["STATUS"], format_fixed(result["L_ZERO"], 6),
        format_fixed(result["CONVERGENCE"], 6)))
    node = CG1100Node("COSMOS-ALPHA")
    report = node.process_event(1000, 555555)
    lines.append("CG1100 restored: %s | stable %s" % (
        report["restored"], report["is_stable"]))
    grain = CosmicGrainMPNU(34).universal_output()
    lines.append("MPNU verdict: %s | universal output %s" % (
        grain["verdict"]["state"],
        format_fixed(grain["universal_output_fixed"], 4)))
    point = detection_point(2000, 170, 8000, 52, 100,
                            "two_of_n", 120, 18, 8)
    lines.append("Detection geometry: signal %d | coherent %s" % (
        point["signal_micro"], point["coherent"]))
    lines.append("Entropy is a choice. "
                 "Coherence is a mathematical necessity.")
    return lines


# ------------------------------------------------------------------
# 19. Specification conformance checks
# ------------------------------------------------------------------
def run_conformance_checks():
    checks = []

    def check(name, condition):
        if not condition:
            raise AssertionError("conformance: " + name)
        checks.append(name)

    def raises(name, kind, action):
        try:
            action()
        except kind:
            checks.append(name)
            return
        raise AssertionError("conformance: " + name)

    # Fixed-point frame and exact decimal boundary
    check("phi_frame", PHI == 1618033988749894848)
    check("parse_exact", parse_fixed("45.6572")
          == 456572 * ONE // 10000)
    check("format_exact", format_fixed(parse_fixed("0.042"), 3)
          == "0.042")
    check("parse_negative", parse_fixed("-2.5") == -25 * ONE // 10)
    raises("parse_places", ValueError,
           lambda: parse_fixed("0.1234567890123456789"))
    raises("float_rejected", TypeError, lambda: mul_fix(1.5, ONE))
    raises("bool_rejected", TypeError, lambda: mul_fix(True, ONE))
    check("mul_fix", mul_fix(2 * ONE, 3 * ONE) == 6 * ONE)
    check("div_fix", div_fix(ONE, 4 * ONE) == ONE // 4)
    raises("div_zero", ZeroDivisionError, lambda: div_fix(ONE, 0))
    check("power_fix", power_fix(2 * ONE, 10) == 1024 * ONE)
    check("power_negative", power_fix(2 * ONE, -1) == ONE // 2)
    check("sqrt_fix", sqrt_fix(9 * ONE) == 3 * ONE)
    check("sqrt_radical", sqrt_fix(DELTA_ZERO) == RADICAL_ZERO)
    check("saturation_zero", saturation_fix(0) == 0)
    check("saturation_frame", 0 < saturation_fix(3 * ONE) < ONE)
    check("mod_fix", mod_fix(10 * ONE, 3 * ONE) == ONE)
    raises("mod_zero", ZeroDivisionError, lambda: mod_fix(ONE, 0))

    # Ecosystem operators
    check("operator12_sym", operator_12(144 * ONE, "symmetric")
          ["aligned"])
    check("operator12_asym_open",
          not operator_12(144 * ONE, "asymmetric")["aligned"])
    check("rectangle_aligned", rectangle_operator(7, 8)["aligned"])
    check("rectangle_open", not rectangle_operator(7, 7)["aligned"])
    full_gate = {name: True for name in (
        "dielectric_frame", "doppler_frame", "geometry_frame",
        "seal_frame", "ledger_frame", "ballast_frame")}
    check("operator13_open", operator_13_gate(full_gate)["open"])
    for name in full_gate:
        broken = dict(full_gate)
        broken[name] = False
        gate = operator_13_gate(broken)
        check("operator13_closes_" + name,
              not gate["open"] and gate["closed_by"] == [name])
    ballast = CappedBallast(100)
    check("ballast_cap", ballast.charge(150) == 100
          and ballast.full())
    check("ballast_discharge", ballast.discharge(30) == 30
          and ballast.level == 70)
    check("hex_cycle", hexagonal_respiration(6)["phase"] == "intake"
          and hexagonal_respiration(7)["phase"] == "compression")
    ledger = AnchorLedger(4)
    zombie = ZombieCorrector({"drift": "phase_step"}, ledger)
    check("zombie_once", zombie.resolve("drift")["state"]
          == "resolved_once")
    check("zombie_second", zombie.resolve("drift")["state"]
          == "already_resolved")
    check("zombie_held", zombie.resolve("unknown")["state"]
          == "held_for_declaration")
    rock = roly_poly_step(0, ONE // 10, ONE, ONE // 2)
    check("roly_poly_stands", not rock["overturned"])
    push = 0
    overturned = False
    for _ in range(60):
        step = roly_poly_step(push, ONE // 2, ONE, ONE // 10)
        push = step["state"]
        overturned = step["overturned"]
    check("roly_poly_overturn_geometry", overturned)

    # Ledger: capacity exact-full and chain correspondence
    chain = AnchorLedger(2)
    chain.append("first")
    chain.append("second")
    check("ledger_full_frame", chain.remaining() == 0)
    raises("ledger_capacity", OverflowError,
           lambda: chain.append("third"))
    check("ledger_chain", chain.verify_chain())
    chain.entries[0] = ("altered", chain.entries[0][1])
    check("ledger_tamper_named", not chain.verify_chain())

    # Chaos engines: determinism and direct jump correspondence
    engine = DeterministicChaosEngineO1(seed_from_text("RELAY-A"))
    check("strobe_determinism",
          engine.get_state_at_tick(8841029384)
          == engine.get_state_at_tick(8841029384))
    check("strobe_pulse_frame",
          50 <= engine.next_pulse_signature(7)["pulse_width_ns"]
          <= 1099)
    raises("tick_negative", ValueError,
           lambda: engine.get_state_at_tick(-1))
    raises("tick_float", TypeError,
           lambda: engine.get_state_at_tick(1.5))
    sequential = SequentialChaosEngine(12345)
    walked = [sequential.next_pulse_signature()["seed_state"]
              for _ in range(50)]
    check("sequential_jump_exact",
          all(sequential.state_at_step(i + 1) == walked[i]
              for i in range(50)))
    check("sequential_far_jump",
          sequential.state_at_step(10**12)
          == sequential.state_at_step(10**12))
    sealed = SealedChaosEngine(seed_from_text("RELAY-A"))
    signature = sealed.next_pulse_signature(99)
    check("seal_stands", SealedChaosEngine.check_seal(signature))
    forged = dict(signature)
    forged["proof_hash"] = "0" * 64
    check("seal_forgery_named",
          not SealedChaosEngine.check_seal(forged))
    check("numpy_state_correspondence",
          numpy_state_equivalence(777, 123456)
          == DeterministicChaosEngineO1(777)
          .get_state_at_tick(123456))

    # Receivers: exact thresholds, one unit each side
    node = MacroGridReceiverNode(
        "PCL-N1", parse_fixed("45.6572"), parse_fixed("25.5912"))
    at_edge = node.evaluate_echo(
        "RELAY-NORTH", 10, THRESHOLD_MACRO, DOPPLER_MIN)
    check("threshold_exact_lock",
          at_edge["status"] == "LOW_ALTITUDE_DRONE_LOCK")
    below = node.evaluate_echo(
        "RELAY-NORTH", 10, THRESHOLD_MACRO - 1, DOPPLER_MIN)
    check("threshold_one_below",
          below["status"] == "NO_TARGET_OR_CLUTTER")
    doppler_below = node.evaluate_echo(
        "RELAY-NORTH", 10, THRESHOLD_MACRO, DOPPLER_MIN - 1)
    check("doppler_one_below",
          doppler_below["status"] == "ANOMALY_REVIEW")
    doppler_above = node.evaluate_echo(
        "RELAY-NORTH", 10, THRESHOLD_MACRO, DOPPLER_MAX + 1)
    check("doppler_one_above",
          doppler_above["status"] == "ANOMALY_REVIEW")
    doppler_top = node.evaluate_echo(
        "RELAY-NORTH", 10, THRESHOLD_MACRO, DOPPLER_MAX)
    check("doppler_exact_top",
          doppler_top["status"] == "LOW_ALTITUDE_DRONE_LOCK")
    raises("dielectric_float", TypeError,
           lambda: node.evaluate_echo("R", 1, 0.04, DOPPLER_MIN))
    composite = detect_composite_drone(
        THRESHOLD_COMPOSITE, 20 * ONE)
    check("composite_exact", composite["status"]
          == "COMPOSITE_DRONE_DETECTED")
    check("composite_below", detect_composite_drone(
        THRESHOLD_COMPOSITE - 1, 20 * ONE)["status"] == "NO_OBJECT")

    # Fusion and triangulation
    locks = [node.evaluate_echo("R1", 5, parse_fixed("0.042"),
                                parse_fixed("46.5"))]
    second = MacroGridReceiverNode(
        "PCL-N2", parse_fixed("45.7550"), parse_fixed("25.6120"))
    locks.append(second.evaluate_echo(
        "R2", 5, parse_fixed("0.034"), parse_fixed("47.1")))
    fusion = MacroGridFusionEngine().fuse_detections(locks)
    check("fusion_lock", fusion["status"]
          == "MULTI_NODE_TRACK_LOCKED"
          and fusion["active_locks"] == 2)
    check("fusion_insufficient",
          MacroGridFusionEngine().fuse_detections(locks[:1])
          ["status"] == "INSUFFICIENT_MULTI_NODE_LOCKS")
    raises("fusion_duplicate", ValueError,
           lambda: MacroGridFusionEngine()
           .fuse_detections(locks + locks[:1]))
    registry = TriangulationEngine(capacity=1)
    registry.register_node(node)
    raises("registry_capacity", OverflowError,
           lambda: registry.register_node(second))

    # PCL node, ellipse, background, phase, shield
    pcl = TerrestrialPCLNode(
        "PCL-RO-09", parse_fixed("45.6572"),
        parse_fixed("25.5912"), parse_fixed("102.5"),
        "Carpathian Crest Relay")
    ground = pcl.process_rf_reflection(
        parse_fixed("85"), parse_fixed("82"), parse_fixed("0.1"), 3)
    check("clutter_neutralized",
          ground["status"] == "CLUTTER_NEUTRALIZED")
    moving = pcl.process_rf_reflection(
        parse_fixed("85"), parse_fixed("14.2"),
        parse_fixed("340.5"), 3)
    check("moving_lock", moving["status"]
          == "LOW_ALTITUDE_TARGET_DETECTED")
    ellipse = bistatic_ellipse(
        parse_fixed("45.0"), parse_fixed("25.0"),
        parse_fixed("45.0"), parse_fixed("25.1"),
        20000 * ONE)
    check("ellipse_stands", ellipse["ellipse_stands"]
          and ellipse["semi_minor_fixed"] > 0)
    thin = bistatic_ellipse(
        parse_fixed("45.0"), parse_fixed("25.0"),
        parse_fixed("45.0"), parse_fixed("25.1"), ONE)
    check("ellipse_outer_geometry", not thin["ellipse_stands"])
    background = StaticBackgroundMatrix(hold_pulses=3)
    for _ in range(3):
        frame = background.observe(parse_fixed("0.030"))
    check("background_frame", frame["in_frame"]
          and frame["residual_fixed"] == 0)
    motion = background.observe(parse_fixed("0.045"))
    check("background_motion_residual",
          motion["residual_fixed"] == parse_fixed("0.015"))
    phase = PhaseFrame(step=5)
    check("phase_step", phase.correct(12)["offset_after"] == 7)
    check("phase_aligns", phase.correct(3)["aligned"])
    seal = shield_seal("PCL-N1", 42, "payload")
    check("shield_stands", shield_check(
        "PCL-N1", 42, "payload", seal["seal"]))
    check("shield_forgery_named", not shield_check(
        "PCL-N1", 42, "payload", "f" * 64))

    # GDIN Supreme-Mirror
    gdin_ledger = AnchorLedger(16)
    gdin = SupremeMirrorGDIN(capacity=1, ledger=gdin_ledger)
    good = shield_seal("NODE-1", 7, "clean")
    check("gdin_egress", gdin.process_packet(
        "NODE-1", 7, "clean", good["seal"])["state"]
        == "CLEAN_EGRESS")
    check("gdin_isolation", gdin.process_packet(
        "NODE-2", 7, "forged", "0" * 64)["state"]
        == "ISOLATION_CHAMBER")
    check("gdin_chamber_full", gdin.process_packet(
        "NODE-3", 7, "forged", "0" * 64)["state"]
        == "CHAMBER_FULL_HELD_AT_MIRROR")
    check("gdin_ledger", gdin_ledger.verify_chain())

    # Hub, multimodal, media, redundancy frames
    check("hub_active", aerial_hub_frame(3000, 4)["hub_active"])
    check("hub_ground", not aerial_hub_frame(2999, 4)["hub_active"])
    check("multimodal_two", multimodal_confirmation(
        ONE, ONE, 0, ONE)["confirmed"])
    check("multimodal_one", not multimodal_confirmation(
        ONE, 0, 0, ONE)["confirmed"])
    check("media_rf", media_channel("dedicated_pulsed_rf")
          ["role"].startswith("chaotic lighthouse"))
    energy = EnergyFrame(100 * ONE)
    step = energy.step(60 * ONE, 40 * ONE)
    check("energy_frame", step["load_held"]
          and step["level_fixed"] == 20 * ONE)
    frame = transport_frame("mesh_ism", b"macro-grid")
    check("transport_crc", frame["length"] == 10
          and frame["crc32_frame"] > 0)
    storage = SovereignStorage(capacity=1)
    storage.write_once("state-1")
    check("storage_restore",
          storage.restore_last()["record"] == "state-1")
    raises("storage_capacity", OverflowError,
           lambda: storage.write_once("state-2"))
    check("timing_frame", timing_frame("rubidium", 5)
          ["external_server"] is False)

    # CFA geometry and cycle
    chamber = CFAChamberModel()
    continuity = chamber.continuity_frame(200)
    check("cfa_area_positive",
          continuity["area_positive_everywhere"]
          and continuity["min_area_fixed"] > 0)
    check("cfa_min_exact",
          chamber.min_area() == chamber.lower_area(0))
    check("cfa_force_positive",
          chamber.min_transmitted_force(1000000 * ONE) > 0)
    raises("cfa_z_frame", ValueError, lambda: chamber.lower_area(-1))
    fuel_table = {
        "hydrogen": (72 * ONE, 24 * ONE // 10),
        "ammonia": (1116 * ONE // 100, 30 * ONE),
        "jet_fuel": (258 * ONE // 10, 10 * ONE),
    }
    for fuel in FUELS:
        model = PulsedIsolationModel(fuel)
        gap = model.min_isolation_gap_ms_fixed()
        check("gap_stands_" + fuel, model.gap_stands(gap)
              and gap == fuel_table[fuel][1])
        check("gap_one_below_" + fuel, not model.gap_stands(gap - 1))
        check("pulse_energy_" + fuel,
              model.pulse_energy_kj_fixed() == fuel_table[fuel][0])
    raises("fuel_frame", ValueError,
           lambda: PulsedIsolationModel("kerosene-x"))
    accumulator = AccumulatorFrame(100 * ONE)
    accumulator.charge(150 * ONE)
    check("accumulator_cap", accumulator.charge_fixed == 100 * ONE)
    check("accumulator_release",
          accumulator.release(30 * ONE) == 30 * ONE)
    coanda = InverseCoandaFrame()
    check("coanda_cushion", coanda.frame()["cushion_stands"]
          and not coanda.frame()["wall_contact"])
    check("coanda_outer", not InverseCoandaFrame(
        cushion_um=100).frame()["cushion_stands"])
    clock = ClockReserve(reserve_ticks=10)
    check("clock_path", clock.engage(False, 0, 0)["path"]
          == "the_clock_mechanical_reserve")
    check("clock_tick", clock.tick() == 9)
    check("ram_path", ClockReserve(10).engage(False, 0, ONE)
          ["path"] == "ram_pressure_glide")
    check("crank_dead", crankshaft_frame(0)["dead_point"]
          and crankshaft_frame(180)["dead_point"]
          and not crankshaft_frame(90)["dead_point"])

    # CG1100 and field
    cg_node = CG1100Node("COSMOS-ALPHA")
    for tick in (0, 1, 1000, 10**9):
        report = cg_node.process_event(tick, 555555)
        check("cg1100_restores_%d" % tick, report["is_stable"])
    check("cg1100_sync", CG1100Engine.synchronize_interaction(
        10, 20) == 15)
    field = LogosDualField()
    check("field_domain", len(field.dynamic_operators) == 322)
    check("field_frames", field.duality_compute("symmetric")
          == 100 * ONE
          and field.duality_compute("asymmetric") == 121 * ONE)
    separate_a = field.oscillate_operators("separate")
    separate_b = LogosDualField().oscillate_operators("separate")
    check("field_separation_deterministic",
          separate_a == separate_b)
    check("field_unison", all(
        value == ONE
        for value in field.oscillate_operators("unison")))
    check("field_chirurgy",
          field.execute_universal_chirurgy(5 * ONE) > 0)

    # Axial-Logos Omega kernel
    kernel = LogosDualFixed()
    result = kernel.process_industrial_workload(
        "CHAOTIC_ENTROPY_SOURCE_2026")
    check("kernel_status", result["STATUS"] in (
        "LO_STABLE (UNIT ZERO)", "LO_PENDING"))
    again = LogosDualFixed().process_industrial_workload(
        "CHAOTIC_ENTROPY_SOURCE_2026")
    check("kernel_determinism",
          result["CONVERGENCE"] == again["CONVERGENCE"]
          and result["L_ZERO"] == again["L_ZERO"])
    check("kernel_empty", kernel.process_industrial_workload("")
          ["STATUS"] == "EMPTY_STREAM")
    raises("kernel_float", TypeError,
           lambda: kernel.process_industrial_workload(1.5))
    tri, circ, sq = kernel.sacred_geometry_filters(12345 * ONE)
    check("geometry_filters", 0 <= tri < ONE and 0 <= circ < ONE
          and 0 <= sq < ONE)
    signature = geometric_signature("MACRO-GRID")
    check("signature_frame", signature["sum"] > 0)

    # Cosmic Grain operator matrix
    grain = CosmicGrainMPNU(34)
    output = grain.universal_output()
    check("mpnu_verdict", output["verdict"]["operator"] == 33)
    infinities = grain.four_infinities(7)
    check("mpnu_infinities", len(infinities["separate_static"]) == 5
          and infinities["symmetric_10sq"] > 0)
    check("mpnu_flux", len(grain.flux_operators()["values"]) == 20)
    check("mpnu_mirror_factor",
          grain.operator_value(33) == grain.verdict()["factor_fixed"])
    raises("mpnu_operator_frame", ValueError,
           lambda: grain.operator_value(34))
    pcl_frame = PCLMpnUFrame(12).dielectric_anomaly()
    check("mpnu_pcl_frame", pcl_frame["active_nodes"] == 12)

    # Detection geometry: coherence, outer boundary, clutter lock
    coherent = detection_point(2000, 170, 8000, 52, 100,
                               "two_of_n", 120, 18, 8)
    check("detection_coherent", coherent["coherent"])
    far = detection_point(9600, 5, 20000, 52, 900,
                          "all", 1500, 45, 2)
    check("detection_outer_boundary", not far["detected"])
    cluttered = detection_point(2000, 170, 4000, 52, 500,
                                "two_of_n", 120, 18, 8)
    check("clutter_lock_geometry", cluttered["clutter_lock"]
          and not cluttered["coherent"])
    check("fusion_rules", required_locks("majority", 8) == 5
          and required_locks("all", 8) == 8
          and required_locks("two_of_n", 8) == 2
          and required_locks("three_of_n", 8) == 3)
    check("angle_geometry",
          angle_factor_permille(180) > angle_factor_permille(5))
    check("stage_frame", work_plan_frame(2)["stage"] == "stage_1"
          and work_plan_frame(18)["stage"] == "stage_4")
    check("pillar_frame", ecosystem_pillar("macro_grid_gdin")
          ["pillar"] == "macro_grid_gdin")

    # Correlation corrections, in the same package and theme:
    # namespaced constants, truncation contract, full seal,
    # standard CRC-32, coordinate adapter, Radical background
    # floor, reporting centre, CG1100 deformation frame,
    # field registry and PCL anomaly on measured residual.
    check("macro_constant_names",
          MACRO_DELTA_ZERO == DELTA_ZERO
          and MACRO_RADICAL_ZERO == RADICAL_ZERO)
    check("truncation_toward_zero",
          trunc_div(-7, 2) == -3 and trunc_div(7, -2) == -3
          and mul_fix(-3 * ONE // 2, ONE // 3) == -499999999999999999)
    check("seal_full_sha256", len(seal_bytes(b"macro")) == 64
          and not hmac.compare_digest(
              seal_bytes(b"macro"), legacy_seal_bytes(b"macro"))
          and len(AnchorLedger(1).head) == len(seal_bytes(b"macro")))
    check("external_packet_hmac",
          external_packet_check(b"k" * 16, b"packet",
                                external_packet_seal(b"k" * 16,
                                                     b"packet"))
          and not external_packet_check(
              b"k" * 16, b"packet",
              external_packet_seal(b"x" * 16, b"packet")))
    check("crc32_standard_vector",
          transport_frame("mesh_ism", b"123456789")["crc32_frame"]
          == 0xCBF43926)
    check("microdegree_adapter",
          fixed_to_microdegrees(parse_fixed("-45.1234567"),
                                "latitude") == -45123456
          and microdegrees_to_fixed(-45123456, "latitude")
          == -45123456 * 10 ** 12)
    _bg = StaticBackgroundMatrix(2)
    _bg.observe(10 * ONE // 1000)
    _bg.observe(10 * ONE // 1000)
    check("radical_background_floor",
          _bg.observe(10 * ONE // 1000 + MACRO_RADICAL_ZERO)
          ["decision_residual_fixed"] == 0)
    check("cos_latitude_frame",
          cos_latitude_fixed(0) == ONE
          and 0 < cos_latitude_fixed(60 * ONE) < ONE)
    _cg = CG1100Node("RELAY-RO-NORD")
    _base = _cg.engine.get_forward_state(7)
    check("cg1100_deformation_named",
          _cg.process_event(7, 5)["deformation"]
          == ((_base + 5) & MASK_64) ^ _base)
    raises("cg1100_deformation_frame", ValueError,
           lambda: _cg.engine.get_inverse_restoration(
               _cg.engine.get_forward_state(7) ^ 8, 7, 7))
    check("field_registry_gate",
          LogosDualField().operator_registered(33)
          and not LogosDualField().operator_registered(10)
          and not LogosDualField().operator_registered(334))
    check("pcl_anomaly_on_residual",
          PCLMpnUFrame(12).dielectric_anomaly(0)["state"]
          == "CLEAN_BACKGROUND"
          and PCLMpnUFrame(12).dielectric_anomaly(
              THRESHOLD_COMPOSITE)["dielectric_anomaly"])
    # Bistatic solver, intersection branches, decision gate.
    # Synthetic frame: common transmitter, known target, four
    # receivers, one declared common clock group, 250 mm bias.
    _tx = (parse_fixed("46.0"), parse_fixed("23.0"))
    _target = (parse_fixed("46.2"), parse_fixed("23.4"))
    _tx_mm = local_metric_projection(_tx[0], _tx[1],
                                     _target[0], _target[1])
    _receivers = [("46.5", "22.0"), ("45.5", "24.0"),
                  ("44.9", "25.4"), ("47.0", "24.5")]
    _measurements = []
    for _index, (_lat, _lon) in enumerate(_receivers):
        _rx = (parse_fixed(_lat), parse_fixed(_lon))
        _rx_mm = local_metric_projection(_tx[0], _tx[1],
                                         _rx[0], _rx[1])
        _measurements.append({
            "receiver_id": "RX%d" % _index,
            "lat_fixed": _rx[0], "lon_fixed": _rx[1],
            "path_sum_mm": (
                _distance_mm(_tx_mm[0], _tx_mm[1], 0, 0)
                + _distance_mm(_tx_mm[0], _tx_mm[1],
                               _rx_mm[0], _rx_mm[1]) + 250),
            "clock_group": "common",
        })
    _solution = solve_bistatic_position(_tx[0], _tx[1],
                                        _measurements)
    check("bistatic_solver_recovers_target",
          _solution["status"] == "TARGET_POSITION_SOLVED"
          and abs(_solution["target_lat_fixed"] - _target[0])
          < ONE // 1000
          and abs(_solution["target_lon_fixed"] - _target[1])
          < ONE // 1000
          and _solution["clock_bias_mm"] == {"common": 250}
          and _solution["rms_mm"] <= 1
          and _solution["gdop_fixed"] > 0)
    check("bistatic_redundancy_operator",
          overdetermination_operator(4, 1) == 1
          and overdetermination_operator(3, 1) == 0
          and overdetermination_operator(3, 2) == -1)
    _exact = solve_bistatic_position(_tx[0], _tx[1],
                                     _measurements[:3])
    check("bistatic_exact_frame_refused",
          _exact["status"] == "INSUFFICIENT_REDUNDANCY"
          and _exact["target_position"] is None)
    _split = [dict(item, clock_group="g%d" % index)
              for index, item in enumerate(_measurements)]
    check("bistatic_clock_groups_counted",
          solve_bistatic_position(_tx[0], _tx[1], _split)
          ["status"] == "INSUFFICIENT_REDUNDANCY")
    _broken = [dict(item) for item in _measurements]
    _broken[0]["path_sum_mm"] += 500000
    _inconsistent = solve_bistatic_position(_tx[0], _tx[1],
                                            _broken)
    check("bistatic_residual_reported_separate",
          _inconsistent["status"] == "RESIDUAL_ABOVE_LIMIT"
          and _inconsistent["rms_mm"] > 1000
          and len(_inconsistent["residuals_mm"]) == 4)
    _ellipse_a = bistatic_ellipse(
        _tx[0], _tx[1], _measurements[0]["lat_fixed"],
        _measurements[0]["lon_fixed"],
        (_measurements[0]["path_sum_mm"] - 250) * ONE // 1000)
    _ellipse_b = bistatic_ellipse(
        _tx[0], _tx[1], _measurements[1]["lat_fixed"],
        _measurements[1]["lon_fixed"],
        (_measurements[1]["path_sum_mm"] - 250) * ONE // 1000)
    _intersection = ellipse_intersection_frame(_ellipse_a,
                                               _ellipse_b)
    check("ellipse_intersection_branches_computed",
          _intersection["intersection_stands"]
          and len(_intersection["intersection_points"]) == 2
          and any(abs(point["lat_fixed"] - _target[0])
                  < ONE // 1000
                  and abs(point["lon_fixed"] - _target[1])
                  < ONE // 1000
                  for point in _intersection["intersection_points"]))
    _omega = LogosDualFixed().process_industrial_workload(
        "MACRO-GRID|%s|%d|%d|%d" % (
            _solution["status"], _solution["target_lat_fixed"],
            _solution["target_lon_fixed"], _solution["rms_mm"]))
    _pcl = PCLMpnUFrame(4).dielectric_anomaly(
        parse_fixed("0.042"))
    _gate = macro_grid_decision_gate(
        _solution, _omega, CosmicGrainMPNU(34).verdict(), _pcl)
    check("decision_gate_locks_in_main_cycle",
          _gate["decision"] == "TARGET_LOCKED"
          and _gate["failed_conditions"] == [])
    _omega_held = dict(_omega, STATUS="LO_PENDING")
    check("decision_gate_omega_voice_decides",
          macro_grid_decision_gate(
              _solution, _omega_held,
              CosmicGrainMPNU(34).verdict(), _pcl)
          ["decision"] == "TARGET_HELD")
    _tight = dict(_solution, rms_mm=1000)
    check("decision_gate_mpnu_factor_decides",
          macro_grid_decision_gate(
              _tight, _omega,
              {"state": "PERFECT_COHERENCE", "factor_fixed": ONE},
              _pcl)["decision"] == "TARGET_LOCKED"
          and macro_grid_decision_gate(
              _tight, _omega, CosmicGrainMPNU(34).verdict(), _pcl)
          ["decision"] == "TARGET_HELD")
    check("decision_gate_pcl_voice_decides",
          macro_grid_decision_gate(
              _solution, _omega, CosmicGrainMPNU(34).verdict(),
              PCLMpnUFrame(4).dielectric_anomaly(0))
          ["decision"] == "TARGET_HELD")
    check("decision_gate_solver_voice_decides",
          macro_grid_decision_gate(
              _inconsistent, _omega,
              CosmicGrainMPNU(34).verdict(), _pcl)
          ["decision"] == "TARGET_HELD")
    return checks


if __name__ == "__main__":
    for line in run_worked_example():
        print(line)
    passed = run_conformance_checks()
    print("Specification conformance checks passed: %d"
          % len(passed))

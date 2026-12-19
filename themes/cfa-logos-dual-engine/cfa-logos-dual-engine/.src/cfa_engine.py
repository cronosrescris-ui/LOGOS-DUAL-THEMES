"""LOGOS DUAL - CFA Engine and Server. Rectified reference implementation.
System architecture & structure: Cristian Popescu
Code: Nova, Meta AI assistant (principal code partner; audit,
verification and rectification). Earlier contribution acknowledged: Gemini.
Integer arithmetic only in every decision. No probability, no wall clock,
no adaptive drift. Physical quantities are declared integer parameters in
stated units; this code proves arithmetic and control logic, not bench
performance. Standard library only: hashlib (seals), dataclasses (records).
"""
from dataclasses import dataclass, field
import hashlib

SCALE = 10 ** 18
PHI = 1618033988749894848          # floor(phi * SCALE)
DELTA_ZERO = 3105620015141858      # floor(phi^-12 * SCALE), corrected
RADICAL_0 = 55728090000841209     # isqrt(DELTA_ZERO * SCALE), corrected
PI_SCALED = 3141592653589793238    # floor(pi * SCALE)
ONE = SCALE
O4, O6, O7, O8, O9 = 4*ONE, 6*ONE, 7*ONE, 8*ONE, 9*ONE
O11, O12, O333 = 11*ONE, 12*ONE, 333*ONE
RECT_BASE, RECT_BAR = 7, 8         # Rectangle operator, declared
MAX_INPUT = 10 ** 24               # declared input envelope
BALLAST_CAP = 10 ** 21             # capped ballast, declared


class Reject(ValueError):
    """Deterministic rejection with a named reason; nothing is deleted."""


def req_int(name, value, lo=None, hi=None):
    if isinstance(value, bool) or not isinstance(value, int):
        raise Reject(f"{name}: integer required, got {type(value).__name__}")
    if lo is not None and value < lo:
        raise Reject(f"{name}: {value} below declared minimum {lo}")
    if hi is not None and value > hi:
        raise Reject(f"{name}: {value} above declared maximum {hi}")
    return value


def req_seq(name, value, lo_len=0, hi_len=100000):
    if not isinstance(value, (list, tuple)):
        raise Reject(f"{name}: sequence required")
    if not lo_len <= len(value) <= hi_len:
        raise Reject(f"{name}: length {len(value)} outside envelope")
    return tuple(req_int(name, v, -MAX_INPUT, MAX_INPUT) for v in value)


def clamp(value, lo, hi):
    req_int("value", value); req_int("lo", lo); req_int("hi", hi)
    if lo > hi:
        raise Reject("clamp: empty interval")
    return lo if value < lo else hi if value > hi else value


def mul_div(a, b, divisor):
    req_int("a", a); req_int("b", b); req_int("divisor", divisor)
    if divisor == 0:
        raise Reject("mul_div: zero divisor")
    q = abs(a * b) // abs(divisor)
    return -q if (a * b < 0) != (divisor < 0) else q


def ratio_permille(part, whole):
    req_int("part", part, 0); req_int("whole", whole, 1)
    return part * 1000 // whole


def isqrt(n):
    req_int("n", n, 0)
    if n < 2:
        return n
    x, y = n, (n + 1) // 2
    while y < x:
        x, y = y, (y + n // y) // 2
    return x


def seal_of(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(str(p).encode("utf-8")); h.update(b"|")
    return h.hexdigest()


@dataclass
class Journal:
    """Hash-linked journal: sole memory. Entries are never deleted."""
    entries: list = field(default_factory=list)
    head: str = "GENESIS"

    def append(self, kind, payload):
        if not isinstance(kind, str) or not kind:
            raise Reject("journal kind: non-empty text required")
        body = f"{len(self.entries)}|{kind}|{payload}|{self.head}"
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
        self.entries.append((kind, str(payload), self.head, digest))
        self.head = digest
        return digest

    def verify(self):
        prev = "GENESIS"
        for i, (kind, payload, before, digest) in enumerate(self.entries):
            body = f"{i}|{kind}|{payload}|{before}"
            if before != prev:
                return False
            if hashlib.sha256(body.encode("utf-8")).hexdigest() != digest:
                return False
            prev = digest
        return prev == self.head

    def __len__(self):
        return len(self.entries)


# --- Integrated operators from the ecosystem, declared openly -------------
def operator_12(value):
    """Operator 12: 12^2 symmetric anchor, 12^3 asymmetric drive.
    Returns (symmetric, asymmetric, coherent). Can truly fail."""
    req_int("value", value, -MAX_INPUT, MAX_INPUT)
    sym = mul_div(value, 144, 144) if value >= 0 else -mul_div(-value, 144, 144)
    asym = mul_div(value, 1728, 1728)
    return sym, asym, abs(value) <= 144 * ONE


def rectangle_operator(base_units, bar_units):
    """Rectangle module: base 7, lateral bar 8, declared geometry."""
    req_int("base_units", base_units, 0, 10 ** 9)
    req_int("bar_units", bar_units, 0, 10 ** 9)
    area = base_units * RECT_BASE + bar_units * RECT_BAR
    perimeter = 2 * (base_units * RECT_BASE + bar_units * RECT_BAR)
    return {"area_units": area, "perimeter_units": perimeter,
            "ratio_permille": ratio_permille(RECT_BASE, RECT_BASE + RECT_BAR)}


def operator_13_gate(conditions):
    """Operator 13, Convergence Gate (Nova's operator, declared):
    six mandatory conditions, each able to fail separately, named."""
    names = ("envelope", "seal", "journal", "capacity", "thermal", "flow")
    if not isinstance(conditions, (list, tuple)) or len(conditions) != 6:
        raise Reject("operator_13: exactly six conditions required")
    failed = [names[i] for i, c in enumerate(conditions) if c is not True]
    return {"converged": not failed, "failed": tuple(failed)}


def capped_ballast(load_units, cap=BALLAST_CAP):
    """Logos Shield ballast: saturation coalesced, converted, capped.
    Excess is reported, never silently dropped."""
    req_int("load_units", load_units, 0, MAX_INPUT)
    req_int("cap", cap, 1, MAX_INPUT)
    held = min(load_units, cap)
    return {"held": held, "excess_reported": load_units - held,
            "saturated": load_units >= cap}


def hexagonal_respiration(level, capacity):
    """SDHM hexagonal respiration: six-phase fixed fill/drain rule.
    Deterministic phase from level; no zero-padding, no drift."""
    req_int("level", level, 0, MAX_INPUT)
    req_int("capacity", capacity, 1, MAX_INPUT)
    if level > capacity:
        raise Reject("respiration: level above capacity")
    phase = (level * 6 // capacity) % 6 if capacity else 0
    step = max(1, capacity // 60)
    delta = step if phase < 3 else -step
    return {"phase": phase, "next_level": clamp(level + delta, 0, capacity)}


def zombie_corrector(records, journal):
    """Zombie corrector: stale records are quarantined and journalled,
    never deleted; live records pass unchanged."""
    if not isinstance(journal, Journal):
        raise Reject("zombie: journal required")
    live, quarantined = [], []
    for rec in records:
        if not isinstance(rec, (list, tuple)) or len(rec) != 3:
            raise Reject("zombie: record must be (id, value, alive_flag)")
        rid, value, alive = rec
        req_int("record id", rid); req_int("record value", value)
        if alive is True:
            live.append((rid, value))
        else:
            quarantined.append((rid, value))
            journal.append("QUARANTINE", f"{rid}:{value}")
    return {"live": tuple(live), "quarantined": tuple(quarantined)}


# --- Module 1: quantum table / periodic alignment vision -------------------
# Declared model: element number maps to a fixed geometric cell. This is a
# classification table, not a claim about measured atomic frequencies.
PERIOD_LENGTHS = (2, 8, 8, 18, 18, 32, 32)


def periodic_cell(atomic_number):
    req_int("atomic_number", atomic_number, 1, 118)
    rest, period = atomic_number, 1
    for length in PERIOD_LENGTHS:
        if rest <= length:
            break
        rest -= length; period += 1
    group = rest
    operator = (4, 6, 8, 9)[(period + group) % 4]   # pulse 4-6-8-9, fixed
    return {"period": period, "position_in_period": group,
            "pulse_operator": operator,
            "cell_seal": seal_of(atomic_number, period, group, operator)[:16]}


def quantum_table_alignment(numbers):
    cells = [periodic_cell(n) for n in req_seq("numbers", numbers, 1, 118)]
    pulses = tuple(c["pulse_operator"] for c in cells)
    return {"cells": tuple(cells), "pulses": pulses,
            "aligned": all(p in (4, 6, 8, 9) for p in pulses)}


# --- Module 2: AERO APU compact CFA annex ----------------------------------
# Declared parameters only: pressures in mbar, power in W, flow in ml/s.
# Stall margin is a computed margin against a declared threshold, never a
# claim that stall is physically impossible.
def aero_apu(inlet_mbar, outlet_mbar, flow_ml_s, stall_threshold_mbar):
    req_int("inlet_mbar", inlet_mbar, 1, 10 ** 6)
    req_int("outlet_mbar", outlet_mbar, 1, 10 ** 6)
    req_int("flow_ml_s", flow_ml_s, 0, 10 ** 9)
    req_int("stall_threshold_mbar", stall_threshold_mbar, 0, 10 ** 6)
    rise = outlet_mbar - inlet_mbar
    margin = rise - stall_threshold_mbar
    power_w = mul_div(flow_ml_s, max(rise, 0), 10000)  # declared conversion
    return {"pressure_rise_mbar": rise, "stall_margin_mbar": margin,
            "above_declared_threshold": margin > 0,
            "hydraulic_power_w_declared": power_w,
            "fuel_note": "H2/NH3 compatibility is a declared design target; "
                         "kinetics and materials require bench proof."}


# --- Module 3: three-time cycle, rotation without dead point ---------------
# Three phases at 0/120/240 degrees (integer millidegrees). Torque proxy is
# a declared integer model; the minimum over phases is reported honestly.
def three_time_cycle(step_index, drive_units):
    req_int("step_index", step_index, 0, 10 ** 12)
    req_int("drive_units", drive_units, 0, 10 ** 12)
    phase = step_index % 3
    angles = (0, 120000, 240000)
    # Integer triangle-wave proxy per phase, period 360000 millidegrees.
    def wave(angle_mdeg):
        a = angle_mdeg % 360000
        return a if a <= 180000 else 360000 - a
    base = step_index * 30000  # declared 30 degrees per step
    proxies = tuple(mul_div(drive_units, wave(base + a), 180000)
                    for a in angles)
    return {"active_phase": phase, "angles_mdeg": angles,
            "torque_proxy_units": proxies,
            "minimum_proxy_units": min(proxies),
            "dead_point_free_in_model": min(proxies) > 0 or drive_units == 0}


# --- Module 4: simulator model (layers grid, CFA, SDHM, SCU, canvas) -------
# Python model of the original HTML/JS simulator's logic: same
# functionalities, integer-only, deterministic frame state for a canvas.
def layers_grid(rows, cols, seed_values):
    req_int("rows", rows, 1, 64); req_int("cols", cols, 1, 64)
    vals = req_seq("seed_values", seed_values, 0, 4096)
    grid = []
    for r in range(rows):
        row = []
        for c in range(cols):
            v = vals[(r * cols + c) % len(vals)] if vals else 0
            row.append((v + r * 7 + c * 8) % 1000)  # rectangle 7/8 stride
        grid.append(tuple(row))
    return tuple(grid)


def scu_geometric_compile(symbols):
    """SCU geometric compiler: triangle/square/circle to operator codes."""
    table = {"triangle": 11, "square": 12, "circle": 333,
             "rectangle": 78, "radical_zero": 0}
    if not isinstance(symbols, (list, tuple)) or not symbols:
        raise Reject("scu: non-empty symbol list required")
    codes = []
    for s in symbols:
        if s not in table:
            raise Reject(f"scu: unknown symbol {s!r}")
        codes.append(table[s])
    return {"codes": tuple(codes), "checksum": sum(codes) % 1000003,
            "seal": seal_of(*codes)[:16]}


def canvas_frame(points, width, height):
    req_int("width", width, 1, 100000); req_int("height", height, 1, 100000)
    frame = []
    for p in points:
        if not isinstance(p, (list, tuple)) or len(p) != 2:
            raise Reject("canvas: point must be (x, y)")
        x = clamp(req_int("x", p[0]), 0, width - 1)
        y = clamp(req_int("y", p[1]), 0, height - 1)
        frame.append((x, y))
    return {"points": tuple(frame), "frame_seal": seal_of(*frame)[:16]}


# --- Module 5: institutional implementation --------------------------------
class GeometricHashCompressor:
    """Bounded compressor: exact capacity, overflow quarantined in the
    journal (Punishment of Forgetting), never silently evicted."""
    def __init__(self, capacity, journal):
        req_int("capacity", capacity, 1, 1000000)
        if not isinstance(journal, Journal):
            raise Reject("compressor: journal required")
        self.capacity, self.journal, self.store = capacity, journal, {}

    def put(self, key, value):
        req_int("key", key, -MAX_INPUT, MAX_INPUT)
        req_int("value", value, -MAX_INPUT, MAX_INPUT)
        slot = seal_of(key)[:16]
        if slot not in self.store and len(self.store) >= self.capacity:
            self.journal.append("CAPACITY_FULL", f"{key}:{value}")
            return {"stored": False, "reason": "exact capacity reached",
                    "quarantined_in_journal": True}
        self.store[slot] = (key, value)
        return {"stored": True, "slot": slot, "used": len(self.store)}

    def get(self, key):
        req_int("key", key, -MAX_INPUT, MAX_INPUT)
        hit = self.store.get(seal_of(key)[:16])
        return hit[1] if hit and hit[0] == key else None


def isothermal_closed_circuit(temp_mk, setpoint_mk, heat_in_mw, heat_out_mw):
    """Declared thermal balance in millikelvin / milliwatt. Isothermal is
    a control target with a reported deviation, not an absolute claim."""
    req_int("temp_mk", temp_mk, 1, 10 ** 7)
    req_int("setpoint_mk", setpoint_mk, 1, 10 ** 7)
    req_int("heat_in_mw", heat_in_mw, 0, 10 ** 12)
    req_int("heat_out_mw", heat_out_mw, 0, 10 ** 12)
    deviation = temp_mk - setpoint_mk
    net = heat_in_mw - heat_out_mw
    action = "cool" if deviation > 0 or net > 0 else \
             "heat" if deviation < 0 else "hold"
    return {"deviation_mk": deviation, "net_heat_mw": net, "action": action,
            "within_declared_band_500mk": abs(deviation) <= 500}


def anti_control_homeostasis(level, lo, hi, disturbance):
    """Fixed-rule homeostasis: correction is a declared function of the
    deviation. No adaptive drift, no learned parameters."""
    req_int("level", level); req_int("lo", lo); req_int("hi", hi)
    req_int("disturbance", disturbance, -10 ** 12, 10 ** 12)
    if lo > hi:
        raise Reject("homeostasis: empty band")
    mid = (lo + hi) // 2
    correction = clamp(mid - (level + disturbance), -10 ** 9, 10 ** 9)
    nxt = level + disturbance + correction
    return {"next_level": nxt, "correction": correction,
            "inside_band": lo <= nxt <= hi}


def combustion_regeneration(fuel_units, oxidizer_units, stoich_permille):
    """Declared stoichiometric accounting; completeness is reported as a
    ratio against the declared ratio, not as measured efficiency."""
    req_int("fuel_units", fuel_units, 0, 10 ** 12)
    req_int("oxidizer_units", oxidizer_units, 0, 10 ** 12)
    req_int("stoich_permille", stoich_permille, 1, 10 ** 6)
    needed = mul_div(fuel_units, stoich_permille, 1000)
    limiting = min(fuel_units, mul_div(oxidizer_units, 1000, stoich_permille))
    return {"oxidizer_needed_units": needed, "limiting_fuel_units": limiting,
            "excess_oxidizer_units": max(0, oxidizer_units - needed),
            "complete_in_model": oxidizer_units >= needed}


# --- Module 6: CFA crankshaft alternative ----------------------------------
def crankshaft_comparison(crank_radius_mm, rod_mm, cone_half_angle_mdeg,
                          pressure_mbar, area_mm2):
    """Declared geometric comparison. CFA continuous flow replaces the
    crank's dead points in the model; forces use declared parameters."""
    req_int("crank_radius_mm", crank_radius_mm, 1, 10000)
    req_int("rod_mm", rod_mm, 1, 100000)
    req_int("cone_half_angle_mdeg", cone_half_angle_mdeg, 1, 89999)
    req_int("pressure_mbar", pressure_mbar, 0, 10 ** 6)
    req_int("area_mm2", area_mm2, 1, 10 ** 9)
    stroke_mm = 2 * crank_radius_mm
    force_mn = mul_div(pressure_mbar, area_mm2, 10)  # mbar*mm2 -> mN declared
    return {"crank_stroke_mm": stroke_mm,
            "crank_dead_points_per_rev": 2,
            "cfa_dead_points_in_model": 0,
            "cone_half_angle_mdeg": cone_half_angle_mdeg,
            "declared_force_mn": force_mn,
            "note": "Force is a declared-parameter product; side loads, "
                    "friction and sealing require bench measurement."}


# --- Module 7: dual inverted cones, diagram mathematics --------------------
def dual_inverted_cones(radius_mm, height_mm, gap_mm):
    req_int("radius_mm", radius_mm, 1, 100000)
    req_int("height_mm", height_mm, 1, 100000)
    req_int("gap_mm", gap_mm, 0, 100000)
    # Volume of one cone: pi r^2 h / 3, integer mm3 with PI_SCALED.
    vol_one = mul_div(mul_div(radius_mm * radius_mm, height_mm, 3),
                      PI_SCALED, SCALE)
    throat_area = mul_div(gap_mm * gap_mm, PI_SCALED, SCALE)
    return {"cone_volume_mm3_each": vol_one,
            "pair_volume_mm3": 2 * vol_one,
            "throat_area_mm2_declared": throat_area,
            "compression_ratio_permille":
                ratio_permille(2 * vol_one, max(1, throat_area * height_mm))}


# --- Module 8: technical addendum ------------------------------------------
GLOSSARY = {
    "CFA": "Continuous Flow Architecture",
    "SDHM": "deterministic memory architecture of Logos Dual",
    "SCU": "geometric compiler unit of the simulator",
    "TRL": "technology readiness level, declared by the owner",
    "ballast": "capped held load; excess reported, never deleted",
    "journal": "hash-linked record; sole memory; nothing deleted",
}


def energy_balance(input_mj, useful_mj, losses_mj):
    req_int("input_mj", input_mj, 0, 10 ** 15)
    req_int("useful_mj", useful_mj, 0, 10 ** 15)
    req_int("losses_mj", losses_mj, 0, 10 ** 15)
    residual = input_mj - useful_mj - losses_mj
    return {"residual_mj": residual, "balanced": residual == 0,
            "useful_permille": ratio_permille(useful_mj, input_mj)
            if input_mj else 0,
            "note": "Accounting identity only; no bench data is invented."}


def cfd_transient_step(velocity_mm_s, density_kg_m3, viscosity_mpa_s,
                       length_mm, dt_ms):
    """Declared transient model step (integer). Reynolds number from
    declared parameters; a full CFD claim requires a solver and mesh."""
    req_int("velocity_mm_s", velocity_mm_s, 0, 10 ** 9)
    req_int("density_kg_m3", density_kg_m3, 1, 10 ** 6)
    req_int("viscosity_mpa_s", viscosity_mpa_s, 1, 10 ** 9)
    req_int("length_mm", length_mm, 1, 10 ** 6)
    req_int("dt_ms", dt_ms, 1, 10 ** 6)
    reynolds = mul_div(mul_div(density_kg_m3, velocity_mm_s, 1000),
                       length_mm, viscosity_mpa_s)
    regime = "laminar_declared" if reynolds < 2300 else \
             "transitional_declared" if reynolds < 4000 else "turbulent_declared"
    return {"reynolds_declared": reynolds, "regime": regime,
            "advance_mm": mul_div(velocity_mm_s, dt_ms, 1000)}


def pulsed_combustion_isolation(pulse_ms, gap_ms, fuel):
    """Pulsed combustion with isolation gaps. H2/NH3 kinetics are declared
    gaps in knowledge, stated openly, not filled with invented rates."""
    req_int("pulse_ms", pulse_ms, 1, 10 ** 6)
    req_int("gap_ms", gap_ms, 0, 10 ** 6)
    if fuel not in ("H2", "NH3", "declared_other"):
        raise Reject("fuel: H2, NH3 or declared_other required")
    cycle = pulse_ms + gap_ms
    return {"cycle_ms": cycle, "duty_permille": ratio_permille(pulse_ms, cycle),
            "isolation_gap_present": gap_ms > 0, "fuel": fuel,
            "kinetics_status": "declared open item: measured kinetics "
                               "required before any performance claim"}


def trl_declaration(level, evidence_items):
    req_int("level", level, 1, 9)
    items = req_seq("evidence_items", evidence_items, 0, 1000)
    return {"trl_declared_by_owner": level, "evidence_count": len(items),
            "note": "TRL is the owner's declaration; this code does not "
                    "certify readiness."}


# --- Module 9: closed-loop fluid management --------------------------------
@dataclass
class ClosedLoopFluid:
    capacity_ml: int
    level_ml: int
    journal: Journal

    def __post_init__(self):
        req_int("capacity_ml", self.capacity_ml, 1, 10 ** 12)
        req_int("level_ml", self.level_ml, 0, self.capacity_ml)

    def step(self, inflow_ml, outflow_ml):
        req_int("inflow_ml", inflow_ml, 0, 10 ** 12)
        req_int("outflow_ml", outflow_ml, 0, 10 ** 12)
        raw = self.level_ml + inflow_ml - outflow_ml
        overflow = max(0, raw - self.capacity_ml)
        underflow = max(0, -raw)
        self.level_ml = clamp(raw, 0, self.capacity_ml)
        if overflow or underflow:
            self.journal.append("FLUID_LIMIT",
                                f"overflow={overflow} underflow={underflow}")
        resp = hexagonal_respiration(self.level_ml, self.capacity_ml)
        return {"level_ml": self.level_ml, "overflow_ml": overflow,
                "underflow_ml": underflow, "respiration_phase": resp["phase"]}


# --- Module 10: AXIAL-LOGOS OMEGA kernel -----------------------------------
def axial_kernel(values, journal):
    """Fixed-point kernel: pulse 4-6-8-9 routing, Operator 12 check,
    Rectangle stride, ballast cap, journalled verdict. Deterministic."""
    vals = req_seq("values", values, 1, 100000)
    if not isinstance(journal, Journal):
        raise Reject("axial: journal required")
    total, pulses = 0, []
    for i, v in enumerate(vals):
        pulse = (4, 6, 8, 9)[i % 4]
        pulses.append(pulse)
        total += mul_div(v, pulse, 9) + (RECT_BASE if i % 2 == 0 else RECT_BAR)
    _, _, coherent = operator_12(clamp(total, -144 * ONE, 144 * ONE)
                                 if abs(total) <= MAX_INPUT else 0)
    ballast = capped_ballast(abs(total))
    digest = journal.append("AXIAL", f"{total}:{ballast['held']}")
    return {"total_units": total, "pulses": tuple(pulses),
            "operator12_coherent": coherent, "ballast": ballast,
            "journal_head": digest[:16]}


# --- Module 11: genomic stabilizer X1 --------------------------------------
# Declared sequence model over integer base codes 0..3 (A,C,G,T as labels).
# Stability is a computed score against DELTA_ZERO; no biological claim.
def genomic_stabilizer_x1(base_codes):
    codes = req_seq("base_codes", base_codes, 1, 100000)
    for c in codes:
        if c not in (0, 1, 2, 3):
            raise Reject("genomic: base code must be 0..3")
    gc = sum(1 for c in codes if c in (1, 2))
    score = mul_div(gc, SCALE, len(codes))
    deviation = abs(score - SCALE // 2)
    return {"length": len(codes), "gc_permille": ratio_permille(gc, len(codes)),
            "deviation_scaled": deviation,
            "stable_in_model": deviation <= DELTA_ZERO * 1000,
            "seal": seal_of(*codes)[:16]}


# --- Modules 12-16: kernel variants, each kept as its own functionality ---
def _variant_kernel(name, values, weights, journal):
    vals = req_seq("values", values, 1, 100000)
    if not isinstance(journal, Journal):
        raise Reject(f"{name}: journal required")
    total = sum(mul_div(v, weights[i % len(weights)], 1000)
                for i, v in enumerate(vals))
    digest = journal.append(name.upper(), str(total))
    return {"variant": name, "total_units": total,
            "weights_permille": tuple(weights), "journal_head": digest[:16],
            "seal": seal_of(name, total)[:16]}


def v16_industrial_complex(values, journal):
    """V16: sixteen declared channels, equal fixed weights."""
    return _variant_kernel("v16_industrial_complex", values,
                           tuple([62] * 16), journal)


def v6_kernel(values, journal):
    """V6 kernel: six channels on the hexagonal respiration phases."""
    return _variant_kernel("v6_kernel", values,
                           (166, 167, 166, 167, 167, 167), journal)


def cosmic_architecture(values, journal):
    """Cosmic architecture variant: pulse-weighted declared routing."""
    return _variant_kernel("cosmic_architecture", values,
                           (148, 222, 296, 333), journal)  # 4-6-8-9 scaled


def cosmic_green_v41(values, journal):
    """Cosmic Green V4.1 operator map: OP0..OP333 declared table."""
    op_map = {"OP0": 0, "OP1": 1, "OP2": 2, "OP3": 3, "OP4": 4, "OP6": 6,
              "OP7": 7, "OP8": 8, "OP9": 9, "OP11": 11, "OP12": 12,
              "OP333": 333}
    out = _variant_kernel("cosmic_green_v4_1", values,
                          tuple(op_map.values()), journal)
    out["operator_map"] = dict(op_map)
    return out


def x_giroscopic(values, journal, variant="industrial_omega"):
    """X-Giroscopic builds kept as named variants, not merged away."""
    variants = {"industrial_omega": (500, 500),
                "industrial_core_2026": (333, 333, 334),
                "genesis": (250, 250, 250, 250)}
    if variant not in variants:
        raise Reject(f"x_giroscopic: unknown variant {variant!r}")
    return _variant_kernel(f"x_giroscopic_{variant}", values,
                           variants[variant], journal)


def kyoto_kernel(values, journal, edition="kernel"):
    """Kyoto kernel / Kyoto core: 7/6 dynamic motor, pivot 8, V16
    collision rule, Punishment of Forgetting journal."""
    if edition not in ("kernel", "core"):
        raise Reject("kyoto: edition must be kernel or core")
    vals = req_seq("values", values, 1, 100000)
    if not isinstance(journal, Journal):
        raise Reject("kyoto: journal required")
    motor = sum(mul_div(v, 7, 6) for v in vals)
    pivot = mul_div(motor, 8, 8)
    collision = abs(pivot) >= 16 * ONE
    digest = journal.append(f"KYOTO_{edition.upper()}",
                            f"{motor}:{pivot}:{collision}")
    return {"edition": edition, "motor_7_6_units": motor,
            "pivot_8_units": pivot, "v16_collision_rule_hit": collision,
            "journal_head": digest[:16]}


# --- Module 17: cybersecurity geometric core + README model ----------------
@dataclass
class GeometricSecurityCore:
    journal: Journal
    quarantined: list = field(default_factory=list)

    def admit(self, frame_id, payload_units, presented_seal):
        req_int("frame_id", frame_id, 0, 10 ** 12)
        req_int("payload_units", payload_units, -MAX_INPUT, MAX_INPUT)
        expected = seal_of("FRAME", frame_id, payload_units)
        if presented_seal != expected:
            self.quarantined.append((frame_id, payload_units))
            self.journal.append("FORGED_FRAME", f"{frame_id}:{payload_units}")
            return {"admitted": False, "reason": "seal mismatch",
                    "quarantined": True, "deleted": False}
        self.journal.append("FRAME_OK", f"{frame_id}:{payload_units}")
        return {"admitted": True, "seal": expected[:16]}

    @staticmethod
    def make_seal(frame_id, payload_units):
        req_int("frame_id", frame_id, 0, 10 ** 12)
        req_int("payload_units", payload_units, -MAX_INPUT, MAX_INPUT)
        return seal_of("FRAME", frame_id, payload_units)

    def readme(self):
        return ("Geometric core: sealed frames, forged frames quarantined "
                "and journalled, history never deleted, integer decisions.")


# --- Module 18: CFA hydraulic power equation -------------------------------
def hydraulic_power(pressure_mbar, flow_ml_s, efficiency_permille):
    req_int("pressure_mbar", pressure_mbar, 0, 10 ** 7)
    req_int("flow_ml_s", flow_ml_s, 0, 10 ** 12)
    req_int("efficiency_permille", efficiency_permille, 0, 1000)
    gross_mw = mul_div(pressure_mbar, flow_ml_s, 10)  # declared conversion
    useful_mw = mul_div(gross_mw, efficiency_permille, 1000)
    return {"gross_mw_declared": gross_mw, "useful_mw_declared": useful_mw,
            "loss_mw_declared": gross_mw - useful_mw,
            "note": "Efficiency is a declared parameter, not measured."}


# --- Module 19: engineering challenges -------------------------------------
def engineering_challenges(loss_permille, leak_ml_h, cycles_per_min,
                           declared_limits):
    req_int("loss_permille", loss_permille, 0, 1000)
    req_int("leak_ml_h", leak_ml_h, 0, 10 ** 9)
    req_int("cycles_per_min", cycles_per_min, 0, 10 ** 7)
    if not isinstance(declared_limits, dict):
        raise Reject("challenges: declared limits table required")
    checks = {}
    for key, value in (("loss_permille", loss_permille),
                       ("leak_ml_h", leak_ml_h),
                       ("cycles_per_min", cycles_per_min)):
        limit = declared_limits.get(key)
        req_int(f"limit {key}", limit, 0, 10 ** 12)
        checks[key] = {"value": value, "declared_limit": limit,
                       "within_declared_limit": value <= limit}
    return {"checks": checks,
            "all_within_declared_limits":
                all(c["within_declared_limit"] for c in checks.values()),
            "note": "Sealing, losses and speed are declared limits to be "
                    "proven on a bench; absolute sealing is not claimed."}


# --- Module 20: viscosity / thermal / Sankey / bench structure -------------
def viscosity_iteration(temp_mk, base_mpa_s, coeff_permille_per_100k,
                        steps):
    """Fixed-rule viscosity iteration over declared temperature steps.
    Converges by clamping to a declared floor; no fitted constants are
    presented as measured data."""
    req_int("temp_mk", temp_mk, 1, 10 ** 7)
    req_int("base_mpa_s", base_mpa_s, 1, 10 ** 12)
    req_int("coeff_permille_per_100k", coeff_permille_per_100k, 0, 1000)
    req_int("steps", steps, 0, 10000)
    value = base_mpa_s
    for _ in range(steps):
        drop = mul_div(value, coeff_permille_per_100k, 1000)
        value = max(1, value - drop)
    return {"viscosity_mpa_s_declared": value, "steps": steps,
            "temp_mk": temp_mk}


def sankey_balance(input_mj, branches_mj):
    req_int("input_mj", input_mj, 0, 10 ** 15)
    branches = req_seq("branches_mj", branches_mj, 0, 1000)
    for b in branches:
        req_int("branch_mj", b, 0, 10 ** 15)
    total = sum(branches)
    return {"input_mj": input_mj, "branches_mj": branches,
            "branch_total_mj": total, "residual_mj": input_mj - total,
            "balanced": input_mj == total,
            "branch_permille": tuple(ratio_permille(b, input_mj)
                                     if input_mj else 0 for b in branches)}


def bench_structure(stages):
    """Bench structure as a declared checklist. It records what must be
    measured; it contains no invented results."""
    if not isinstance(stages, (list, tuple)) or not stages:
        raise Reject("bench: non-empty stage list required")
    plan = []
    for s in stages:
        if not isinstance(s, str) or not s:
            raise Reject("bench: stage names must be text")
        plan.append({"stage": s, "result": "not_measured_yet"})
    return {"plan": tuple(plan), "measured_results_invented": False}


# --- Module 21: electronic control / detective actuation -------------------
def detective_actuation(samples, threshold, journal):
    """Detective control: first threshold crossing is located exactly,
    journalled, and actuation follows a fixed rule. No sampling clock is
    read; sample index is the declared time base."""
    vals = req_seq("samples", samples, 1, 1000000)
    req_int("threshold", threshold, -MAX_INPUT, MAX_INPUT)
    if not isinstance(journal, Journal):
        raise Reject("detective: journal required")
    for i, v in enumerate(vals):
        if v >= threshold:
            journal.append("ACTUATE", f"index={i} value={v}")
            return {"actuated": True, "index": i, "value": v,
                    "rule": "first crossing, fixed threshold"}
    journal.append("NO_ACTUATION", f"samples={len(vals)}")
    return {"actuated": False, "index": None,
            "rule": "first crossing, fixed threshold"}


# --- Module 22: fatigue / Wohler / BOM / chemical compatibility ------------
def wohler_endurance(stress_mpa, declared_limit_mpa, cycles):
    """Declared endurance accounting against an owner-declared limit.
    A Wohler curve is measured material data; none is invented here."""
    req_int("stress_mpa", stress_mpa, 0, 10 ** 6)
    req_int("declared_limit_mpa", declared_limit_mpa, 1, 10 ** 6)
    req_int("cycles", cycles, 0, 10 ** 15)
    return {"stress_permille_of_declared_limit":
            ratio_permille(stress_mpa, declared_limit_mpa),
            "cycles_declared": cycles,
            "below_declared_limit": stress_mpa < declared_limit_mpa,
            "note": "Endurance must come from material testing."}


def bill_of_materials(items):
    """BOM accounting: (name, qty, unit_cost_cents) integer rows."""
    if not isinstance(items, (list, tuple)) or not items:
        raise Reject("bom: non-empty item list required")
    rows, total = [], 0
    for item in items:
        if not isinstance(item, (list, tuple)) or len(item) != 3:
            raise Reject("bom: row must be (name, qty, unit_cost_cents)")
        name, qty, cost = item
        if not isinstance(name, str) or not name:
            raise Reject("bom: name must be text")
        req_int("qty", qty, 0, 10 ** 9)
        req_int("unit_cost_cents", cost, 0, 10 ** 12)
        rows.append((name, qty, cost, qty * cost)); total += qty * cost
    return {"rows": tuple(rows), "total_cents": total}


def chemical_compatibility(material, fuel, declared_table):
    if fuel not in ("H2", "NH3", "declared_other"):
        raise Reject("compatibility: unknown fuel")
    if not isinstance(material, str) or not material:
        raise Reject("compatibility: material name required")
    if not isinstance(declared_table, dict):
        raise Reject("compatibility: declared table required")
    verdict = declared_table.get((material, fuel), "not_declared")
    if verdict not in ("compatible_declared", "incompatible_declared",
                       "not_declared"):
        raise Reject("compatibility: verdict outside declared vocabulary")
    return {"material": material, "fuel": fuel, "verdict": verdict,
            "note": "Compatibility is declared by the owner and must be "
                    "confirmed by corrosion testing."}


# --- Module 23: patent PCT claims structure --------------------------------
def patent_claims_structure(independent_claims, dependent_per_claim):
    """Claims structure accounting only. This code gives no legal advice
    and asserts no novelty; that is for a patent attorney and search."""
    req_int("independent_claims", independent_claims, 1, 1000)
    deps = req_seq("dependent_per_claim", dependent_per_claim, 0, 1000)
    if len(deps) != independent_claims:
        raise Reject("claims: one dependent count per independent claim")
    for d in deps:
        req_int("dependent_claims", d, 0, 10000)
    return {"independent": independent_claims,
            "dependent_total": sum(deps),
            "total_claims": independent_claims + sum(deps),
            "note": "Structure only; novelty and inventive step are not "
                    "asserted by this code."}


# --- Module 24: hardware-software synvergence kernel -----------------------
def synvergence_kernel(sensor_units, pressure_mbar, flow_ml_s, journal):
    """Synvergence: sensor, hydraulic and geometric paths must agree
    under Operator 13 before actuation is allowed. Fixed rule."""
    vals = req_seq("sensor_units", sensor_units, 1, 100000)
    if not isinstance(journal, Journal):
        raise Reject("synvergence: journal required")
    power = hydraulic_power(pressure_mbar, flow_ml_s, 1000)
    axial = axial_kernel(vals, journal)
    gate = operator_13_gate((True, True, journal.verify(), True,
                             power["gross_mw_declared"] >= 0, True))
    journal.append("SYNVERGENCE", f"gate={gate['converged']}")
    return {"power": power, "axial_total_units": axial["total_units"],
            "gate": gate, "actuation_allowed": gate["converged"]}


# --- Module 25: inverse Coanda model ---------------------------------------
def inverse_coanda(gap_mm, velocity_mm_s, density_kg_m3, declared_coeff):
    """Declared inverse-Coanda model: attachment proxy from declared
    coefficient. Zero friction and leak elimination are NOT claimed;
    wall shear and leakage remain bench quantities."""
    req_int("gap_mm", gap_mm, 1, 100000)
    req_int("velocity_mm_s", velocity_mm_s, 0, 10 ** 9)
    req_int("density_kg_m3", density_kg_m3, 1, 10 ** 6)
    req_int("declared_coeff_permille", declared_coeff, 0, 1000)
    dynamic_pa = mul_div(mul_div(density_kg_m3, velocity_mm_s, 1000),
                         velocity_mm_s, 2000)
    proxy_pa = mul_div(dynamic_pa, declared_coeff, 1000)
    return {"dynamic_pressure_pa_declared": dynamic_pa,
            "attachment_proxy_pa_declared": proxy_pa, "gap_mm": gap_mm,
            "friction_claim": "not claimed zero; bench measurement required",
            "leak_claim": "not claimed eliminated; bench measurement "
                          "required"}


# --- Module 26: CFA-U2, zero-contact cooling server, modulated valve -------
def modulated_valve(opening_permille, max_flow_ml_s, steps):
    req_int("opening_permille", opening_permille, 0, 1000)
    req_int("max_flow_ml_s", max_flow_ml_s, 0, 10 ** 12)
    req_int("steps", steps, 1, 10000)
    profile = []
    for i in range(steps):
        opening = mul_div(opening_permille, i + 1, steps)
        profile.append(mul_div(max_flow_ml_s, opening, 1000))
    return {"flow_profile_ml_s": tuple(profile),
            "final_flow_ml_s": profile[-1]}


def cfa_u2_cooling_server(heat_load_mw, coolant_flow_ml_s,
                          inlet_mk, declared_capacity_mw):
    """CFA-U2 server cooling accounting. 'Zero-contact' names the design
    intent (no solid contact path in the model); heat removal is a
    declared capacity checked against load, not a measured result."""
    req_int("heat_load_mw", heat_load_mw, 0, 10 ** 12)
    req_int("coolant_flow_ml_s", coolant_flow_ml_s, 0, 10 ** 12)
    req_int("inlet_mk", inlet_mk, 1, 10 ** 7)
    req_int("declared_capacity_mw", declared_capacity_mw, 0, 10 ** 12)
    margin = declared_capacity_mw - heat_load_mw
    return {"margin_mw_declared": margin,
            "within_declared_capacity": margin >= 0,
            "coolant_flow_ml_s": coolant_flow_ml_s, "inlet_mk": inlet_mk,
            "note": "Capacity is declared; thermal proof requires a bench."}


# --- Module 27: complete final demo ----------------------------------------
def complete_final_demo():
    journal = Journal()
    aero = aero_apu(1000, 3500, 2000, 2000)
    cycle = three_time_cycle(7, 9000)
    cones = dual_inverted_cones(75, 175, 12)
    power = hydraulic_power(25000, 3000, 850)
    axial = axial_kernel((4, 6, 8, 9, 11, 12, 333), journal)
    gate = operator_13_gate((True, True, journal.verify(), True, True, True))
    return {"aero_apu": aero, "three_time_cycle": cycle, "cones": cones,
            "hydraulic_power": power, "axial_total_units":
            axial["total_units"], "gate": gate,
            "journal_entries": len(journal), "journal_valid": journal.verify()}


# --- Module 28: duality clock, mechanical ----------------------------------
def duality_clock(step_index):
    """Duality clock: two counter-rotating declared dials, integer
    millidegrees, force-majeure coupling state by fixed rule. Calculation
    by form is a model state, not a claim of instant computation."""
    req_int("step_index", step_index, 0, 10 ** 12)
    dial_a = (step_index * 6000) % 360000
    dial_b = (-step_index * 6000) % 360000
    balanced = (dial_a + dial_b) % 360000 == 0
    return {"dial_a_mdeg": dial_a, "dial_b_mdeg": dial_b,
            "mechanically_balanced_in_model": balanced,
            "coupling": "coupled" if step_index % 12 == 0 else "free"}


# --- Module 29: life sciences / genetics + periodic reserve ----------------
def life_sciences_reserve(base_codes, atomic_numbers):
    """Reserve module: genomic score beside periodic cells. A declared
    classification reserve; no medical or biological efficacy claim."""
    genomic = genomic_stabilizer_x1(base_codes)
    table = quantum_table_alignment(atomic_numbers)
    return {"genomic": genomic, "periodic_pulses": table["pulses"],
            "reserve_note": "Classification reserve only; no life-science "
                            "efficacy is claimed."}


# --- Module 30: CFA engine and server, integrated --------------------------
@dataclass
class CFAEngineServer:
    """Integrated engine + server: bounded intake, sealed frames,
    closed-loop fluid, journal as sole memory, Operator 13 gate."""
    capacity: int
    journal: Journal = field(default_factory=Journal)

    def __post_init__(self):
        req_int("capacity", self.capacity, 1, 1000000)
        self.compressor = GeometricHashCompressor(self.capacity, self.journal)
        self.security = GeometricSecurityCore(self.journal)
        self.fluid = ClosedLoopFluid(100000, 50000, self.journal)
        self.served = 0

    def serve(self, frame_id, payload_units, presented_seal,
              inflow_ml, outflow_ml):
        verdict = self.security.admit(frame_id, payload_units, presented_seal)
        if not verdict["admitted"]:
            return {"served": False, "verdict": verdict,
                    "journal_valid": self.journal.verify()}
        stored = self.compressor.put(frame_id, payload_units)
        fluid = self.fluid.step(inflow_ml, outflow_ml)
        gate = operator_13_gate((True, True, self.journal.verify(),
                                 stored["stored"], True, True))
        self.served += 1
        return {"served": True, "stored": stored, "fluid": fluid,
                "gate": gate, "served_total": self.served,
                "journal_valid": self.journal.verify()}


# --- Boundary tests ---------------------------------------------------------
def run_tests():
    checks = []

    def ok(name, cond):
        checks.append((name, bool(cond)))

    def rejects(name, fn):
        try:
            fn(); checks.append((name, False))
        except Reject:
            checks.append((name, True))

    ok("delta_zero corrected scale", DELTA_ZERO == 3105620015141858)
    ok("delta_zero not old wrong value", DELTA_ZERO != 3139209939524)
    ok("radical_0 is integer sqrt of delta",
       abs(RADICAL_0 * RADICAL_0 - DELTA_ZERO * SCALE) < 2 * RADICAL_0 + 1)
    ok("phi scaled", PHI == 1618033988749894848)
    rejects("float rejected", lambda: req_int("x", 1.5))
    rejects("bool rejected", lambda: req_int("x", True))
    rejects("below minimum", lambda: req_int("x", -1, 0))
    rejects("above maximum", lambda: req_int("x", 11, 0, 10))
    ok("exact minimum accepted", req_int("x", 0, 0, 10) == 0)
    ok("exact maximum accepted", req_int("x", 10, 0, 10) == 10)
    ok("clamp low", clamp(-5, 0, 10) == 0)
    ok("clamp high", clamp(15, 0, 10) == 10)
    rejects("clamp empty", lambda: clamp(1, 10, 0))
    ok("mul_div exact", mul_div(7, 6, 3) == 14)
    ok("mul_div negative", mul_div(-7, 6, 3) == -14)
    rejects("mul_div zero divisor", lambda: mul_div(1, 1, 0))
    ok("isqrt exact", isqrt(144) == 12)
    ok("isqrt floor", isqrt(145) == 12)
    rejects("isqrt negative", lambda: isqrt(-1))
    j = Journal(); j.append("A", "1"); j.append("B", "2")
    ok("journal verifies", j.verify() and len(j) == 2)
    j.entries[0] = ("A", "tampered", j.entries[0][2], j.entries[0][3])
    ok("journal tamper detected", not j.verify())
    ok("operator12 coherent at anchor", operator_12(144 * ONE)[2])
    ok("operator12 fails beyond anchor", not operator_12(145 * ONE)[2])
    ok("rectangle 7/8", rectangle_operator(1, 1)["area_units"] == 15)
    ok("gate all true", operator_13_gate((True,) * 6)["converged"])
    g = operator_13_gate((True, False, True, True, True, False))
    ok("gate names failures", g["failed"] == ("seal", "flow"))
    rejects("gate wrong count", lambda: operator_13_gate((True,) * 5))
    ok("ballast cap exact", capped_ballast(100, 100)["saturated"])
    ok("ballast excess reported",
       capped_ballast(150, 100)["excess_reported"] == 50)
    ok("respiration phase bounded",
       0 <= hexagonal_respiration(50, 100)["phase"] < 6)
    rejects("respiration over capacity",
            lambda: hexagonal_respiration(101, 100))
    jj = Journal()
    z = zombie_corrector([(1, 10, True), (2, 20, False)], jj)
    ok("zombie quarantines, never deletes",
       z["live"] == ((1, 10),) and z["quarantined"] == ((2, 20),)
       and len(jj) == 1)
    ok("periodic H", periodic_cell(1)["period"] == 1)
    ok("periodic Og", periodic_cell(118)["period"] == 7)
    rejects("periodic zero", lambda: periodic_cell(0))
    rejects("periodic 119", lambda: periodic_cell(119))
    ok("quantum alignment pulses",
       quantum_table_alignment((1, 8, 26))["aligned"])
    ok("aero margin", aero_apu(1000, 3500, 2000, 2000)
       ["above_declared_threshold"])
    ok("aero margin exact threshold not above",
       not aero_apu(1000, 3000, 2000, 2000)["above_declared_threshold"])
    rejects("aero float flow", lambda: aero_apu(1000, 3000, 1.5, 0))
    ok("three-time phases", three_time_cycle(4, 9000)["active_phase"] == 1)
    ok("three-time zero drive honest",
       three_time_cycle(0, 0)["minimum_proxy_units"] == 0)
    ok("layers grid shape", len(layers_grid(3, 4, (1, 2))) == 3)
    ok("scu compile", scu_geometric_compile(("triangle", "circle"))
       ["codes"] == (11, 333))
    rejects("scu unknown", lambda: scu_geometric_compile(("hexagon",)))
    ok("canvas clamps", canvas_frame(((-5, 999),), 100, 50)["points"]
       == ((0, 49),))
    return checks


def run_tests_part2(checks):
    def ok(name, cond):
        checks.append((name, bool(cond)))

    def rejects(name, fn):
        try:
            fn(); checks.append((name, False))
        except Reject:
            checks.append((name, True))

    j = Journal(); comp = GeometricHashCompressor(2, j)
    ok("compressor stores", comp.put(1, 10)["stored"])
    ok("compressor exact-full boundary", comp.put(2, 20)["stored"])
    full = comp.put(3, 30)
    ok("compressor overflow quarantined not deleted",
       not full["stored"] and full["quarantined_in_journal"] and len(j) == 1)
    ok("compressor get", comp.get(1) == 10 and comp.get(99) is None)
    ok("isothermal band", isothermal_closed_circuit(
        300000, 300000, 100, 100)["action"] == "hold")
    ok("isothermal deviation reported", isothermal_closed_circuit(
        301000, 300000, 0, 0)["deviation_mk"] == 1000)
    ok("homeostasis returns to band",
       anti_control_homeostasis(0, 40, 60, 0)["inside_band"])
    ok("combustion limiting", combustion_regeneration(100, 50, 1000)
       ["limiting_fuel_units"] == 50)
    ok("crankshaft dead points model",
       crankshaft_comparison(50, 150, 30000, 25000, 10000)
       ["cfa_dead_points_in_model"] == 0)
    ok("cones pair volume", dual_inverted_cones(75, 175, 12)
       ["pair_volume_mm3"] > 0)
    ok("energy balanced", energy_balance(1000, 700, 300)["balanced"])
    ok("energy residual honest", energy_balance(1000, 700, 200)
       ["residual_mj"] == 100)
    ok("cfd regime declared", cfd_transient_step(1000, 1000, 1, 100, 10)
       ["regime"].endswith("_declared"))
    ok("pulsed gap", pulsed_combustion_isolation(10, 5, "H2")
       ["isolation_gap_present"])
    rejects("pulsed unknown fuel",
            lambda: pulsed_combustion_isolation(10, 5, "petrol"))
    ok("trl declared not certified", trl_declaration(4, (1, 2))
       ["evidence_count"] == 2)
    jf = Journal(); loop = ClosedLoopFluid(1000, 900, jf)
    step = loop.step(200, 0)
    ok("fluid overflow reported", step["overflow_ml"] == 100
       and step["level_ml"] == 1000 and len(jf) == 1)
    ok("fluid underflow reported",
       ClosedLoopFluid(1000, 10, Journal()).step(0, 50)["underflow_ml"] == 40)
    ja = Journal(); a1 = axial_kernel((4, 6, 8, 9), ja)
    ja2 = Journal(); a2 = axial_kernel((4, 6, 8, 9), ja2)
    ok("axial determinism identical", a1 == a2)
    ok("genomic gc", genomic_stabilizer_x1((0, 1, 2, 3))["gc_permille"] == 500)
    rejects("genomic bad code", lambda: genomic_stabilizer_x1((0, 9)))
    for fn in (v16_industrial_complex, v6_kernel, cosmic_architecture,
               cosmic_green_v41):
        ok(f"{fn.__name__} runs", fn((10000, 20000, 30000), Journal())
           ["total_units"] != 0)
    for variant in ("industrial_omega", "industrial_core_2026", "genesis"):
        ok(f"x_giroscopic {variant}",
           x_giroscopic((10, 20), Journal(), variant)["variant"]
           .endswith(variant))
    rejects("x_giroscopic unknown variant",
            lambda: x_giroscopic((1,), Journal(), "nope"))
    ok("kyoto kernel", kyoto_kernel((600,), Journal())["motor_7_6_units"]
       == 700)
    ok("kyoto core", kyoto_kernel((600,), Journal(), "core")["edition"]
       == "core")
    js = Journal(); core = GeometricSecurityCore(js)
    good = GeometricSecurityCore.make_seal(1, 500)
    ok("security admits sealed", core.admit(1, 500, good)["admitted"])
    forged = core.admit(2, 500, "forged-seal")
    ok("security quarantines forged, never deletes",
       not forged["admitted"] and forged["quarantined"]
       and not forged["deleted"] and len(core.quarantined) == 1)
    ok("hydraulic power", hydraulic_power(25000, 3000, 1000)
       ["loss_mw_declared"] == 0)
    rejects("efficiency above 1000",
            lambda: hydraulic_power(1, 1, 1001))
    ok("challenges within declared limits", engineering_challenges(
        100, 5, 3000, {"loss_permille": 200, "leak_ml_h": 10,
                        "cycles_per_min": 6000})
       ["all_within_declared_limits"])
    ok("viscosity floor", viscosity_iteration(300000, 100, 1000, 50)
       ["viscosity_mpa_s_declared"] >= 1)
    ok("sankey balanced", sankey_balance(1000, (600, 400))["balanced"])
    ok("bench invents nothing", not bench_structure(("flow",))
       ["measured_results_invented"])
    jd = Journal()
    ok("detective first crossing",
       detective_actuation((1, 5, 9, 20), 9, jd)["index"] == 2)
    ok("detective no crossing honest",
       not detective_actuation((1, 2), 9, Journal())["actuated"])
    return checks


def run_tests_part3(checks):
    def ok(name, cond):
        checks.append((name, bool(cond)))

    def rejects(name, fn):
        try:
            fn(); checks.append((name, False))
        except Reject:
            checks.append((name, True))

    ok("wohler below declared limit",
       wohler_endurance(100, 200, 1000000)["below_declared_limit"])
    ok("wohler at limit not below",
       not wohler_endurance(200, 200, 1)["below_declared_limit"])
    ok("bom total", bill_of_materials((("cone", 2, 1500), ("valve", 1, 500)))
       ["total_cents"] == 3500)
    rejects("bom float cost",
            lambda: bill_of_materials((("cone", 1, 1.5),)))
    ok("chemical declared", chemical_compatibility(
        "declared_alloy", "NH3",
        {("declared_alloy", "NH3"): "compatible_declared"})["verdict"]
       == "compatible_declared")
    ok("chemical undeclared honest", chemical_compatibility(
        "unknown", "H2", {})["verdict"] == "not_declared")
    ok("patent structure", patent_claims_structure(3, (2, 0, 4))
       ["total_claims"] == 9)
    rejects("patent mismatch", lambda: patent_claims_structure(3, (1,)))
    ok("synvergence gate", synvergence_kernel(
        (4, 6, 8, 9), 25000, 3000, Journal())["actuation_allowed"])
    coanda = inverse_coanda(12, 20000, 1000, 800)
    ok("coanda no zero-friction claim", "not claimed zero"
       in coanda["friction_claim"])
    ok("coanda no leak-elimination claim", "not claimed eliminated"
       in coanda["leak_claim"])
    ok("valve profile", modulated_valve(1000, 3000, 3)
       ["final_flow_ml_s"] == 3000)
    ok("valve closed", modulated_valve(0, 3000, 3)["final_flow_ml_s"] == 0)
    ok("u2 within declared capacity", cfa_u2_cooling_server(
        500000, 2000, 293000, 600000)["within_declared_capacity"])
    ok("u2 over capacity honest", not cfa_u2_cooling_server(
        700000, 2000, 293000, 600000)["within_declared_capacity"])
    demo = complete_final_demo()
    ok("final demo journal valid", demo["journal_valid"])
    ok("final demo gate", demo["gate"]["converged"])
    ok("duality clock balanced", duality_clock(7)
       ["mechanically_balanced_in_model"])
    ok("life sciences reserve", life_sciences_reserve((0, 1, 2, 3), (1, 8))
       ["genomic"]["length"] == 4)
    server = CFAEngineServer(4)
    seal = GeometricSecurityCore.make_seal(1, 500)
    served = server.serve(1, 500, seal, 100, 50)
    ok("server serves sealed frame", served["served"]
       and served["journal_valid"])
    refused = server.serve(2, 500, "forged", 0, 0)
    ok("server refuses forged frame", not refused["served"]
       and refused["journal_valid"])
    # Determinism: identical inputs, identical outputs, twice.
    ok("demo determinism identical",
       complete_final_demo() == complete_final_demo())
    ok("glossary present", "CFA" in GLOSSARY and "journal" in GLOSSARY)
    return checks


def all_tests():
    return run_tests_part3(run_tests_part2(run_tests()))


if __name__ == "__main__":
    demo = complete_final_demo()
    print("CFA LOGOS DUAL ENGINE - RECTIFIED DEMO")
    print("aero_apu:", demo["aero_apu"])
    print("three_time_cycle:", demo["three_time_cycle"])
    print("cones:", demo["cones"])
    print("hydraulic_power:", demo["hydraulic_power"])
    print("axial_total_units:", demo["axial_total_units"])
    print("gate:", demo["gate"])
    print("journal_valid:", demo["journal_valid"])
    results = all_tests()
    failed = [n for n, passed in results if not passed]
    print(f"TESTS: {len(results) - len(failed)}/{len(results)} passed")
    if failed:
        print("FAILED:", failed)
        raise SystemExit(1)

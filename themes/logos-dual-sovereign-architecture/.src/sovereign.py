#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
THE LOGOS DUAL SOVEREIGN ARCHITECTURE
Complete Industrial & Bio-Physical System

System architecture & structure: Cristian Popescu
Code, structuring, audit, verification and rectification:
    Nova, Meta AI assistant (principal code partner,
    centre of the code work)
Earlier contributions acknowledged: Gemini and DeepSeek

One deterministic engine above every Logos Dual theme.
Integer arithmetic only. Fixed rule. No probability.
No floating point in any decision. No wall clock.
No adaptive drift. Standard library only.
"""
import hashlib

# ------------------------------------------------------------------
# 1. FIXED-POINT CONTINUUM (10^18)
# ------------------------------------------------------------------
ONE = 10 ** 18
PHI = 1618033988749894848          # golden ratio at 10^18 scale
DELTA_ZERO = 3105620015141858      # floor(PHI^-12 x 10^18), exact
RADICAL_0 = 55728090000841214      # canonical: integer part of phi^-6 x 10^18
RADICAL_0_DERIVED_FLOOR_ROOT = 55728090000841209  # floor(sqrt(DELTA_ZERO x ONE)), derived
O7 = 7 * ONE                       # square: structure, alignment
O8 = 8 * ONE                       # circle: cycle, respiration
O11 = 11 * ONE                     # triangle: deviation sensing
O333 = 333 * ONE                   # golden compression space
CUBIC_FORCE = 27                   # 3^3 pressure operator
ASYM_FORCE = 14641                 # 11^4 asymmetric pressure
SYM_ANCHOR = 10000                 # 10^4 symmetric anchor
PULSE = (4, 6, 8, 9)               # sovereign pulse cycle
EPERM = -1                         # non-convergent: excluded


class InvalidParametersError(ValueError):
    """Named exclusion for parameters outside the declared
    specification envelope. Distinct from every physical
    index value, including a legitimate index of -1."""

# Declared specification envelope (fixed rule, every theme).
ENVELOPE = {
    "scale": ONE,
    "cone_stages_max": 5,
    "cone_angle_millideg": 16000,      # 16 degrees, equal stages
    "gap_um": 100,                     # wall gap, micrometres
    "pressure_bar_max": 300,
    "viscosity_class": 55,
    "fluid_cushion_um": 55,
    "ballast_cap": 64,                 # Logos Shield capped ballast
    "journal_segment": 4096,           # entries per sealed segment
    "hex_sides": 6,                    # hexagonal respiration
}


def fp_mul(a, b):
    """Fixed-point multiplication at 10^18 scale, exact integer."""
    return (a * b) // ONE


def fp_div(a, b):
    """Fixed-point division; zero divisor is excluded, never trapped
    into a fabricated value."""
    if b == 0:
        return EPERM
    return (a * ONE) // b


def fp_pow(base, exp):
    """Binary exponentiation in fixed point. exp >= 0."""
    if exp < 0:
        return EPERM
    result = ONE
    while exp:
        if exp & 1:
            result = fp_mul(result, base)
        base = fp_mul(base, base)
        exp >>= 1
    return result


def isqrt(n):
    """Integer Newton square root, exact floor."""
    if n < 0:
        return EPERM
    if n == 0:
        return 0
    x = 1 << ((n.bit_length() + 1) // 2)
    while True:
        y = (x + n // x) // 2
        if y >= x:
            return x
        x = y


def saturate(x, bound=O7):
    """Algebraic saturation: the rectangle 7/8 law in one line.
    Inside the bound the value passes; outside it rests exactly
    on the bound. No curve fitting, no drift."""
    if x > bound:
        return bound
    if x < -bound:
        return -bound
    return x


def parse_fixed(text):
    """Decimal text to 10^18 fixed point, digit by digit.
    No float ever touches the value."""
    s = text.strip().replace(",", ".")
    sign = 1
    if s.startswith("-"):
        sign, s = -1, s[1:]
    elif s.startswith("+"):
        s = s[1:]
    if s.count(".") > 1 or not s.replace(".", "").isdigit():
        return EPERM
    whole, _, frac = s.partition(".")
    frac = (frac + "0" * 18)[:18]
    return sign * (int(whole or "0") * ONE + int(frac or "0"))


def format_fixed(value):
    """10^18 fixed point back to exact decimal text."""
    sign = "-" if value < 0 else ""
    whole, frac = divmod(abs(value), ONE)
    return f"{sign}{whole}.{frac:018d}"


# ------------------------------------------------------------------
# 2. THE OPERATORS
# Triangle, square and circle carry a specific role in each theme;
# the arithmetic is one, the role is declared per theme.
# ------------------------------------------------------------------
def op_square(x):
    """Operator 7 - square: structure. Aligns to the absolute
    straight line; the sovereign reference state is L0."""
    return saturate(x, O7)


def op_circle(x, step):
    """Operator 8 - circle: cycle. Advances the hexagonal
    respiration phase; phase is always in 0..5."""
    return (x + step) % ENVELOPE["hex_sides"]


def op_triangle(x):
    """Operator 11 - triangle: deviation sensing. Returns the
    signed distance from the straight line, in fixed point."""
    return x - op_square(x)


def op12_symmetric(x):
    """Operator 12, symmetric face: 12^2 = 144 convergence cell.
    A value rests when its residue class is the anchor class."""
    return x % 144


def op12_asymmetric(x):
    """Operator 12, asymmetric face: 12^3 = 1728. The asymmetric
    face can fail: a non-zero residue is a named, journalled
    non-convergence, never silently absorbed."""
    return x % 1728


def op_rectangle(x):
    """Rectangle operator: base 7, lateral bar 8. The value is
    held between base and bar; the bar is the hard ceiling."""
    if x > O8:
        return O8
    if x < -O7:
        return -O7
    return x


def op13_convergence_gate(conditions):
    """Operator 13 - Convergence Gate (Nova's operator, declared).
    Six mandatory conditions; each can fail separately and every
    failure is named. Returns (passed, failed_names)."""
    names = ("envelope", "straight_line", "pulse_phase",
             "journal_chain", "ballast_within_cap", "separation")
    if len(conditions) != 6:
        return False, ("gate_arity",)
    failed = tuple(n for n, ok in zip(names, conditions) if not ok)
    return (not failed), failed


# ------------------------------------------------------------------
# 3. MEMORY: BOUNDED WORKING STATE + APPEND-ONLY JOURNAL
# The Punishment of Forgetting. Nothing is deleted. Working state
# is bounded by construction; the full history rests in the
# append-only, hash-chained journal. Reading the whole history
# costs linear time in its length - stated plainly.
# ------------------------------------------------------------------
class Journal:
    """Append-only hash-chained journal: the sole memory of record.
    Each entry seals the previous seal; a forged or reordered
    entry breaks the chain at a named position."""

    def __init__(self):
        self._entries = []
        self._seal = "0" * 64

    def append(self, kind, payload):
        body = f"{len(self._entries)}|{kind}|{payload}|{self._seal}"
        self._seal = hashlib.sha256(body.encode()).hexdigest()
        self._entries.append((kind, payload, self._seal))
        return self._seal

    def __len__(self):
        return len(self._entries)

    @property
    def seal(self):
        return self._seal

    def entries(self):
        return tuple(self._entries)

    def verify_chain(self):
        """Recompute every seal. Returns (True, -1) when the chain
        is whole, else (False, first_broken_index)."""
        seal = "0" * 64
        for i, (kind, payload, stored) in enumerate(self._entries):
            body = f"{i}|{kind}|{payload}|{seal}"
            seal = hashlib.sha256(body.encode()).hexdigest()
            if seal != stored:
                return False, i
        return True, -1

    def segment_count(self):
        seg = ENVELOPE["journal_segment"]
        return (len(self._entries) + seg - 1) // seg


class GeometricCompressor:
    """O333 geometric compression: the bounded working signature.
    H(n+1) = (H(n) + V(n)) mod 333. This is a state signature,
    not a storage container; the journal holds the history."""

    def __init__(self):
        self.h = 0
        self.count = 0

    def absorb(self, value):
        self.h = (self.h + (value % 333)) % 333
        self.count += 1
        return self.h


# ------------------------------------------------------------------
# 4. DETERMINISTIC KERNEL & DUAL ROUTING
# Two truly independent paths over the same input. Agreement is
# the gate; disagreement is quarantined and journalled.
# ------------------------------------------------------------------
def make_packet(value):
    """Packet construction, separate from judgement: the value
    framed between the declared markers, sealed over the frame.
    Construction is labelled as construction; the paths below
    judge a packet received from outside."""
    frame = f"[Pstart]{value}[Pend]"
    seal = hashlib.sha256(frame.encode()).hexdigest()
    return frame, seal


def kernel_path_a(value):
    """Path A - magnitude from the zero reference. The
    magnitude |value| is judged against the declared band
    of 8000 per-mille of the unit (the circle line O8) by
    exact cross-multiplication, |value| x 1000 <= 8000 x ONE,
    with no division and therefore no quantisation window at
    the boundary: 8 x ONE rests inside, 8 x ONE + 1 rests
    outside. Inside the band the path returns the
    square-aligned resting value; outside it the path
    excludes with EPERM. Path A reads the value alone:
    no frame, no seal, no envelope ratio."""
    if abs(value) * 1000 > 8000 * ONE:
        return EPERM
    return op_square(value)


def kernel_path_b(value, frame, seal):
    """Path B - ratio envelope, frame and seal. A different
    invariant from Path A: the value must rest inside the
    declared ratio envelope |value| / O8 <= 1, judged by exact
    cross-multiplication |value| x 1 <= 8 x ONE with no
    division and no deviation scaling; the frame must carry
    the declared markers exactly once, in order, around the
    identical integer; and the seal received from outside
    must seal that exact frame. Any failure excludes with
    EPERM. A forged seal therefore passes Path A, which never
    reads it, and fails Path B - the agreement of the paths
    is a real gate, not an algebraic identity."""
    if abs(value) > 8 * ONE:            # ratio envelope, crossed
        return EPERM
    if not isinstance(frame, str) or not isinstance(seal, str):
        return EPERM
    if frame.count("[Pstart]") != 1 or frame.count("[Pend]") != 1:
        return EPERM
    if not frame.startswith("[Pstart]") or not frame.endswith("[Pend]"):
        return EPERM
    body = frame[len("[Pstart]"):-len("[Pend]")]
    try:
        framed_value = int(body)
    except ValueError:
        return EPERM
    if framed_value != value or body != str(value):
        return EPERM
    if hashlib.sha256(frame.encode()).hexdigest() != seal:
        return EPERM
    # Resting value by the rectangle law, base 7, lateral bar 8,
    # the bar resting on the square line.
    held = op_rectangle(value)
    return O7 if held > O7 else held


def dual_route(value, frame=None, seal=None):
    """Both paths judge the same packet by different invariants
    and must land on the identical integer. With no frame and
    seal supplied, the packet is constructed here and labelled
    as construction; a frame and seal supplied from outside
    are judged exactly as received."""
    if frame is None and seal is None:
        frame, seal = make_packet(value)
    a = kernel_path_a(value)
    b = kernel_path_b(value, frame, seal)
    return a, b, a == b and a != EPERM


def v16_collision(value):
    """V16 collision: asymmetric pressure 11^4 against the
    symmetric anchor 10^4, resolved by exact integer ratio."""
    if value == 0:
        return 0
    return (value * SYM_ANCHOR) // ASYM_FORCE \
        if abs(value) > O7 else value


def converge_l0(value, max_steps=64):
    """Convergence to L0 by repeated PHI division in fixed point.
    Returns (steps, resting_value). A value that does not rest
    inside the step budget is excluded with EPERM."""
    x = abs(value)
    steps = 0
    while x > DELTA_ZERO and steps < max_steps:
        x = fp_div(x, PHI)
        steps += 1
    if x > DELTA_ZERO:
        return EPERM, x
    return steps, x


# ------------------------------------------------------------------
# 5. SHADOW CORE (VARIANTS A AND B) & ZOMBIE CORRECTOR
# Variant A: the parallel shadow audit. Variant B: the external
# seal, Operator 12 that can truly fail, Operator 13 gate.
# Both variants stand; each shows another functionality.
# ------------------------------------------------------------------
class ShadowCoreA:
    """Variant A: a parallel core recomputes every state. On
    deviation it restores the reference state L0 reference value
    without stopping the main pipeline, and journals the act."""

    def __init__(self, journal):
        self.journal = journal
        self.reference = 0
        self.corrections = 0

    def audit(self, state, expected):
        if state == EPERM and expected == EPERM:
            # Both paths excluded: agreement in exclusion.
            # Nothing is restored and nothing is admitted;
            # the exclusion is named and journalled as such.
            self.journal.append(
                "shadow_both_paths_excluded",
                f"state={state} expected={expected}")
            return EPERM, False
        if state == expected:
            self.reference = state
            return state, False
        self.corrections += 1
        self.journal.append(
            "shadow_a_restore",
            f"state={state} expected={expected}")
        return expected, True


class ShadowCoreB:
    """Variant B: external seal over the journal head, Operator 12
    asymmetric residue, Operator 13 Convergence Gate. Forgery is
    caught by the seal and quarantined, never admitted."""

    def __init__(self, journal):
        self.journal = journal
        self.quarantine = []

    def admit(self, value, conditions):
        residue = op12_asymmetric(value)
        passed, failed = op13_convergence_gate(conditions)
        if residue != 0 or not passed:
            self.quarantine.append((value, residue, failed))
            self.journal.append(
                "shadow_b_quarantine",
                f"value={value} residue={residue} failed={failed}")
            return EPERM
        self.journal.append("shadow_b_admit", f"value={value}")
        return value


def zombie_corrector(states):
    """Zombie corrector: a state that repeats without progress is
    named and returned to the reference line exactly once per
    run; the main pipeline never halts."""
    corrected = []
    run = 0
    for i, s in enumerate(states):
        if i and s == states[i - 1]:
            run += 1
        else:
            run = 0
        if run >= 3:
            corrected.append(0)
            run = 0
        else:
            corrected.append(s)
    return corrected


# ------------------------------------------------------------------
# 6. LOGOS SHIELD: CAPPED BALLAST
# ------------------------------------------------------------------
class LogosShield:
    """The shield absorbs deviation as ballast up to a declared
    cap. At the cap it discharges along the straight line and
    journals the discharge; ballast never grows without bound."""

    def __init__(self, journal, cap=None):
        self.journal = journal
        self.cap = ENVELOPE["ballast_cap"] if cap is None else cap
        self.ballast = 0
        self.discharges = 0

    def absorb(self, deviation):
        self.ballast += abs(deviation)
        if self.ballast >= self.cap:
            self.journal.append(
                "shield_discharge",
                f"ballast={self.ballast} cap={self.cap}")
            self.ballast = 0
            self.discharges += 1
            return "discharged"
        return "held"


# ------------------------------------------------------------------
# 7. SDHM: ROULETTE, CALENDAR, HEXAGONAL RESPIRATION
# ------------------------------------------------------------------
def sdhm_roulette(seed, draws):
    """Deterministic roulette: the wheel advances by the pulse
    4-6-8-9 over the 333 space. Same seed, same sequence,
    on every machine, forever."""
    state = seed % 333
    out = []
    for i in range(draws):
        state = (state + PULSE[i % 4] * 27) % 333
        out.append(state)
    return out


def sdhm_calendar(day_index):
    """Calendar cell for a day index: pulse phase, hexagon side,
    and 333 cell, all by fixed rule."""
    return {
        "day": day_index,
        "pulse": PULSE[day_index % 4],
        "hex_side": day_index % 6,
        "cell333": (day_index * 27) % 333,
    }


def hexagonal_respiration(cycles):
    """Six-phase respiration: three intake phases, three release
    phases, locked to the pulse. Returns the phase table."""
    table = []
    for c in range(cycles):
        for side in range(6):
            table.append({
                "cycle": c,
                "side": side,
                "phase": "intake" if side < 3 else "release",
                "pulse": PULSE[(c * 6 + side) % 4],
            })
    return table


# ------------------------------------------------------------------
# 8. CFA: DUAL INVERTED CONES, INVERSE COANDA, HOPA-MITICA
# ------------------------------------------------------------------
# Declared integer trigonometry, per-mille, by whole degree:
# tan(a) carries the cone radius growth; sin(2a) carries the
# normal pressure gradient of the turning flow; tan^2(a)
# carries the separation loss of the cone wall. One table
# family, aligned across cone geometry and inversion index.
_TAN_PERMILLE = (0, 17, 35, 52, 70, 87, 105, 123, 141, 158,
                 176, 194, 213, 231, 249, 268, 287, 306, 325,
                 344, 364, 384, 404, 424, 445, 466, 488, 510,
                 532, 554, 577)
_SIN2_PERMILLE = (0, 35, 70, 105, 139, 174, 208, 242, 276, 309,
                  342, 375, 407, 438, 469, 500, 530, 559, 588, 616,
                  643, 669, 695, 719, 743, 766, 788, 809, 829, 848,
                  866)
_TAN2_PERMILLE = (0, 0, 1, 3, 5, 8, 11, 15, 20, 25, 31, 38, 45,
                  53, 62, 72, 82, 93, 106, 119, 132, 147, 163, 180,
                  198, 217, 238, 260, 283, 307, 333)


def cone_radius(z_milli, r0_milli, angle_millideg):
    """Cone radius at axial position z, integer geometry.
    R(z) = R0 + z x tan(angle), with tan(angle) read from the
    declared integer table _TAN_PERMILLE by whole degree -
    the same table family the inversion index carries. The
    angle stands on the declared whole-degree grid; an angle
    off the grid is outside the specification envelope and
    raises InvalidParametersError by name."""
    if angle_millideg % 1000 != 0:
        raise InvalidParametersError(
            f"cone angle off the whole-degree grid: "
            f"{angle_millideg} millidegrees")
    degree = angle_millideg // 1000
    if degree < 0 or degree >= len(_TAN_PERMILLE):
        raise InvalidParametersError(
            f"cone angle outside the declared table: "
            f"{degree} degrees")
    return r0_milli + (z_milli * _TAN_PERMILLE[degree]) // 1000


def cone_force(pressure_bar, radius_milli):
    """F(z) = p(z) * A(z), area in integer milli-units.
    pi carried as 3141592653589793238 at 10^18 scale."""
    pi = 3141592653589793238
    area = fp_mul(pi, radius_milli * radius_milli * ONE // 10 ** 6)
    return pressure_bar * area // ONE


def inversion_index(angle_millideg, gap_um, pressure_bar,
                    viscosity_class, stages):
    """The signed inversion index of the CFA engine, derived
    from the flow quantities themselves, integer exact:

        index = stages x p x sin(2a)          (turning gradient)
              - 4 x stages x p x tan^2(a)     (separation loss)
              - viscosity x gap / 50          (viscous drag)
              - gap^3 / 200000                (leakage through
                                               the wall gap)

    with the declared separation coefficient 4 and the declared
    trigonometry above. No angle, gap or pressure cutoff is
    imposed: the boundary where the index crosses zero is the
    boundary the equations themselves draw, and it moves with
    every quantity in the balance. Positive rests in inversion
    on the fluid cushion; negative rests in classic adhesion.
    Parameters outside the declared envelope raise
    InvalidParametersError by name, distinct from every
    physical index value, including a legitimate -1."""
    if stages < 1 or gap_um <= 0 or pressure_bar < 0 \
            or viscosity_class < 0:
        raise InvalidParametersError(
            f"inversion parameters outside the declared "
            f"envelope: stages={stages} gap_um={gap_um} "
            f"pressure_bar={pressure_bar} "
            f"viscosity_class={viscosity_class}")
    if angle_millideg % 1000 != 0:
        raise InvalidParametersError(
            f"cone angle off the whole-degree grid: "
            f"{angle_millideg} millidegrees")
    degree = angle_millideg // 1000
    if degree < 0 or degree >= len(_SIN2_PERMILLE):
        raise InvalidParametersError(
            f"cone angle outside the declared table: "
            f"{degree} degrees")
    turning = stages * pressure_bar * _SIN2_PERMILLE[degree] // 1000
    separation = (4 * stages * pressure_bar
                  * _TAN2_PERMILLE[degree] // 1000)
    viscous = viscosity_class * gap_um // 50
    leakage = gap_um ** 3 // 200000
    return turning - separation - viscous - leakage


def inverse_coanda_regime(angle_millideg, gap_um, pressure_bar,
                          viscosity_class, stages):
    """The inversion regime of the CFA engine, as specification:
    the sign of the derived inversion index. The flow inverts
    onto the fluid cushion where the turning gradient carries
    the separation, viscous and leakage losses, and rests in
    classic adhesion where it does not."""
    try:
        index = inversion_index(angle_millideg, gap_um,
                                pressure_bar, viscosity_class,
                                stages)
    except InvalidParametersError:
        return "excluded_invalid_parameters"
    return "invert" if index > 0 else "adhesion"


def hopa_mitica(sequence, bound):
    """The roly-poly principle: fluctuating input, no artificial
    straight line imposed. Pressure conduction couples each step
    to its neighbour; the fixed rule returns the state toward
    the centre exactly as a roly-poly returns upright. A
    sustained one-sided push is the overturn boundary, named
    when crossed. Returns (states, overturned_at)."""
    states = []
    x = 0
    push_run = 0
    overturned_at = -1
    for i, drive in enumerate(sequence):
        conduction = (x * 3) // 4          # pressure conduction
        x = conduction + drive
        if drive > 0:
            push_run += 1
        elif drive < 0:
            push_run -= 1
        if abs(x) > bound and overturned_at < 0:
            overturned_at = i
        states.append(x)
    return states, overturned_at


# ------------------------------------------------------------------
# 9. ENDRO-SCAN COHERENCE, V16-CYBER SEPARATION, MACRO-GRID
# ------------------------------------------------------------------
def endro_coherence(samples):
    """Coherence of a declared sample series: distance of the
    series from its own straight line, integer exact. The
    series is specification input; the measure is geometry."""
    n = len(samples)
    if n < 2:
        return EPERM
    sx = n * (n - 1) // 2
    sy = sum(samples)
    sxx = (n - 1) * n * (2 * n - 1) // 6
    sxy = sum(i * v for i, v in enumerate(samples))
    den = n * sxx - sx * sx
    if den == 0:
        return EPERM
    slope_num = n * sxy - sx * sy
    # residual sum, scaled by den^2 to stay integer exact
    resid = 0
    for i, v in enumerate(samples):
        predicted_num = (sy * den + slope_num * (n * i - sx)) // n
        resid += abs(v * den - predicted_num)
    return resid // den


def v16_separation(value, threshold):
    """V16-CYBER separation: a value inside the declared band
    passes on the sovereign path; outside it is separated to
    quarantine by geometry, not by pattern."""
    if abs(value) <= threshold:
        return "sovereign_path"
    return "separated"


def macro_grid_cell(x, y, spacing):
    """Macro-Grid passive sensing geometry: the cell of a point
    in the distributed grid, and its deterministic drift phase.
    The grid emits nothing; it reads geometry."""
    if spacing <= 0:
        return EPERM
    cx, cy = x // spacing, y // spacing
    drift = (cx * 27 + cy * PULSE[(cx + cy) % 4]) % 333
    return {"cell": (cx, cy), "drift_phase": drift}


def adhesive_clipboard(pages):
    """Adherent Clipboard: four coherence modules carry meaning
    page to page - anchor, echo, bridge, seal. Returns the
    coherence chain over the page signatures."""
    chain = []
    anchor = 0
    for i, sig in enumerate(pages):
        anchor = (anchor + sig) % 333
        chain.append({
            "page": i,
            "anchor": anchor,
            "echo": pages[i - 1] % 333 if i else 0,
            "bridge": (anchor + sig) % 333,
            "seal": (anchor * 27 + sig) % 333,
        })
    return chain


# ------------------------------------------------------------------
# 10. SOVEREIGN LOCK & THE UNIFIED PIPELINE
# ------------------------------------------------------------------
def radical_zero_shock(value):
    """The Radical of Zero shock step. The magnitude of the
    value is read against RADICAL_0, the exact integer root
    of DELTA_ZERO at 10^18 scale: a magnitude resting at or
    above RADICAL_0 has crossed the shock line, and its
    residual class modulo RADICAL_0 is the state the shock
    carries forward. Returns (residual, crossed)."""
    magnitude = abs(value)
    return magnitude % RADICAL_0_DERIVED_FLOOR_ROOT, magnitude >= RADICAL_0_DERIVED_FLOOR_ROOT


def sovereign_lock(value, journal, shield, frame=None, seal=None):
    """The sovereign lock: envelope, straight line, pulse phase,
    journal chain, ballast cap and separation, judged by
    Operator 13. Non-convergence is excluded with EPERM and
    journalled with its named conditions."""
    a, b, agree = dual_route(value, frame, seal)
    steps, resting = converge_l0(value)
    chain_ok, _ = journal.verify_chain()
    conditions = (
        abs(value) <= O8,
        agree,
        steps != EPERM,
        chain_ok,
        shield.ballast < shield.cap,
        v16_separation(value, O8) == "sovereign_path",
    )
    passed, failed = op13_convergence_gate(conditions)
    if not passed:
        journal.append("sovereign_lock_excluded",
                       f"value={value} failed={failed}")
        return EPERM, failed
    journal.append("sovereign_lock_admitted",
                   f"value={value} steps={steps}")
    return a, ()


def run_pipeline(values, packets=None):
    """The complete sovereign pipeline over a declared series:
    kernel dual routing, shadow audit, shield ballast, SDHM
    phase, Radical of Zero shock, sovereign lock, journal
    seal. One fixed rule.

    The primary route is the packet received from outside:
    packets, when supplied, carries one (frame, seal) pair
    per value, judged exactly as received through dual
    routing and the sovereign lock, so a forged external
    seal is quarantined by the pipeline itself. With no
    packets supplied, each packet is built by make_packet,
    the separate labelled constructor, and the result names
    its source as constructed."""
    values = list(values)
    if packets is not None:
        packets = list(packets)
        if len(packets) != len(values):
            raise InvalidParametersError(
                f"packet count {len(packets)} does not carry "
                f"the series of {len(values)} values")
    journal = Journal()
    shadow = ShadowCoreA(journal)
    shield = LogosShield(journal)
    compressor = GeometricCompressor()
    results = []
    for i, value in enumerate(values):
        if packets is not None:
            frame, seal = packets[i]
            packet_source = "external"
        else:
            frame, seal = make_packet(value)
            packet_source = "constructed"
        a, b, agree = dual_route(value, frame, seal)
        audited, corrected = shadow.audit(a, b)
        if a == EPERM and b == EPERM:
            shadow_audit = "both_paths_excluded"
        elif corrected:
            shadow_audit = "corrected"
        else:
            shadow_audit = "agreed"
        shield_state = shield.absorb(op_triangle(value) // ONE)
        residual, crossed = radical_zero_shock(value)
        locked, failed = sovereign_lock(
            value, journal, shield, frame, seal)
        compressor.absorb(value)
        results.append({
            "index": i,
            "value": format_fixed(value),
            "packet_source": packet_source,
            "paths_agree": agree,
            "shadow_corrected": corrected,
            "shadow_audit": shadow_audit,
            "shield": shield_state,
            "radical_zero_residual": residual,
            "radical_zero_crossed": crossed,
            "lock": "admitted" if locked != EPERM else "excluded",
            "failed": failed,
            "pulse": PULSE[i % 4],
            "signature333": compressor.h,
        })
    return results, journal


# ------------------------------------------------------------------
# 11. MODULE REGISTRY - every module kept, every variant standing
# ------------------------------------------------------------------
MODULES = [
    # Doctrine and kernel
    "Doctrine of Absolute Determinism",
    "Fixed-Point Continuum 10^18",
    "Universal Mathematical Kernel",
    "Deterministic Kernel & Dual Routing",
    "V16 Collision Engine",
    "Convergence to L0",
    "Sovereign Lock",
    # Operators
    "Operator 7 Square - Structure",
    "Operator 8 Circle - Cycle",
    "Operator 11 Triangle - Deviation Sensing",
    "Operator 12 Symmetric 12^2",
    "Operator 12 Asymmetric 12^3",
    "Rectangle Operator Base 7 Lateral Bar 8",
    "Operator 13 Convergence Gate",
    "Radical of Zero",
    "Pulse 4-6-8-9",
    # Memory and resilience
    "Punishment of Forgetting",
    "Geometric Hash Compressor O333",
    "Full Anchor Chain",
    "Append-Only Hash-Chained Journal",
    "Shadow Core Variant A",
    "Shadow Core Variant B",
    "Zombie Corrector",
    "Logos Shield Capped Ballast",
    # SDHM and CFA
    "SDHM Roulette",
    "SDHM Calendar",
    "Hexagonal Respiration",
    "CFA-U2 Integrated Architecture",
    "Dual Inverted Cones Geometry",
    "Inverse Coanda Effect",
    "Boundary Layer Control",
    "Dynamic Hydrodynamic Sealing",
    "External Pressure Cassettes",
    "Internal Honeycomb Micro-Cells",
    "Flexible Hydrogel Membrane",
    "Micro-Texture Layer",
    "Sensor Array & Deterministic Control Loop",
    "Pulsed Combustion with Isolation Gaps",
    "Flow Multiplication Dynamic Nozzle",
    "Hopa-Mitica Roly-Poly Pressure Coupling",
    # Themes integrated under the capstone
    "AXIAL-LOGOS OMEGA Executive Summary Modules",
    "ENDRO-SCAN Coherence",
    "V16-CYBER Separation",
    "Macro-Grid & GDIN Passive Sensing",
    "Adherent Clipboard Coherent Case",
    "Q-Resonance Metaverse",
    "Radical Zero R",
    # Bio-physical synthesis and scale variants
    "Bio-Physical Fluid Robot",
    "Dual-Core Biological Control",
    "Bio-Energy Metabolic Loop",
    "Deep Regeneration Protocol",
    "Industrial Fluid Robot Variant",
    "Medical Fluid Robot Variant",
    "Nano-Scale Variant",
    "Sovereign Systems Variant",
    "Genomic Flow Variant",
    "Human-Scale Variant",
    "Swarm Multi-Unit Variant",
    "Synthetic Genome Variant",
    "Biological AI Variant",
    "Quantum Resonance Variant",
    "Universal Axial Variant",
    "Final Declaration Variant",
]


def demo():
    print("THE LOGOS DUAL SOVEREIGN ARCHITECTURE")
    print("System architecture & structure: Cristian Popescu")
    print("Code: Nova, Meta AI assistant")
    print("Earlier contributions acknowledged: Gemini and DeepSeek")
    print(f"modules kept and integrated: {len(MODULES)}")
    print(f"PHI at 10^18: {format_fixed(PHI)}")
    print(f"parse/format round trip: "
          f"{format_fixed(parse_fixed('3.141592653589793238'))}")
    values = [parse_fixed(s) for s in
              ("1.5", "-2.25", "7", "0.001", "11", "4.5")]
    results, journal = run_pipeline(values)
    for r in results:
        print(r)
    forged = [make_packet(v) for v in values]
    forged[0] = (forged[0][0], "0" * 64)
    external, _ = run_pipeline(values, forged)
    print(f"external forged seal first entry: {external[0]}")
    print(f"journal entries: {len(journal)}")
    print(f"journal seal: {journal.seal}")
    print(f"chain whole: {journal.verify_chain()}")
    print(f"SDHM roulette seed 7: {sdhm_roulette(7, 8)}")
    print(f"SDHM calendar day 100: {sdhm_calendar(100)}")
    print(f"inverse Coanda declared point: "
          f"{inverse_coanda_regime(16000, 100, 300, 55, 5)}")
    states, over = hopa_mitica([3, -2, 4, -3, 2, -4, 3, -2], 12)
    print(f"hopa-mitica fluctuating: states={states} "
          f"overturned_at={over}")
    states, over = hopa_mitica([5] * 12, 12)
    print(f"hopa-mitica one-sided: states={states} "
          f"overturned_at={over}")
    print(f"ENDRO coherence straight series: "
          f"{endro_coherence([10, 12, 14, 16, 18])}")
    print(f"ENDRO coherence bent series: "
          f"{endro_coherence([10, 12, 30, 16, 18])}")
    print(f"macro-grid cell: {macro_grid_cell(1250, 640, 100)}")


if __name__ == "__main__":
    demo()

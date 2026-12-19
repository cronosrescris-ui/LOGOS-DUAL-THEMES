"""AERO AXIAL-LOGOS AEROSPACE - deterministic integer kernel.

Architecture: Cristian Popescu. Code: Nova, Meta AI assistant.
Every decision below is integer arithmetic. No floating point, no wall
clock, no probability enters any decision. Strict integer typing is
enforced at every public boundary: float and bool inputs are refused
by name. The single declared library is numpy, used only inside
correlation_sweep() to evaluate the declared reduced model over
billions of parameter combinations; the kernel itself is pure Python
integer arithmetic built from zero, with hashlib (standard library)
for the SHA-256 seals of the append-only journal.

Scales, stated exactly: the working geometry is computed in permille
(thousandths) for speed on the target infrastructure, and every
permille state converts exactly to the 10^18 continuum through
permille_to_continuum() / continuum_to_permille(); SCALE is that
continuum unit and is used by the accumulator, the journal seals and
the convergence verdict.
"""

import hashlib

DELTA_ZERO = 3105620015141858
RADICAL_0 = 55728090000841209
SCALE = 10 ** 18
PULSE_PATTERN = (4, 6, 8, 9)          # Logos Dual pulse 4-6-8-9
OPERATOR_12 = 12                      # Nova convergence operator, declared
OPERATOR_13 = 13                      # Nova closure operator, declared
RECTANGLE_7 = 7                       # ecosystem rectangle operator, declared
RECTANGLE_8 = 8                       # ecosystem rectangle operator, declared
BALLAST_CAP = 64                      # ecosystem capped ballast, declared
RECTANGLE_IMBALANCE_LIMIT = 14        # declared rectangle balance limit
GAMMA_PERMILLE_DEFAULT = 1400         # declared ratio of specific heats


class AeroError(Exception):
    """Base class; every fault below carries its own distinct name."""


class InvalidParameterType(AeroError):
    pass


class InvalidConeAngle(AeroError):
    pass


class InvalidGap(AeroError):
    pass


class InvalidPressure(AeroError):
    pass


class InvalidStageCount(AeroError):
    pass


class UnknownFuel(AeroError):
    pass


class AccumulatorEmpty(AeroError):
    pass


class AccumulatorFull(AeroError):
    pass


class ForgedSeal(AeroError):
    pass


class ClockSequenceError(AeroError):
    pass


class JournalRewriteRefused(AeroError):
    pass


def require_int(name, value):
    """Strict integer boundary: bool and float are refused by name."""
    if type(value) is not int:
        raise InvalidParameterType(
            name + " must be an exact integer, received "
            + type(value).__name__)
    return value


def require_bool(name, value):
    if type(value) is not bool:
        raise InvalidParameterType(
            name + " must be a boolean, received " + type(value).__name__)
    return value


# ------------------------------------------------------------- continuum
def permille_to_continuum(permille):
    """Exact conversion of a permille state to the 10^18 continuum."""
    require_int("permille", permille)
    return (permille * SCALE) // 1000


def continuum_to_permille(continuum):
    require_int("continuum", continuum)
    return (continuum * 1000) // SCALE


# ---------------------------------------------------------------- seal
def _canonical(values):
    """Canonical length-prefixed encoding: distinct inputs can never
    encode to the same byte string, whatever their magnitude."""
    parts = []
    for v in values:
        if type(v) is int:
            body = ("i:" + str(v)).encode("ascii")
        elif type(v) is str:
            body = ("s:" + v).encode("utf-8")
        else:
            raise InvalidParameterType(
                "sealed values must be exact integers or strings, "
                "received " + type(v).__name__)
        parts.append(str(len(body)).encode("ascii") + b":" + body)
    return b"|".join(parts)


def seal_of(values):
    """SHA-256 seal over a tuple of integers/strings, hex digest.

    The continuum constants anchor the seal domain; the canonical
    length-prefixed encoding means values differing by any multiple
    of 2^62, or by sign, or by field boundary, seal differently."""
    domain = _canonical((SCALE, DELTA_ZERO, RADICAL_0))
    return hashlib.sha256(domain + b"#" + _canonical(values)).hexdigest()


def check_seal(values, seal):
    if type(seal) is not str or seal_of(values) != seal:
        raise ForgedSeal("seal does not match the sealed values")
    return True


# ------------------------------------------------- dual inverted cones
def cone_radius_permille(r0, alpha_permille, z_permille, height_permille,
                         inverted):
    """R1(z) = R0 + alpha*z ; R2(z) = R0 + alpha*(H - z), in permille."""
    require_int("r0", r0)
    require_int("alpha_permille", alpha_permille)
    require_int("z_permille", z_permille)
    require_int("height_permille", height_permille)
    require_bool("inverted", inverted)
    if alpha_permille <= 0 or alpha_permille > 900:
        raise InvalidConeAngle("alpha permille outside 1..900")
    if r0 <= 0 or height_permille <= 0:
        raise InvalidConeAngle("radius and height must be positive")
    if z_permille < 0 or z_permille > height_permille:
        raise InvalidConeAngle("z outside the chamber height")
    run = (height_permille - z_permille) if inverted else z_permille
    return r0 + (alpha_permille * run) // 1000


def area_positive_everywhere(r0, alpha_permille, height_permille):
    """True exactly when A(z) = pi*R(z)^2 > 0 at every station.

    pi is a positive constant factor: it cancels from the sign
    decision and from every area ratio, so the decision is the sign
    of the radius profile. Both cones are linear, so the minimum
    radius over the chamber is attained at a station end; the
    function answers the positivity question itself and returns
    False for a closed or inverted profile instead of raising."""
    require_int("r0", r0)
    require_int("alpha_permille", alpha_permille)
    require_int("height_permille", height_permille)
    if height_permille <= 0:
        return False
    far = r0 + (alpha_permille * height_permille) // 1000
    return min(r0, far) > 0


def inverse_area_ratio_permille(r0, alpha_permille, z_permille):
    """CR(z) = (R0)^2 / (R0 + alpha*z)^2 in permille: the inverse area
    ratio of the widening cone, below 1000 downstream of the waist.
    pi cancels in the ratio. This is the reciprocal of the classical
    compression ratio, which is stated separately below."""
    require_int("r0", r0)
    require_int("alpha_permille", alpha_permille)
    require_int("z_permille", z_permille)
    r = cone_radius_permille(r0, alpha_permille, z_permille,
                             max(z_permille, 1), False)
    return (r0 * r0 * 1000) // (r * r)


# Kept name from the architecture: CR(z) is the inverse area ratio.
compression_ratio_permille = inverse_area_ratio_permille


def classic_compression_ratio_permille(r0, alpha_permille, z_permille):
    """Classical compression ratio V_max/V_min in permille, above
    1000: (R0 + alpha*z)^2 / (R0)^2, the reciprocal of CR(z)."""
    require_int("r0", r0)
    require_int("alpha_permille", alpha_permille)
    require_int("z_permille", z_permille)
    r = cone_radius_permille(r0, alpha_permille, z_permille,
                             max(z_permille, 1), False)
    return (r * r * 1000) // (r0 * r0)


def continuity_balanced(q_bottom, q_top):
    """Steady incompressible continuity: Q_bottom + Q_top = 0 exactly,
    in integer flow units. The pulsed compressible chamber obeys the
    mass balance below, not this steady identity."""
    require_int("q_bottom", q_bottom)
    require_int("q_top", q_top)
    return q_bottom + q_top == 0


def compressible_continuity_balanced(q_in, q_out, dm_dt):
    """Pulsed compressible mass balance: inflow minus outflow equals
    the rate of mass accumulation inside the chamber, exactly."""
    require_int("q_in", q_in)
    require_int("q_out", q_out)
    require_int("dm_dt", dm_dt)
    return q_in - q_out == dm_dt


def force_integral_units(delta_p, area_units):
    """F_load = closed integral of delta-p dA, integer pressure x area.

    A(z) > 0 removes the kinematic dead point; transmitted force
    additionally requires delta-p > 0, which is exactly this product:
    an open section at zero pressure difference transmits no force."""
    require_int("delta_p", delta_p)
    require_int("area_units", area_units)
    if delta_p < 0:
        raise InvalidPressure("pressure difference must not be negative")
    if area_units < 0:
        raise InvalidPressure("area units must not be negative")
    return delta_p * area_units


# ------------------------------------------- 3-stroke pulsed combustion
# Fuel table in integer units: LHV in kJ/kg, laminar flame speed in
# mm/s, adiabatic temperature in kelvin. Values carried from the
# original FUEL_PROPERTIES table (hydrogen, ammonia, diesel, jet fuel).
FUEL_PROPERTIES = {
    "hydrogen": {"lhv_kj_kg": 120000, "flame_mm_s": 2500, "t_ad_k": 2400},
    "ammonia": {"lhv_kj_kg": 18600, "flame_mm_s": 200, "t_ad_k": 1900},
    "diesel": {"lhv_kj_kg": 42500, "flame_mm_s": 500, "t_ad_k": 2200},
    "jet_fuel": {"lhv_kj_kg": 43000, "flame_mm_s": 600, "t_ad_k": 2250},
}
STROKES = ("radial_intake_compression", "pulsed_combustion",
           "exhaust_recovery")


def fuel(fuel_type):
    if type(fuel_type) is not str or fuel_type not in FUEL_PROPERTIES:
        raise UnknownFuel("unknown fuel class: " + str(fuel_type))
    return FUEL_PROPERTIES[fuel_type]


def checked_stage_count(stage_count):
    """Stage counts of the cone stack: 1..6, refused by name outside."""
    require_int("stage_count", stage_count)
    if stage_count < 1 or stage_count > 6:
        raise InvalidStageCount("stage count outside 1..6")
    return stage_count


def isolation_gap_us(fuel_type):
    """Flame decay over the declared 5 mm isolation distance, widened
    by the fixed 6/5 guard factor, in microseconds.

    Declared laminar model: the table carries laminar flame speeds;
    the operating envelope of the model is the declared distance and
    guard factor. Pressure, temperature and turbulence move the
    physical flame speed and are parameters of the chamber design,
    stated as the envelope of this specification. Multiplication
    precedes division, so every fuel lands on its exact value."""
    flame = fuel(fuel_type)["flame_mm_s"]
    return (5 * 1000000 * 6) // (flame * 5)


def pressure_rise_pa(fuel_type, fuel_mass_mg, pulse_volume_ml,
                     gamma_permille=GAMMA_PERMILLE_DEFAULT):
    """Constant-volume pulse pressure rise, dimensionally exact:
    delta-P = (gamma - 1) * m_fuel * Q_LHV / V_pulse.

    Units: m in mg (10^-6 kg), Q_LHV in kJ/kg (10^3 J/kg), V in ml
    (10^-6 m^3), gamma in permille. The conversion is exact:
    (gamma-1) = (gamma_permille-1000)/1000 and
    m*Q/V carries 10^-6 * 10^3 / 10^-6 = 10^3, so the two thousands
    cancel and delta-P in pascals is
    ((gamma_permille - 1000) * fuel_mass_mg * Q_LHV) // pulse_volume_ml.
    gamma is a declared parameter of the gas model."""
    require_int("fuel_mass_mg", fuel_mass_mg)
    require_int("pulse_volume_ml", pulse_volume_ml)
    require_int("gamma_permille", gamma_permille)
    if fuel_mass_mg <= 0 or pulse_volume_ml <= 0:
        raise InvalidPressure("pulse quantities must be positive")
    if gamma_permille <= 1000 or gamma_permille > 2000:
        raise InvalidPressure("gamma permille outside 1001..2000")
    props = fuel(fuel_type)
    return ((gamma_permille - 1000) * fuel_mass_mg
            * props["lhv_kj_kg"]) // pulse_volume_ml


def pulse_at(index):
    """The 4-6-8-9 pulse: position index maps to its fixed weight."""
    require_int("index", index)
    return PULSE_PATTERN[index % 4]


def stroke_at(index):
    """The 3-stroke cycle: position index maps to its named stroke."""
    require_int("index", index)
    return STROKES[index % len(STROKES)]


class PulseTrain:
    """Pulsed combustion with isolation gaps; a pulse may be skipped.

    A skipped pulse is recorded, never erased: the accumulator carries
    the flow and the next pulse fires on the fixed 4-6-8-9 pattern,
    on its named stroke of the 3-stroke cycle."""

    def __init__(self, fuel_type, stage_count=1):
        fuel(fuel_type)
        self.fuel_type = fuel_type
        self.stage_count = checked_stage_count(stage_count)
        self.fired = 0
        self.skipped = 0
        self.journal = []

    def fire(self, fuel_mass_mg, pulse_volume_ml,
             gamma_permille=GAMMA_PERMILLE_DEFAULT):
        position = self.fired + self.skipped
        weight = pulse_at(position)
        stroke = stroke_at(position)
        rise = pressure_rise_pa(self.fuel_type, fuel_mass_mg,
                                pulse_volume_ml, gamma_permille)
        self.fired += 1
        record = (self.fired, weight, rise,
                  isolation_gap_us(self.fuel_type), stroke)
        self.journal.append(record)
        return record

    def skip(self):
        position = self.fired + self.skipped
        weight = pulse_at(position)
        stroke = stroke_at(position)
        self.skipped += 1
        record = (0, weight, 0, isolation_gap_us(self.fuel_type), stroke)
        self.journal.append(record)
        return record


# ------------------------------------------------ inverse Coanda seal
def pressure_gradient_sign(classical):
    """Classical Coanda: dp/dn = +rho v^2 / R (toward the wall).
    Inverse Coanda: dp/dn = -rho v^2 / R (away from the wall)."""
    require_bool("classical", classical)
    return 1 if classical else -1


def leak_permille_of_main(diameter_mm, gap_um, delta_p_kpa,
                          viscosity_mpa_s, seal_length_mm,
                          k_inverse_permille, q_main_ml_s):
    """Annular-gap leak as permille of the main flow, exactly.

    Q_leak = (pi D delta^3 deltaP) / (12 mu L), closed by the inverse
    factor (1 - K_inverse). Declared units: D and L in mm, gap delta
    in um, deltaP in kPa, dynamic viscosity mu in mPa*s, main flow
    Q_main in ml/s. In these units Q_leak in ml/s is
    pi*D*gap^3*deltaP / (12*mu*L*10^6) with pi carried as 3142/1000;
    the returned value is Q_leak_effective * 1000 / Q_main, permille
    of the main flow, computed in one exact integer division."""
    require_int("diameter_mm", diameter_mm)
    require_int("gap_um", gap_um)
    require_int("delta_p_kpa", delta_p_kpa)
    require_int("viscosity_mpa_s", viscosity_mpa_s)
    require_int("seal_length_mm", seal_length_mm)
    require_int("k_inverse_permille", k_inverse_permille)
    require_int("q_main_ml_s", q_main_ml_s)
    if gap_um <= 0 or gap_um > 5000:
        raise InvalidGap("clearance gap outside 1..5000 um")
    if diameter_mm <= 0 or seal_length_mm <= 0 or viscosity_mpa_s <= 0:
        raise InvalidGap("seal geometry must be positive")
    if q_main_ml_s <= 0:
        raise InvalidGap("main flow must be positive")
    if delta_p_kpa < 0:
        raise InvalidPressure("pressure difference must not be negative")
    if k_inverse_permille < 0 or k_inverse_permille > 1000:
        raise InvalidGap("K_inverse permille outside 0..1000")
    numerator = (3142 * diameter_mm * gap_um ** 3 * delta_p_kpa
                 * (1000 - k_inverse_permille))
    denominator = 12 * viscosity_mpa_s * seal_length_mm * 10 ** 9 \
        * q_main_ml_s
    return numerator // denominator


# Declared name of the architecture; the value is permille of Q_main.
leak_permille = leak_permille_of_main


def rectangle_balance(base_load, lateral_load):
    """Rectangle operators 7/8: base bar 7 against lateral bar 8.
    Balanced when |base*8 - lateral*7| stays within the declared
    imbalance limit; the nominal rectangle (7, 8) is exact zero."""
    require_int("base_load", base_load)
    require_int("lateral_load", lateral_load)
    imbalance = abs(base_load * RECTANGLE_8 - lateral_load * RECTANGLE_7)
    return imbalance <= RECTANGLE_IMBALANCE_LIMIT


def operator_12_convergence(condition_values):
    """Operator 12, Nova's convergence operator, declared: the six
    conditions are confirmed twice, forward and in reverse order —
    12 confirmations — and convergence holds only when every one of
    them holds. Any single failing condition breaks convergence."""
    values = tuple(condition_values)
    if len(values) != 6:
        raise InvalidParameterType(
            "operator 12 takes exactly the six conditions")
    for v in values:
        require_bool("condition", v)
    confirmations = values + tuple(reversed(values))
    return len(confirmations) == OPERATOR_12 and all(confirmations)


def operator_13_closure(condition_values, base_load, lateral_load,
                        ballast_load, ballast_cap=BALLAST_CAP):
    """Operator 13, Nova's closure operator, declared: the six
    conditions, the rectangle balance and the capped ballast close
    together, and closure holds only when all of them hold."""
    require_int("ballast_load", ballast_load)
    require_int("ballast_cap", ballast_cap)
    if ballast_cap <= 0:
        raise InvalidPressure("ballast cap must be positive")
    return (all(condition_values)
            and rectangle_balance(base_load, lateral_load)
            and 0 <= ballast_load <= ballast_cap)


def six_conditions(dp_dn_sign, v_radial_center, cushion_um,
                   leak_permille_of_main_value, entrainment_ratio,
                   thermal_gap_k, base_load=RECTANGLE_7,
                   lateral_load=RECTANGLE_8, ballast_load=0,
                   ballast_cap=BALLAST_CAP, stage_count=1):
    """The six operating conditions of Inverse Coanda CFA, each named,
    with the aggregate verdict: Operator 12 convergence, Operator 13
    closure, the rectangle balance, the capped ballast, the failed
    condition names and the coherent/excluded verdict. The leak input
    is permille of the main flow, as leak_permille_of_main() returns."""
    require_int("dp_dn_sign", dp_dn_sign)
    require_int("v_radial_center", v_radial_center)
    require_int("cushion_um", cushion_um)
    require_int("leak_permille_of_main", leak_permille_of_main_value)
    require_int("entrainment_ratio", entrainment_ratio)
    require_int("thermal_gap_k", thermal_gap_k)
    checked_stage_count(stage_count)
    conditions = {
        "wall_repulsion": dp_dn_sign < 0,
        "self_centering": v_radial_center == 0,
        "no_wall_contact": cushion_um > 0,
        "leakage_suppression": leak_permille_of_main_value < 10,
        "flow_multiplication": entrainment_ratio >= 10,
        "thermal_stability": thermal_gap_k < 50,
    }
    values = tuple(conditions.values())
    convergence = operator_12_convergence(values)
    rectangle = rectangle_balance(base_load, lateral_load)
    ballast_ok = 0 <= ballast_load <= ballast_cap
    closure = operator_13_closure(values, base_load, lateral_load,
                                  ballast_load, ballast_cap)
    failed = [name for name, ok in conditions.items() if not ok]
    if not rectangle:
        failed.append("rectangle_balance")
    if not ballast_ok:
        failed.append("capped_ballast")
    verdict = "coherent" if closure else "excluded"
    return {
        "conditions": conditions,
        "operator_12_convergence": convergence,
        "operator_13_closure": closure,
        "rectangle_balance": rectangle,
        "capped_ballast": ballast_ok,
        "stage_count": stage_count,
        "failed": failed,
        "verdict": verdict,
        "continuum_permille": permille_to_continuum(
            1000 if closure else 0),
    }


# ------------------------------------------------------- accumulator
class Accumulator:
    """Hydraulic/pneumatic energy buffer with a capped ballast reserve.

    The cap is the declared capped-ballast operator of the ecosystem:
    charge above the cap is refused by name, discharge below zero is
    refused by name, and the state is always an exact integer, with
    its exact 10^18 continuum reading beside the permille reading."""

    def __init__(self, capacity_units, charge_units=0):
        require_int("capacity_units", capacity_units)
        require_int("charge_units", charge_units)
        if capacity_units <= 0:
            raise InvalidPressure("capacity must be positive")
        if charge_units < 0 or charge_units > capacity_units:
            raise InvalidPressure("initial charge outside capacity")
        self.capacity = capacity_units
        self.charge = charge_units

    def store(self, units):
        require_int("units", units)
        if units <= 0:
            raise InvalidPressure("stored units must be positive")
        if self.charge + units > self.capacity:
            raise AccumulatorFull("charge would exceed the capped ballast")
        self.charge += units
        return self.charge

    def release(self, units):
        require_int("units", units)
        if units <= 0:
            raise InvalidPressure("released units must be positive")
        if units > self.charge:
            raise AccumulatorEmpty("release exceeds the stored charge")
        self.charge -= units
        return self.charge

    def level_permille(self):
        return (self.charge * 1000) // self.capacity

    def level_continuum(self):
        """Charge level on the 10^18 continuum, exact."""
        return permille_to_continuum(self.level_permille())


# ------------------------------------------------------------- The Clock
CLOCK_SEQUENCE = ("servovalves_retract", "membrane_drives_rod",
                  "clock_engages", "cones_under_mechanical_control",
                  "aircraft_controllable")
ESCAPEMENT_POSITIONS = 6        # hexagonal escapement, 6 positions
ESCAPEMENT_ADVANCES = 3         # 3 impulse advances, 3 holds


class EmergencyClock:
    """O333 elastic cam, V16 epicyclic differential, hexagonal
    escapement: the mechanical reserve, engaged in fixed sequence.
    The escapement cycle opens with its three impulse advances and
    closes with its three holds, in that phase."""

    def __init__(self):
        self.step = 0
        self.position = 0

    def advance(self, event):
        expected = CLOCK_SEQUENCE[self.step] if self.step < 5 else None
        if event != expected:
            raise ClockSequenceError(
                "expected " + str(expected) + ", received " + str(event))
        self.step += 1
        return self.step

    @property
    def engaged(self):
        return self.step >= 3

    def tick(self):
        """One escapement step: advance on positions 0-2, hold on 3-5."""
        if not self.engaged:
            raise ClockSequenceError("escapement ticked before engagement")
        result = "advance" if self.position < ESCAPEMENT_ADVANCES \
            else "hold"
        self.position = (self.position + 1) % ESCAPEMENT_POSITIONS
        return result


def hexagonal_respiration(step, clock=None):
    """Declared ecosystem operator: six-phase respiration of the
    chamber, aligned with the hexagonal escapement positions. Given
    the Clock, the respiration drives its escapement and returns the
    phase the escapement now stands in, so chamber and reserve move
    in one phase; without the Clock it reads the phase of the step."""
    require_int("step", step)
    if clock is not None:
        clock.tick()
        return clock.position + 1
    return (step % 6) + 1


# -------------------------------------- journal, zombie, fixed-rule law
class AppendOnlyJournal:
    """Punishment of Forgetting, stated exactly: the working state is
    bounded, the journal is append-only and hash-chained — every
    record carries the SHA-256 seal of its contents and of the seal
    before it — and reading the full history costs in proportion to
    its length. Nothing is rewritten; verify_chain() proves it."""

    GENESIS = "genesis"

    def __init__(self):
        self._records = []
        self._seals = []

    def append(self, record):
        record = tuple(record)
        previous = self._seals[-1] if self._seals else self.GENESIS
        seal = seal_of((previous,) + record)
        self._records.append(record)
        self._seals.append(seal)
        return seal

    def rewrite(self, index, record):
        raise JournalRewriteRefused("the journal is append-only")

    def records(self):
        return tuple(self._records)

    def seals(self):
        return tuple(self._seals)

    def verify_chain(self):
        previous = self.GENESIS
        for record, seal in zip(self._records, self._seals):
            if seal_of((previous,) + record) != seal:
                raise ForgedSeal(
                    "journal chain broken at a sealed record")
            previous = seal
        return True


class FixedRuleEngine:
    """First encounter records the rule, with its seal in the
    hash-chained journal; every later encounter follows the recorded
    rule deterministically. The background zombie worker makes
    exactly one recorded pass per anomaly, then the pattern is part
    of the fixed rule set."""

    def __init__(self):
        self.rules = {}
        self.rule_seals = {}
        self.zombie_passes = {}
        self.journal = AppendOnlyJournal()

    def encounter(self, pattern, proposed_rule):
        if pattern in self.rules:
            return self.rules[pattern]
        self.rules[pattern] = proposed_rule
        self.rule_seals[pattern] = self.journal.append(
            ("rule_recorded", pattern, proposed_rule))
        return proposed_rule

    def resolve_anomaly(self, anomaly, resolution):
        if anomaly in self.zombie_passes:
            return self.zombie_passes[anomaly]
        self.zombie_passes[anomaly] = resolution
        self.journal.append(("zombie_pass", anomaly, resolution))
        return resolution


# ------------------------------------------------- correlation sweep
# Declared reduced model, exactly as implemented below. Axes:
#   cone angle index 0..63, clearance gap 0..47, pressure 0..23,
#   stages 0..5, pulse weight index 0..11, accumulator 0..7,
#   ram speed 0..9, fuel class 0..3.
# Six integer margins are computed per combination; a combination is
# coherent when every margin is >= 0. No cutoff is imposed on any
# axis: the coherent region and its boundary emerge from the six
# margins alone. Inner-axis terms are precomputed once; the cone and
# gap axes enter as exact integer offsets, so every combination of
# the full product is evaluated, none sampled.
FUEL_HEAT = (120, 19, 43, 43)        # hydrogen, ammonia, diesel, jet
FUEL_FLAME = (25, 2, 5, 6)


def correlation_sweep():
    """Massive deterministic correlation sweep over the reduced model.

    Declared library: numpy, for vectorised integer evaluation only.
    Returns exact counts: total combinations, coherent combinations,
    coherent per fuel class, the boundary band just outside coherence,
    the largest minimum-margin found and the combination carrying it."""
    import numpy as np

    sizes = (64, 48, 24, 6, 12, 8, 10, 4)
    total = 1
    for s in sizes:
        total *= s
    grids = np.indices(sizes[2:], dtype=np.int64)
    pres, stage, pulse, accum, ram, fuel_i = (g.ravel() for g in grids)
    stages = stage + 1
    heat = np.array(FUEL_HEAT, dtype=np.int64)[fuel_i]
    flame = np.array(FUEL_FLAME, dtype=np.int64)[fuel_i]
    # inner terms of the six margins (cone and gap offsets added below)
    flow_in = pres * 14 + ram * 22 + stages * 18
    seal_in = stages * 30 - pres * 6
    m_energy = accum * 90 + pulse * heat // 4 - pres * 16 - stages * 24
    thermal_in = 480 - pulse * heat // 3 - pres * 4
    isolation_in = 120 - flame * pulse
    glide_in = ram * 30 + accum * 40 - stages * 10
    coherent = 0
    coherent_fuel = [0, 0, 0, 0]
    boundary = 0
    best_margin = -10 ** 9
    best_combo = None
    for cone in range(sizes[0]):
        for gap in range(sizes[1]):
            worst = np.minimum(flow_in - gap * 3 - cone,
                               seal_in + 620 - (gap ** 3) // 90)
            worst = np.minimum(worst, m_energy)
            worst = np.minimum(worst, thermal_in + gap * 4)
            worst = np.minimum(worst, isolation_in + gap * 16)
            worst = np.minimum(worst, glide_in - cone * 2)
            ok = worst >= 0
            coherent += int(ok.sum())
            boundary += int(((worst >= -25) & (worst < 0)).sum())
            for f in range(4):
                coherent_fuel[f] += int((ok & (fuel_i == f)).sum())
            top = int(worst.max())
            if top > best_margin:
                best_margin = top
                pos = int(worst.argmax())
                inner = tuple(int(g.ravel()[pos]) for g in grids)
                best_combo = (cone, gap) + inner
    return {
        "total": total,
        "coherent": coherent,
        "coherent_permille": (coherent * 1000) // total,
        "coherent_per_fuel": coherent_fuel,
        "boundary_band": boundary,
        "max_min_margin": best_margin,
        "max_combo": best_combo,
        "axes": sizes,
    }

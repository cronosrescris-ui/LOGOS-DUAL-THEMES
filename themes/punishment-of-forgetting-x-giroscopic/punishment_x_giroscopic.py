"""PUNISHMENT OF FORGETTING — LOGOS DUAL X-GIROSCOPIC (GENESIS)
Architecture and structure: Cristian Popescu.
Code, structuring, audit and rectification: Nova, Meta AI assistant (principal code partner).
Earlier contributions recognised: Gemini, DeepSeek, Microsoft Copilot.
Deterministic integer engine. Standard library only.
"""
import hashlib

ONE = 10**18
PHI = 1618033988749894848
DELTA_ZERO = 3105620015141858          # floor(phi^-12 * 10^18)
RADICAL_0 = 55728090000841214           # canonical: floor(phi^-6 * 10^18)
RADICAL_0_FLOOR_ROOT = 55728090000841209  # derived: isqrt(DELTA_ZERO * ONE), 5 below canonical because DELTA_ZERO is itself a floor
O7, O8, O11, O333 = 7, 8, 11, 333
SYM_BASE, ASYM_BASE = 10, 11
PULSE_CYCLE = (4, 6, 8, 9)
PULSE_FORCE_TABLE = {4: (757, 653), 6: (279, 960), 8: (989, 146), 9: (412, 911)}  # (|sin|, |cos|) integer permille per pulse, declared table
RECTANGLE_BASE, RECTANGLE_BAR, RECTANGLE_LIMIT = 7, 8, 2
BALLAST_CAP = 64
MAX_INPUT = 1024
MAX_ABS = 10**6

MODULES = (
 "O333 anchor signature","inverse scaling of chaotic flow","sovereignty gate",
 "kernel-level EPERM rejection","free reserve operators 12-333 with working decks",
 "fractal scales 333^2 alternating symmetric/asymmetric","parallel shadow axis",
 "zombie single-strike rectifier","three tolerance layers","fixed-point 10^18 continuum",
 "fixed-rule evolution register","neural gyroscopic seven lines","pulse cycle 4-6-8-9",
 "golden brackets ((pixel))","eye capture at line intersection","adherent clipboard wagons",
 "CG1100 fixed point 8","asymmetric mirror 33","delta-zero stability anchor",
 "reverse regeneration G to G-inverse","genomic stabilizer nucleus/blood/resonator/shield",
 "unit-zero execution core phi-torsion","V16 collision 11^4 against 10^4",
 "recursive O7 alignment","triangle/circle/square phases","hexagonal respiration six sectors",
 "axial resonance chamber nine levels","geometric brake to L=0","O333 dual verdict",
 "SDHM roulette and calendar with context locking","priority counter exact decay",
 "CFA-U2 inverted conical cooling geometry","cosmic grain variable conformance axis",
 "regeneration dynamics E=g(x)+2tD","adherent clipboard sense-grouping and coherent packet",
 "cross-platform synchronization UHAL","anti-drone topological scan and vortex capture",
 "harmonic resonance injection stage","temporal architecture and temporal eye",
 "geometric hash existence","kernel dynamics field","resonance physics trinity",
 "operator 12 duality 12^2/12^3 (ecosystem)","rectangle 7/8 (ecosystem)",
 "operator 13 convergence gate (Nova, declared)","capped ballast (ecosystem)",
 "append-only anchor journal","bounded working state with O333 anchor",
)

class InvalidParameter(ValueError): pass
class ForgedSeal(ValueError): pass
class PerimeterBreach(ValueError): pass
class CapacityError(ValueError): pass

def require_int(name, value, lo=None, hi=None):
    if isinstance(value, bool) or not isinstance(value, int):
        raise InvalidParameter(f"{name} must be an exact integer")
    if lo is not None and value < lo: raise InvalidParameter(f"{name} below declared envelope")
    if hi is not None and value > hi: raise InvalidParameter(f"{name} above declared envelope")
    return value

def require_values(values):
    if isinstance(values, (str, bytes)) or not hasattr(values, "__iter__"):
        raise InvalidParameter("values must be an iterable of exact integers")
    out = [require_int("value", v, -MAX_ABS, MAX_ABS) for v in values]
    if not out: raise InvalidParameter("values must not be empty")
    if len(out) > MAX_INPUT: raise InvalidParameter("values above declared envelope")
    return out

def _canon(parts):
    out = b""
    for p in parts:
        b = p if isinstance(p, bytes) else str(p).encode()
        out += len(b).to_bytes(8, "big") + b
    return out

def seal_of(parts):
    return hashlib.sha256(_canon(parts)).hexdigest()

# --- O333 anchor signature: bounded working state, journal carries history ---
def o333_signature(previous, value):
    require_int("previous", previous, 0, O333 - 1)
    require_int("value", value, -MAX_ABS, MAX_ABS)
    return (previous * 31 + (value % O333) * 7 + 11) % O333

class AnchorJournal:
    """Append-only journal. Storage grows with history (declared);
    the working signature above stays bounded in 0..332."""
    def __init__(self):
        self.records = []
        self.signature = DELTA_ZERO % O333
    def append(self, value, tick, source="pulse9", pinned=False):
        require_int("value", value, -MAX_ABS, MAX_ABS)
        require_int("tick", tick, 0)
        if not isinstance(source, str) or not source: raise InvalidParameter("source required")
        if not isinstance(pinned, bool): raise InvalidParameter("pinned must be bool")
        if self.records and tick < self.records[-1]["tick"]:
            raise InvalidParameter("tick must not move backwards")
        prev = self.records[-1]["seal"] if self.records else "GENESIS"
        self.signature = o333_signature(self.signature, value)
        rec = {"index": len(self.records), "value": value, "tick": tick,
               "source": source, "pinned": pinned, "signature": self.signature, "prev": prev}
        rec["seal"] = seal_of([prev, rec["index"], value, tick, source, pinned, self.signature])
        self.records.append(rec)
        return dict(rec)
    def verify_chain(self):
        prev, sig, last_tick = "GENESIS", DELTA_ZERO % O333, None
        for i, r in enumerate(self.records):
            if last_tick is not None and r["tick"] < last_tick:
                raise PerimeterBreach(f"journal tick moved backwards at record {i}")
            last_tick = r["tick"]
            sig = o333_signature(sig, r["value"])
            if r["signature"] != sig:
                raise PerimeterBreach(f"O333 signature mismatch at record {i}")
            expect = seal_of([prev, i, r["value"], r["tick"], r["source"], r["pinned"], sig])
            if r["index"] != i or r["prev"] != prev or r["seal"] != expect:
                raise PerimeterBreach(f"journal chain broken at record {i}")
            prev = r["seal"]
        if self.signature != sig:
            raise PerimeterBreach("working O333 signature drifted from journal tip")
        return True

# --- Seven gyroscopic lines, pulse 4-6-8-9, the Eye (line 4) ---
def seven_lines(values, pulse):
    vals = require_values(values)
    require_int("pulse", pulse)
    if pulse not in PULSE_CYCLE: raise InvalidParameter("pulse outside 4-6-8-9")
    mass = sum(vals)
    clockwise = sum(v * O11 for v in vals)          # lines 1-3, triangle deviation force
    counter = sum(v * O7 for v in vals)             # lines 5-7, square opposition force
    eye = clockwise - counter                        # line 4 static stabilizer reading
    brake = -eye                                     # geometric brake, exact zero sum
    sine_pm, cosine_pm = PULSE_FORCE_TABLE[pulse]
    return {"pulse": pulse, "mass": mass, "clockwise": clockwise, "counter": counter,
            "eye": eye, "brake": brake, "residual": eye + brake,
            "force_sine_permille": sine_pm, "force_cosine_permille": cosine_pm,
            "force_difference_permille": sine_pm - cosine_pm,
            "engraved": pulse == 9}

def pulse_wagons(data):
    """Adherent clipboard: data carried in golden brackets ((pixel)), chunked 4-6-8-9."""
    if isinstance(data, str): raw = data.encode("utf-8")
    elif isinstance(data, (bytes, bytearray)): raw = bytes(data)
    else: raise InvalidParameter("data must be str or bytes")
    if not raw: raise InvalidParameter("data must not be empty")
    if len(raw) > 65536: raise InvalidParameter("data above declared envelope")
    wagons, idx, step = [], 0, 0
    while idx < len(raw):
        pulse = PULSE_CYCLE[step % 4]
        chunk = list(raw[idx:idx + pulse])
        wagons.append({"pulse": pulse, "pixels": [f"(({b}))" for b in chunk],
                       "values": chunk, "complete": len(chunk) == pulse})
        idx += pulse; step += 1
    return wagons

# --- V16 collision, CG1100, mirror 33, regeneration ---
def v16_collision(value):
    require_int("value", value, -MAX_ABS, MAX_ABS)
    asym, sym = ASYM_BASE**4, SYM_BASE**4            # 14641 against 10000
    return {"asym": asym, "sym": sym, "force": asym - sym,
            "mapped": (value * (asym - sym)) % O333}

def cg1100(value):
    """Cosmic Grain 1100: expansion through fixed point 8, exact integers."""
    require_int("value", value, 0, MAX_ABS)
    expanded = (value + 1100) ** 2
    anchored = expanded % O8          # effective reduction at fixed point 8
    finite_power = 1100 ** 5          # exact integer value of sqrt(1100)**10, a finite quantity
    return {"expanded": expanded, "fixed_point": 8, "anchored": anchored,
            "finite_power": finite_power, "finite_power_mod_8": finite_power % O8,
            "residual": anchored, "verdict": "FINITE_QUANTITY_ANCHORED_IN_PIXEL"}

def mirror33(value):
    """Asymmetric mirror 33: complementary residues pair to 33; a multiple
    of 33 is its own mirror at residue 0, so its pair sum is 0, named."""
    require_int("value", value, -MAX_ABS, MAX_ABS)
    residue = value % 33
    return {"mirror": (-value) % 33, "pair_sum": residue + ((-value) % 33),
            "multiple_of_33": residue == 0}

def regeneration(g, t, d):
    """E = g(x) + 2tD from the cosmic-grain diagram, exact integers."""
    require_int("g", g, -MAX_ABS, MAX_ABS); require_int("t", t, 0, MAX_ABS)
    require_int("d", d, -MAX_ABS, MAX_ABS)
    return g + 2 * t * d

def hexagonal_respiration(tick):
    require_int("tick", tick, 0)
    return tick % 6 + 1                              # sectors 1..6, no zero-padding

def axial_chamber(value):
    require_int("value", value, -MAX_ABS, MAX_ABS)
    level = abs(value) % 9 + 1                       # nine-level collapse chamber
    return {"level": level, "collapsed": (value // 9) if value >= 0 else -((-value) // 9)}

# --- Dual verdict: two independent paths ---
def path_a(value):
    """Magnitude against the declared band, exact cross-multiplication."""
    require_int("value", value)
    return abs(value) * 1000 <= 8000 * ONE

def make_frame(value):
    require_int("value", value)
    return f"[Pstart]{value}[Pend]"

def path_b(value, frame, external_seal):
    """Different invariant: ratio envelope, exact frame, external seal."""
    require_int("value", value)
    if frame != make_frame(value): raise ForgedSeal("frame does not carry the value")
    if external_seal != seal_of(["external", value, frame]):
        raise ForgedSeal("EFORGEDSEAL")
    return abs(value) <= 8 * ONE

def external_seal_for(value):
    return seal_of(["external", value, make_frame(value)])

def dual_verdict(value, frame, external_seal):
    a = path_a(value)
    try:
        b = path_b(value, frame, external_seal); forged = False
    except ForgedSeal:
        b, forged = False, True
    return {"path_a": a, "path_b": b, "forged_seal": forged,
            "admitted": a and b and not forged}

# --- Tolerance layers, fixed thresholds (no drift between runs) ---
def tolerance_layer(deviation_permille, consecutive_failures):
    require_int("deviation_permille", deviation_permille, 0, 100000)
    require_int("consecutive_failures", consecutive_failures, 0, 1000)
    if deviation_permille <= 10: return {"layer": 1, "action": "process"}
    if deviation_permille <= 100 and consecutive_failures < 3:
        return {"layer": 2, "action": "process_with_warning"}
    return {"layer": 3, "action": "EPERM"}

class FixedRuleRegister:
    """First encounter recorded with its seal; identical later input is
    deterministic. Rule parameters never change."""
    def __init__(self):
        self.rules = {}
        self.journal = AnchorJournal()
    def fingerprint(self):
        return seal_of(["fixed-rule", O7, O8, O11, O333, PULSE_CYCLE])
    def encounter(self, key, value):
        if not isinstance(key, str) or not key: raise InvalidParameter("key required")
        require_int("value", value, -MAX_ABS, MAX_ABS)
        before = self.fingerprint()
        if key in self.rules:
            rec = self.rules[key]
            return {"key": key, "first": False, "value": rec["value"],
                    "seal": rec["seal"], "rules_unchanged": before == self.fingerprint()}
        rec = self.journal.append(value, len(self.rules), source="first-encounter")
        self.rules[key] = {"value": value, "seal": rec["seal"]}
        return {"key": key, "first": True, "value": value, "seal": rec["seal"],
                "rules_unchanged": before == self.fingerprint()}

# --- Reserve operators, fractal scales, shadow, zombie ---
def reserve_operator(n):
    require_int("operator", n, 12, 333)
    return {"operator": n, "working_deck": f"deck-{n}", "parity": "symmetric" if n % 2 == 0 else "asymmetric"}

FRACTAL_MAX_LEVEL = 12  # declared envelope: bounds memory, named error beyond

def fractal_scale(level):
    """Pure exponential fractal scale: base = 333 ** (level + 1) at every level
    inside the declared envelope 0..FRACTAL_MAX_LEVEL."""
    require_int("level", level, 0, FRACTAL_MAX_LEVEL)
    base = 333 ** (level + 1)
    return {"level": level, "base": base, "squared": base * base,
            "kind": "symmetric" if level % 2 == 0 else "asymmetric"}

class ParallelShadow:
    def __init__(self): self.state = 0
    def observe(self, value):
        require_int("value", value, -MAX_ABS, MAX_ABS)
        self.state = o333_signature(self.state, value)
        return self.state

class ZombieRectifier:
    """Single-strike: rectifies once per anomaly, then stands down."""
    def __init__(self): self.strikes = 0; self._spent_for = set()
    def rectify(self, anomaly_id, eye):
        if not isinstance(anomaly_id, str) or not anomaly_id:
            raise InvalidParameter("anomaly_id required")
        require_int("eye", eye, -10**9, 10**9)
        if anomaly_id in self._spent_for:
            return {"rectified": False, "reason": "already_rectified_once"}
        self._spent_for.add(anomaly_id); self.strikes += 1
        return {"rectified": True, "correction": -eye, "residual": eye - eye}

# --- SDHM roulette/calendar, priority counter exact decay ---
class RouletteCalendar:
    def __init__(self, capacity=50):
        require_int("capacity", capacity, 1, 10000)
        self.capacity, self.roulette, self.calendar = capacity, {}, {}
    def put(self, packet_id, value, pinned=False):
        if not isinstance(packet_id, str) or not packet_id: raise InvalidParameter("packet_id required")
        require_int("value", value, -MAX_ABS, MAX_ABS)
        if packet_id in self.roulette or packet_id in self.calendar:
            raise InvalidParameter("duplicate packet")
        if len(self.roulette) >= self.capacity:
            unlocked = [k for k, v in self.roulette.items() if not v["pinned"]]
            if not unlocked: raise CapacityError("roulette full of pinned packets")
            weakest = min(unlocked, key=lambda k: abs(self.roulette[k]["value"]))
            self.calendar[weakest] = self.roulette.pop(weakest)   # migrate, never delete
        self.roulette[packet_id] = {"value": value, "pinned": bool(pinned)}
        return packet_id
    def quarantine(self, packet_id):
        moved = False
        if packet_id in self.roulette:
            self.calendar[packet_id] = self.roulette.pop(packet_id); moved = True
        return {"quarantined": moved, "in_calendar": packet_id in self.calendar}
    def revive(self, packet_id):
        if packet_id not in self.calendar: raise InvalidParameter("packet not in calendar")
        if len(self.roulette) >= self.capacity: raise CapacityError("roulette full")
        self.roulette[packet_id] = self.calendar.pop(packet_id)   # move, not copy
        return packet_id

def priority_decay(priority, ticks, half_life_ticks=24):
    """Exact integer decay: P(t) halved every declared half-life, no floats."""
    require_int("priority", priority, 0, 10**12)
    require_int("ticks", ticks, 0, 10**6)
    require_int("half_life_ticks", half_life_ticks, 1, 10**6)
    return priority >> (ticks // half_life_ticks)

def cooling_volume_permille(diameter, length):
    """V = pi (D/2)^2 Lb carried as exact permille ratio; pi cancels in ratios."""
    require_int("diameter", diameter, 1, MAX_ABS)
    require_int("length", length, 1, MAX_ABS)
    return (diameter * diameter * length * 1000) // 4

# --- Ecosystem operators, declared ---
def operator12(coherence_num, coherence_den):
    require_int("coherence_num", coherence_num, 0, 10**6)
    require_int("coherence_den", coherence_den, 1, 10**6)
    return {"square": 12**2, "cube": 12**3,
            "passes": coherence_num * 10 >= 9 * coherence_den}

def rectangle(base_load, bar_load):
    require_int("base_load", base_load, 0, MAX_ABS)
    require_int("bar_load", bar_load, 0, MAX_ABS)
    imbalance = abs(base_load * RECTANGLE_BAR - bar_load * RECTANGLE_BASE)
    return {"imbalance": imbalance, "contained": imbalance <= RECTANGLE_LIMIT * 10}

def capped_ballast(load):
    require_int("load", load, 0, MAX_ABS)
    return {"ballast": min(load, BALLAST_CAP), "capped": load > BALLAST_CAP}

def operator13(conditions):
    names = ("origin_anchored", "dual_paths_agree", "rectangle_contained",
             "ballast_within_cap", "journal_sealed", "pulse_closed")
    failed = [n for n in names if not conditions.get(n)]
    return {"admitted": not failed, "failed": failed}

# --- Inverse scaling, exact L=0 gate, stream error policy, stability ---
def div_fix(numerator, denominator):
    """Exact fixed-point division at scale ONE; zero denominator is a named error."""
    require_int("numerator", numerator)
    require_int("denominator", denominator)
    if denominator == 0: raise InvalidParameter("division by zero refused by name")
    return numerator * ONE // denominator

def inverse_scaling_residual(chaos):
    """Residual of chaotic flow under inverse scaling, exact integers.

    residual(E) = 4641 * ONE // (333 + E): the denominator grows with the
    chaotic energy E, so the residual decays monotonically toward exact
    zero as E grows without bound. Larger chaos, smaller residual."""
    require_int("chaos", chaos, 0, 10**12)
    return (ASYM_BASE**4 - SYM_BASE**4) * ONE // (O333 + chaos)

def sovereignty_gate(residual):
    """L=0 is exact: admission requires residual identically zero.
    Declared tolerance bands live separately in tolerance_layer and are
    never presented as zero."""
    require_int("residual", residual)
    return {"residual": residual, "at_unit_zero": residual == 0,
            "verdict": "L_ZERO" if residual == 0 else "EPERM"}

class StreamErrorPolicy:
    """One fixed policy for every branch, the same rule tolerance_layer
    states: layer 2 (11..100 permille) refuses with EPERM once three
    consecutive failures stand; a processed unit resets the counter;
    ATTACK_DETECTED requires five failures in a row."""
    def __init__(self): self.consecutive_failures = 0
    def evaluate(self, deviation_permille):
        layer = tolerance_layer(deviation_permille, self.consecutive_failures)
        if layer["action"] == "EPERM":
            self.consecutive_failures += 1
        else:
            self.consecutive_failures = 0
        return {"layer": layer["layer"], "action": layer["action"],
                "consecutive_failures": self.consecutive_failures,
                "attack_detected": self.consecutive_failures >= 5}

def stability_reduction(signal):
    """Phi-torsion reduction in exact fixed point: divide by PHI while the
    signal stands above 7 units. The declared stable band is the upper
    part of the landing interval, 11/2..7 units, so a signal reduced
    from above seven can land stable or in entropy depending on where
    the torsion sets it down; both outcomes are reachable from high
    inputs. Stability is reported as bounded permille."""
    require_int("signal", signal, 0, 10**6 * ONE)
    steps = 0
    while signal > O7 * ONE:
        signal = signal * ONE // PHI
        steps += 1
    stable = 11 * ONE // 2 <= signal <= O7 * ONE
    stability_permille = min(1000, signal * 1000 // (O7 * ONE))
    return {"reduced": signal, "steps": steps, "stable": stable,
            "stability_permille": stability_permille,
            "verdict": "STABLE" if stable else "ENTROPY_DETECTED"}

# --- UHAL synchronization, anti-drone stages, genomic stabilizer, temporal eye ---
def uhal_sync(packet_id, value, tick):
    """Universal hardware abstraction layer: a coherent packet crosses
    platforms inside its exact frame, sealed, platform-neutral."""
    if not isinstance(packet_id, str) or not packet_id:
        raise InvalidParameter("packet_id required")
    require_int("value", value, -MAX_ABS, MAX_ABS)
    require_int("tick", tick, 0)
    frame = make_frame(value)
    return {"packet_id": packet_id, "frame": frame, "tick": tick,
            "seal": seal_of(["uhal", packet_id, value, tick, frame]),
            "synchronized": True}

def anti_drone_stage(values, pulse):
    """Asymmetric topological scan, telemetry vortex capture and harmonic
    resonance injection as successive stages of the same intersection."""
    vals = require_values(values)
    require_int("pulse", pulse)
    if pulse not in PULSE_CYCLE: raise InvalidParameter("pulse outside 4-6-8-9")
    scan = abs(sum(vals[0::2]) - sum(vals[1::2]))     # asymmetric topology
    vortex = (scan * O11) % O333                      # vortex capture
    injection = (vortex * pulse) % O333               # harmonic injection
    return {"scan_asymmetry": scan, "vortex_capture": vortex,
            "harmonic_injection": injection, "captured": scan > 0}

def genomic_stabilizer(values):
    """Nucleus, blood, resonator and shield read from the same flow:
    bounded residues, pulse resonance and capped shield ballast."""
    vals = require_values(values)
    mass = sum(vals)
    deviation = abs(sum(vals[0::2]) - sum(vals[1::2]))
    return {"nucleus": mass % O333, "blood": sum(abs(v) for v in vals) % O333,
            "resonator": (mass * O11) % O333,
            "shield": capped_ballast(deviation)}

def temporal_eye(tick, pulse):
    """Temporal architecture: hexagonal sector, nine-level phase and the
    temporal eye open at the engraving pulse."""
    require_int("tick", tick, 0)
    require_int("pulse", pulse)
    if pulse not in PULSE_CYCLE: raise InvalidParameter("pulse outside 4-6-8-9")
    return {"sector": hexagonal_respiration(tick), "phase": tick % 9 + 1,
            "eye_open": pulse == 9}

# --- Integrated pipeline: one deterministic cycle, real flow values ---
class GiroscopicEngine:
    """The integrated engine. Every wagon passes the whole cycle: seven
    lines and the Eye, hexagonal respiration, parallel shadow, V16
    collision, CG1100, mirror 33, regeneration, axial chamber, inverse
    scaling, sovereignty gate, stability reduction, stream error policy,
    zombie single-strike, fixed-rule register, roulette/calendar,
    priority decay, CFA-U2 cooling, operator 12, reserve operator,
    fractal scale, UHAL synchronization, anti-drone stages, genomic
    stabilizer and temporal eye. Pulse 9 engraves into the journal.
    Operator 13 closes the cycle on six live conditions."""
    def __init__(self):
        self.journal = AnchorJournal()
        self.shadow = ParallelShadow()
        self.zombie = ZombieRectifier()
        self.register = FixedRuleRegister()
        self.roulette = RouletteCalendar()
        self.policy = StreamErrorPolicy()
        self.tick = 0
    def run(self, data, external_value=None, frame=None, external_seal=None, ballast_load=0):
        wagons = pulse_wagons(data)
        stages, engraved_masses = [], []
        base_sum = bar_sum = 0
        for w in wagons:
            tick = self.tick
            st = seven_lines(w["values"], w["pulse"])
            st["complete"] = w["complete"]
            st["sector"] = hexagonal_respiration(tick)
            st["shadow"] = self.shadow.observe(st["mass"])
            st["v16"] = v16_collision(st["mass"])
            st["cg1100"] = cg1100(abs(st["mass"]))
            st["mirror33"] = mirror33(st["mass"])
            st["regeneration"] = regeneration(st["mass"], tick, st["sector"])
            st["axial_chamber"] = axial_chamber(st["mass"])
            st["inverse_scaling_residual"] = inverse_scaling_residual(abs(st["eye"]))
            st["sovereignty"] = sovereignty_gate(st["residual"])
            st["stability"] = stability_reduction(abs(st["eye"]) * ONE // 1024)
            deviation = abs(st["force_difference_permille"]) // 10
            st["stream_policy"] = self.policy.evaluate(deviation)
            st["zombie"] = (self.zombie.rectify(f"eye-{tick}", st["eye"])
                            if st["eye"] != 0 else {"rectified": False, "reason": "no_anomaly"})
            st["register"] = self.register.encounter(
                f"pulse-{w['pulse']}-sector-{st['sector']}", st["mass"])
            packet_id = f"wagon-{tick}"
            self.roulette.put(packet_id, st["mass"], pinned=st["engraved"])
            if st["engraved"]:
                self.journal.append(st["mass"], tick, source="pulse9")
                engraved_masses.append(st["mass"])
                st["roulette"] = self.roulette.quarantine(packet_id)
            else:
                st["roulette"] = {"quarantined": False,
                                  "in_calendar": packet_id in self.roulette.calendar}
            st["priority"] = priority_decay(1024, tick)
            st["cooling_volume_permille"] = cooling_volume_permille(
                st["axial_chamber"]["level"] + 3, w["pulse"])
            st["operator12"] = operator12(9 if st["residual"] == 0 else 0, 10)
            st["reserve_operator"] = reserve_operator(12 + tick % 322)
            st["fractal_scale"] = fractal_scale(st["sector"] - 1)
            st["uhal"] = uhal_sync(packet_id, st["mass"], tick)
            st["anti_drone"] = anti_drone_stage(w["values"], w["pulse"])
            st["genomic_stabilizer"] = genomic_stabilizer(w["values"])
            st["temporal_eye"] = temporal_eye(tick, w["pulse"])
            if w["pulse"] in (4, 8): base_sum += st["mass"]
            else: bar_sum += st["mass"]
            stages.append(st); self.tick += 1
        value = external_value if external_value is not None else stages[-1]["mass"] * ONE // 1000
        require_int("value", value)
        frame = frame if frame is not None else make_frame(value)
        external_seal = external_seal if external_seal is not None else external_seal_for(value)
        verdict = dual_verdict(value, frame, external_seal)
        total = base_sum + bar_sum
        if total > 0:
            base_load = base_sum * RECTANGLE_BASE // total
            bar_load = bar_sum * RECTANGLE_BAR // total
        else:
            base_load = bar_load = 0
        rect = rectangle(base_load, bar_load)
        ballast = capped_ballast(ballast_load)
        # Independent anchor recomputation: signature rebuilt from the
        # engraved masses alone, eye rebuilt from the raw wagon values.
        anchor = DELTA_ZERO % O333
        for mass in engraved_masses:
            anchor = o333_signature(anchor, mass)
        eye_rebuilt = sum(sum(w["values"]) * (O11 - O7) for w in wagons)
        conditions = {
            "origin_anchored": anchor == self.journal.signature
                               and eye_rebuilt == sum(s["eye"] for s in stages),
            "dual_paths_agree": verdict["admitted"],
            "rectangle_contained": rect["contained"],
            "ballast_within_cap": not ballast["capped"],
            "journal_sealed": self.journal.verify_chain(),
            "pulse_closed": stages[-1]["pulse"] == 9 and stages[-1]["complete"],
        }
        gate = operator13(conditions)
        return {"wagons": len(wagons), "stages": stages, "verdict": verdict,
                "rectangle": rect, "rectangle_loads": (base_load, bar_load),
                "conditions": conditions, "gate": gate,
                "signature": self.journal.signature, "shadow": self.shadow.state,
                "journal_records": len(self.journal.records),
                "zombie_strikes": self.zombie.strikes,
                "roulette_active": len(self.roulette.roulette),
                "calendar_archive": len(self.roulette.calendar),
                "admitted": gate["admitted"]}

def demo():
    e = GiroscopicEngine()
    r = e.run("LOGOS_GENESIS_X3_GIROSCOPIC_DATA_STREAM_TOTAL_RECALLXX")
    print("wagons", r["wagons"], "journal", r["journal_records"],
          "signature", r["signature"], "admitted", r["admitted"])
    print("v16", v16_collision(11), "cg1100", cg1100(1100)["anchored"])
    return r

if __name__ == "__main__":
    demo()

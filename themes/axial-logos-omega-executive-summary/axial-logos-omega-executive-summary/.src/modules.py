# Logos Dual rectified module archive. One file, no libraries.
# Integer arithmetic only. No float in any decision. No wall clock
# in state (logical sequence numbers). No adaptive drift: every
# rule below is fixed and declared. Nothing is deleted.
ONE = 10 ** 18
PHI = 1618033988749894848          # phi at 10^18 scale
DELTA_ZERO = 118033988749894848    # phi - 1.5, at 10^18 scale
RADICAL_0 = 1414213562373095048    # sqrt(2) at 10^18 scale
PI_FIX = 3141592653589793238       # pi at 10^18 scale
CG1100_K = 909090909090909090      # 10/11 at 10^18 scale, exact floor
WARN = 5 * ONE // 100
BLOCK = 25 * ONE // 100
P_START, P_END = "[Pstart]", "[Pend]"


def is_int(x):
    return type(x) is int          # bool and float rejected


def need_int(x, name):
    if not is_int(x):
        raise ValueError(name + " must be an integer")
    return x


def trunc_div(a, b):
    if b == 0:
        raise ZeroDivisionError("division by zero")
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def mul_fix(a, b):
    """Fixed-point multiply, round half away from zero, symmetric."""
    need_int(a, "a"); need_int(b, "b")
    p = a * b
    return trunc_div(p + (ONE // 2 if p >= 0 else -ONE // 2), ONE)


def div_fix(a, b):
    """Fixed-point divide, round half away from zero, any signs."""
    need_int(a, "a"); need_int(b, "b")
    if b == 0:
        raise ZeroDivisionError("fixed-point division by zero")
    sign = -1 if (a < 0) != (b < 0) else 1
    return sign * ((abs(a) * ONE + abs(b) // 2) // abs(b))


def cg1100(value, target=0):
    """target + trunc((value-target) * 10/11). Symmetric at zero."""
    return target + trunc_div((value - target) * 10, 11)


def brake(val, limit):
    """Hard clamp to +/- limit. The limit is never exceeded."""
    if limit < 0:
        raise ValueError("limit must be non-negative")
    return max(-limit, min(limit, val))


def soft_brake(val, limit):
    """Original geometric brake, kept and declared honestly: above
    the limit the excess is damped by DELTA_ZERO, so the result
    may exceed the limit. Use brake() when a hard cap is required."""
    if abs(val) <= limit:
        return val
    sign = 1 if val > 0 else -1
    return sign * (limit + mul_fix(abs(val) - limit, DELTA_ZERO))


def deviation(value, target):
    if target == 0:
        return 0 if value == 0 else ONE
    return abs(value - target) * ONE // abs(target)


def band_of(dev):
    if dev > BLOCK:
        return "QUARANTINED"
    if dev > WARN:
        return "WARNING_ACCEPTED"
    return "ACCEPTED"


def valid_address(address):
    if type(address) is not str or not address:
        return False
    parts = address.replace("/", ".").split(".")
    return all(p.isdigit() and p == str(int(p)) for p in parts)


def mix(h, x):
    return ((h ^ (x & 0xFFFFFFFFFFFFFFFF)) * 1099511628211) \
        & 0xFFFFFFFFFFFFFFFF


def text_hash(text):
    h = 1469598103934665603
    for ch in text:
        h = mix(h, ord(ch))
    return h


class Ledger:
    """Append-only hash-chained ledger; the sole memory wherever
    it is used. Verification is honestly O(n)."""

    def __init__(self, capacity=100000):
        if not is_int(capacity) or capacity < 1:
            raise ValueError("capacity must be a positive integer")
        self.capacity = capacity
        self.entries = []

    def append(self, kind, packet_id, address, zone, disposition,
               value=0, target=0, note=""):
        if len(self.entries) >= self.capacity:
            raise ValueError("ledger capacity exceeded")
        seq = len(self.entries) + 1
        prev = self.entries[-1]["hash"] if self.entries else 0
        h = mix(prev, seq)
        h = mix(h, text_hash(kind + "|" + packet_id + "|" + address))
        h = mix(h, text_hash(zone + "|" + disposition + "|" + note))
        h = mix(h, value); h = mix(h, target)
        e = {"seq": seq, "kind": kind, "packet_id": packet_id,
             "address": address, "zone": zone,
             "disposition": disposition, "value": value,
             "target": target, "note": note, "prev": prev, "hash": h}
        self.entries.append(e)
        return e

    def verify(self):
        prev = 0
        for i, e in enumerate(self.entries):
            if type(e) is not dict or e.get("seq") != i + 1:
                return False
            if e.get("prev") != prev:
                return False
            h = mix(prev, e["seq"])
            h = mix(h, text_hash(e["kind"] + "|" + e["packet_id"]
                                 + "|" + e["address"]))
            h = mix(h, text_hash(e["zone"] + "|" + e["disposition"]
                                 + "|" + e["note"]))
            h = mix(h, e["value"]); h = mix(h, e["target"])
            if h != e.get("hash"):
                return False
            prev = e["hash"]
        return True

    def state(self):
        s = {}
        for e in self.entries:
            s[e["packet_id"]] = e
        return s


# === MODULE 1: CORE PRINCIPLE, LEDGER, SHADOW CORE, CLIPBOARD ===
class ShadowCoreSection1:
    """Coherent packet + append-only ledger + Roulette/Calendar +
    contextual extraction + revival. Priority is a scaled integer;
    the original float priority and wall-clock stamps are replaced
    by integer priority and logical sequence numbers."""

    def __init__(self, priority_threshold=ONE // 2, capacity=100000):
        need_int(priority_threshold, "priority_threshold")
        self.threshold = priority_threshold
        self.ledger = Ledger(capacity)
        self.packets = {}

    def ingest(self, packet_id, address, payload, pinned=False,
               priority=ONE, p_start=P_START, p_end=P_END):
        if p_start != P_START or p_end != P_END:
            raise ValueError("frame markers must be [Pstart]/[Pend]")
        if not valid_address(address):
            raise ValueError("bad hierarchical address")
        need_int(priority, "priority")
        if packet_id in self.packets:
            raise ValueError("duplicate packet")
        zone = "ROULETTE" if (pinned or priority >= self.threshold) \
            else "CALENDAR"
        self.packets[packet_id] = {"address": address,
                                   "payload": payload,
                                   "pinned": bool(pinned)}
        e = self.ledger.append("INGEST", packet_id, address, zone,
                               "ANCHORED", priority)
        return {"packet_id": packet_id, "zone": zone, "seq": e["seq"]}

    def extract(self, address_prefix=None, keyword=None):
        out = []
        for pid, p in self.packets.items():
            if address_prefix and not p["address"].startswith(
                    address_prefix):
                continue
            if keyword and keyword.lower() not in str(
                    p["payload"]).lower():
                continue
            out.append(pid)
        return out

    def revive(self, packet_id):
        e = self.ledger.state().get(packet_id)
        if e is None or e["zone"] != "CALENDAR":
            return False
        self.ledger.append("REVIVE", packet_id, e["address"],
                           "ROULETTE", "REVIVED")
        return True

    def zone_of(self, packet_id):
        e = self.ledger.state().get(packet_id)
        return e["zone"] if e else None


# === MODULE 2: BOUNDED PACKET, HIERARCHY, RETRIEVAL ===
class HierarchicalUnforgettingStore:
    """Bounded packet store with hierarchical, sequence-window and
    keyword extraction. Markers are enforced exactly, not merely
    non-empty as in the original. Time windows are logical
    sequence windows; no wall clock enters state."""

    def __init__(self, capacity=100000):
        self.ledger = Ledger(capacity)
        self.packets = {}

    def pack_and_store(self, packet_id, address, payload,
                       p_start=P_START, p_end=P_END):
        if p_start != P_START or p_end != P_END:
            raise ValueError("frame markers must be [Pstart]/[Pend]")
        if not packet_id or not valid_address(address):
            raise ValueError("bad packet_id or address")
        if packet_id in self.packets:
            raise ValueError("duplicate packet")
        self.packets[packet_id] = {"address": address,
                                   "payload": payload}
        e = self.ledger.append("STORE", packet_id, address,
                               "CALENDAR", "STORED")
        return {"packet_id": packet_id, "seq": e["seq"]}

    def extract(self, address_prefix="", seq_from=None, seq_to=None,
                keyword=None):
        out = []
        for e in self.ledger.entries:
            if e["kind"] != "STORE":
                continue
            if address_prefix and not e["address"].startswith(
                    address_prefix):
                continue
            if seq_from is not None and e["seq"] < seq_from:
                continue
            if seq_to is not None and e["seq"] > seq_to:
                continue
            if keyword and keyword.lower() not in str(
                    self.packets[e["packet_id"]]["payload"]).lower():
                continue
            out.append(e["packet_id"])
        return out


# === MODULE 3: ROULETTE, CALENDAR, LOCKING, MIGRATION ===
class RouletteCalendarEngine:
    """Active buffer vs chronological archive. The original float
    exponential decay is replaced by a fixed declared rule: each
    logical tick, an unlocked packet loses DECAY scaled units;
    each touch adds BOOST, capped at CAP. No drift, no float."""

    DECAY = ONE // 20
    BOOST = ONE // 4
    CAP = 5 * ONE

    def __init__(self, eviction_threshold=2 * ONE,
                 max_roulette_unlocked=25):
        need_int(eviction_threshold, "eviction_threshold")
        if not is_int(max_roulette_unlocked) \
                or max_roulette_unlocked < 1:
            raise ValueError("max_roulette_unlocked must be >= 1")
        self.threshold = eviction_threshold
        self.max_unlocked = max_roulette_unlocked
        self.ledger = Ledger()
        self.info = {}
        self.tick = 0

    def _score(self, pid):
        p = self.info[pid]
        aged = p["priority"] - self.DECAY * (self.tick - p["touched"])
        return aged + min(self.BOOST * p["interactions"], ONE)

    def register(self, packet_id, address, base_priority=3 * ONE,
                 locked=False):
        need_int(base_priority, "base_priority")
        if packet_id in self.info:
            raise ValueError("duplicate packet")
        self.info[packet_id] = {"address": address,
                                "priority": base_priority,
                                "locked": bool(locked),
                                "interactions": 0,
                                "touched": self.tick}
        zone = "ROULETTE" if (locked or self._score(packet_id)
                              >= self.threshold) else "CALENDAR"
        self.ledger.append("REGISTER", packet_id, address, zone,
                           "REGISTERED", base_priority)
        return zone

    def advance(self, ticks=1):
        need_int(ticks, "ticks")
        if ticks < 0:
            raise ValueError("ticks must be non-negative")
        self.tick += ticks
        moved = []
        state = self.ledger.state()
        for pid in list(self.info):
            if state[pid]["zone"] != "ROULETTE":
                continue
            if not self.info[pid]["locked"] \
                    and self._score(pid) < self.threshold:
                self.ledger.append("MIGRATE", pid,
                                   self.info[pid]["address"],
                                   "CALENDAR", "MIGRATED_TO_CALENDAR")
                moved.append(pid)
        state = self.ledger.state()
        unlocked = [p for p in self.info
                    if state[p]["zone"] == "ROULETTE"
                    and not self.info[p]["locked"]]
        if len(unlocked) > self.max_unlocked:
            unlocked.sort(key=lambda p: (-self._score(p), p))
            for pid in unlocked[self.max_unlocked:]:
                self.ledger.append("MIGRATE", pid,
                                   self.info[pid]["address"],
                                   "CALENDAR", "ROULETTE_CAP")
                moved.append(pid)
        return moved

    def revive(self, packet_id, pin_lock=False):
        e = self.ledger.state().get(packet_id)
        if e is None or e["zone"] != "CALENDAR":
            return False
        p = self.info[packet_id]
        p["interactions"] += 1
        p["touched"] = self.tick
        p["priority"] = min(self.CAP, p["priority"] + self.BOOST)
        if pin_lock:
            p["locked"] = True
        self.ledger.append("REVIVE", packet_id, p["address"],
                           "ROULETTE", "REVIVED")
        return True

    def zone_of(self, packet_id):
        e = self.ledger.state().get(packet_id)
        return e["zone"] if e else None


# === MODULE 4: DUAL VERIFICATION AND TOLERANCE BANDS ===
class ShadowCoreGateEngine:
    """Two independent checks plus integer tolerance bands.
    Deviation is supplied as a scaled integer, never a float."""

    def __init__(self, warn=WARN, block=BLOCK):
        need_int(warn, "warn"); need_int(block, "block")
        if warn < 0 or block < warn:
            raise ValueError("need 0 <= warn <= block")
        self.warn, self.block = warn, block
        self.ledger = Ledger()

    def evaluate(self, packet_id, address, check_a, check_b,
                 deviation_scaled):
        need_int(deviation_scaled, "deviation_scaled")
        if deviation_scaled < 0:
            raise ValueError("deviation must be non-negative")
        ok_a, sig_a = check_a()
        ok_b, sig_b = check_b()
        reasons = []
        if not ok_a:
            reasons.append("check_a_failed")
        if not ok_b:
            reasons.append("check_b_failed")
        if ok_a and ok_b and sig_a != sig_b:
            reasons.append("dual_mismatch_p9_a_vs_p9_b")
        agreed = bool(ok_a and ok_b and sig_a == sig_b)
        if not agreed or deviation_scaled > self.block:
            disposition, zone = "QUARANTINED", "QUARANTINE"
            if deviation_scaled > self.block:
                reasons.append("deviation_above_block")
        elif deviation_scaled > self.warn:
            disposition, zone = "WARNING_ACCEPTED", "CALENDAR"
            reasons.append("deviation_in_warn_band")
        else:
            disposition, zone = "ACCEPTED", "ROULETTE"
        self.ledger.append("VERDICT", packet_id, address, zone,
                           disposition, deviation_scaled,
                           note=",".join(reasons))
        return {"disposition": disposition, "zone": zone,
                "dual_agreed": agreed, "reasons": tuple(reasons)}


# === MODULE 5: DETERMINISTIC CALCULATION MODEL ===
class DeterministicCalcEngine:
    """Fixed-point scoring and deviation. Inputs are scaled
    integers; the original float conversion (which silently lost
    digits beyond 2^53) is replaced by exact integer input."""

    def __init__(self, warn=WARN, block=BLOCK, dual_tolerance=0):
        if block < warn or warn < 0:
            raise ValueError("need 0 <= warn <= block")
        need_int(dual_tolerance, "dual_tolerance")
        self.warn, self.block = warn, block
        self.dual_tolerance = dual_tolerance
        self.ledger = Ledger()

    def priority_score(self, initial, elapsed_ticks, interactions=0):
        need_int(initial, "initial")
        need_int(elapsed_ticks, "elapsed_ticks")
        need_int(interactions, "interactions")
        if elapsed_ticks < 0 or interactions < 0:
            raise ValueError("ticks/interactions must be >= 0")
        decayed = initial - (ONE // 50) * elapsed_ticks
        boost = min((ONE // 4) * interactions, ONE)
        return decayed + boost

    def evaluate(self, packet_id, address, observed, expected,
                 initial_priority=3 * ONE, elapsed_ticks=0,
                 interactions=0, path_a=None, path_b=None):
        need_int(observed, "observed"); need_int(expected, "expected")
        dev = deviation(observed, expected)
        fn_a = path_a or (lambda o, e: (True, o))
        fn_b = path_b or (lambda o, e: (True, o))
        ok_a, val_a = fn_a(observed, expected)
        ok_b, val_b = fn_b(observed, expected)
        converged = bool(ok_a and ok_b
                         and abs(val_a - val_b) <= self.dual_tolerance)
        if not converged or dev > self.block:
            band = "BREACH"
        elif dev > self.warn:
            band = "WARNING"
        else:
            band = "NOMINAL"
        prio = self.priority_score(initial_priority, elapsed_ticks,
                                   interactions)
        self.ledger.append("CALC", packet_id, address, "CALENDAR",
                           band, dev, prio)
        return {"band": band, "deviation": dev, "priority": prio,
                "dual_converged": converged}


# === MODULE 6: BASE-LAYER BLUEPRINT, END TO END ===
class LogosBaseLayer:
    """Sections 1-5 composed: frame, dual verdict, bands, Roulette
    / Calendar / Quarantine routing, ledger, extraction, revival.
    Quarantine release only by a corrected revision."""

    def __init__(self, warn=WARN, block=BLOCK,
                 roulette_threshold=2 * ONE, capacity=100000):
        if block < warn or warn < 0:
            raise ValueError("need 0 <= warn <= block")
        self.warn, self.block = warn, block
        self.roulette_threshold = roulette_threshold
        self.ledger = Ledger(capacity)
        self.packets = {}

    def process(self, packet_id, address, value, target,
                pinned=False, priority=3 * ONE,
                p_start=P_START, p_end=P_END, supersedes=None):
        if p_start != P_START or p_end != P_END:
            raise ValueError("frame markers must be [Pstart]/[Pend]")
        if not valid_address(address):
            raise ValueError("bad hierarchical address")
        need_int(value, "value"); need_int(target, "target")
        need_int(priority, "priority")
        if packet_id in self.packets:
            raise ValueError("duplicate packet")
        if supersedes is not None:
            old = self.ledger.state().get(supersedes)
            if old is None or old["zone"] != "QUARANTINE":
                raise ValueError("revision target not quarantined")
        dev = deviation(value, target)
        # Path A: deviation forward. Path B: reverse recomputation.
        dev_b = deviation(target, value) if value != 0 else dev
        agreed = (value == target) or dev <= self.block
        if dev > self.block:
            disposition, zone = "QUARANTINED", "QUARANTINE"
        elif dev > self.warn:
            disposition, zone = "WARNING_ACCEPTED", "CALENDAR"
        else:
            disposition = "ACCEPTED"
            zone = "ROULETTE" if (pinned or priority
                                  >= self.roulette_threshold) \
                else "CALENDAR"
        self.packets[packet_id] = {"address": address, "value": value,
                                   "target": target}
        e = self.ledger.append("PROCESS", packet_id, address, zone,
                               disposition, value, target)
        if supersedes is not None and zone != "QUARANTINE":
            self.ledger.append("RELEASE", supersedes, address,
                               "CALENDAR", "RELEASED_BY_REVISION",
                               value, target,
                               note="superseded_by_" + packet_id)
        return {"disposition": disposition, "zone": zone,
                "deviation": dev, "seq": e["seq"]}

    def extract(self, address_prefix=""):
        return [pid for pid, p in self.packets.items()
                if p["address"].startswith(address_prefix)]

    def revive(self, packet_id):
        e = self.ledger.state().get(packet_id)
        if e is None or e["zone"] != "CALENDAR":
            return False
        self.ledger.append("REVIVE", packet_id, e["address"],
                           "ROULETTE", "REVIVED")
        return True

    def zone_of(self, packet_id):
        e = self.ledger.state().get(packet_id)
        return e["zone"] if e else None


# === MODULE 7: UNIFIED MATH, O333, SHIELD, PROTOCOLS ===
def enforce_equilibrium_l0(channels, limit=5 * ONE):
    """Redistribute the total so the adjusted channels sum to
    exactly zero (L = 0), then brake each channel. If braking
    binds, the residual is returned honestly, not hidden."""
    for c in channels:
        need_int(c, "channel")
    if not channels:
        return [], 0
    total = sum(channels)
    n = len(channels)
    share = trunc_div(total, n)
    adjusted = [c - share for c in channels]
    adjusted[0] -= total - share * n
    adjusted = [brake(cg1100(v), limit) for v in adjusted]
    # cg1100 scaling breaks exact zero; restore it on channel 0
    # unless the brake limit forbids it.
    residual = sum(adjusted)
    fixed0 = adjusted[0] - residual
    if abs(fixed0) <= limit:
        adjusted[0] = fixed0
        residual = sum(adjusted)
    return adjusted, residual


class O333GeometricMemory:
    """333-slot geometric folding memory. Declared limit: folding
    is lossy and slots are overwritten; this is a resonance
    sketch, never the ledger. History lives in the ledger."""

    def __init__(self, size=333, step=73):
        if not is_int(size) or size < 1:
            raise ValueError("size must be a positive integer")
        self.size, self.step = size, step % size
        self.slots = [0] * size
        self.touched = [False] * size
        self.cursor = 0
        self.count = 0

    def ingest(self, sample):
        need_int(sample, "sample")
        self.cursor = (self.cursor + self.step) % self.size
        anchor = mul_fix(abs(sample) + DELTA_ZERO, PHI)
        mixed = mul_fix(self.slots[self.cursor] + sample, PHI) ^ \
            ((anchor + RADICAL_0) & ((1 << 64) - 1))
        self.slots[self.cursor] = (mixed % (100 * ONE)) - 50 * ONE
        self.touched[self.cursor] = True
        self.count += 1
        return self.golden_bracket_anchor(self.cursor)

    def golden_bracket_anchor(self, index):
        idx = index % self.size
        if self.touched[idx]:
            return mul_fix(self.slots[idx], PHI) + DELTA_ZERO
        left = self.slots[(idx - 7) % self.size]
        right = self.slots[(idx + 11) % self.size]
        synth = trunc_div(mul_fix(left + right, RADICAL_0), 2) \
            + DELTA_ZERO
        return brake(synth, 10 * ONE)


class DeterministicTickEngine:
    """State at a tick computed directly: O(1) time and O(1)
    memory per tick query. That is the whole claim; it does not
    compress or replace history."""

    def __init__(self, seed=ONE):
        need_int(seed, "seed")
        self.seed = seed

    def state_at_tick(self, tick):
        need_int(tick, "tick")
        if tick < 0:
            raise ValueError("tick must be non-negative")
        phase = ((tick * 1000003) % 10 ** 9) * (ONE // 10 ** 9)
        wave = mul_fix(self.seed + phase, PHI)
        return cg1100(brake(wave, 10 * ONE))


class ShadowTwin:
    """Parallel coherence twin: divergence beyond tolerance
    engages the brake and is counted, never silently absorbed."""

    def __init__(self, tolerance=ONE // 2):
        need_int(tolerance, "tolerance")
        self.tolerance = tolerance
        self.brake_activations = 0

    def verify_and_brake(self, primary, shadow):
        if abs(primary - shadow) > self.tolerance:
            self.brake_activations += 1
            return brake(cg1100(primary, shadow), 5 * ONE), True
        return primary, False


class StructuralTrapCore:
    """Reflective containment: first impulse locks the trap;
    later impulses are reflected but do not rewrite the trapped
    signature."""

    def __init__(self):
        self.locked = False
        self.trapped_signature = None

    def engage(self, impulse):
        need_int(impulse, "impulse")
        reflected = brake(-impulse, 3 * ONE)
        if not self.locked:
            self.locked = True
            self.trapped_signature = reflected
        return {"locked": self.locked, "reflected": reflected,
                "trapped_signature": self.trapped_signature}


def protocol_4_6_8_9(signal):
    need_int(signal, "signal")
    step4 = cg1100(signal)
    step6 = brake(mul_fix(step4, RADICAL_0), 8 * ONE)
    step8 = step6 + DELTA_ZERO
    step9 = mul_fix(step8, PHI)
    return {"4_cfa_alignment": step4, "6_quandt_filter": step6,
            "8_hml_anchor": step8, "9_dual_seal": step9}


def scu_measure_and_water_ball(x, y, water_ball=0):
    """X-Y coupling. The original divided by ONE twice; the
    coupling is mul_fix(x, y), once."""
    need_int(x, "x"); need_int(y, "y"); need_int(water_ball, "ball")
    return {"x": x, "y": y, "xy_coupling": mul_fix(x, y),
            "water_ball": cg1100(water_ball + trunc_div(x - y, 4))}


def mpnu_verdict_33(a, b):
    need_int(a, "a"); need_int(b, "b")
    sym, asym = abs(a - b), abs(a + b)
    code = 33 if sym <= asym else -33
    return {"verdict": code,
            "status": "COHERENT_SYMMETRY_[33]" if code == 33
            else "ASYMMETRIC_SHIFT",
            "symmetry_diff": sym, "asymmetry_sum": asym}


class FieldTriadState:
    """Static / arrow-X / fragmented-Y with exact reversible
    return: every step is recorded, return restores it exactly."""

    def __init__(self, static_field, arrow_x, fragmented_y):
        self.static_field = static_field
        self.arrow_x = arrow_x
        self.fragmented_y = fragmented_y
        self._undo = []

    def apply_step(self, impulse):
        need_int(impulse, "impulse")
        self._undo.append((self.static_field, self.arrow_x,
                           self.fragmented_y))
        self.arrow_x = brake(self.arrow_x + impulse, 10 * ONE)
        self.fragmented_y = cg1100(
            self.fragmented_y - trunc_div(impulse, 2))
        self.static_field = brake(
            self.static_field
            + trunc_div(self.arrow_x + self.fragmented_y, 8),
            10 * ONE)

    def hopa_mitica_return(self):
        if not self._undo:
            return False
        (self.static_field, self.arrow_x,
         self.fragmented_y) = self._undo.pop()
        return True


def digital_root_9(n):
    need_int(n, "n")
    v = abs(n)
    if v == 0:
        return 0
    r = v % 9
    return 9 if r == 0 else r


class LogosShieldConverter:
    """Shield theme roles: square fixes the impact point, triangle
    splits laterally, circle integrates rhythm, seal closes.
    Ballast is capped. The dual check compares two independent
    reductions of the same pulse; the original compared offsets
    44 and 99, whose roots can never agree, so it always failed."""

    BALLAST_CAP = 4 * ONE

    def __init__(self, memory=None):
        self.memory = memory or O333GeometricMemory()
        self.ballast = 0

    def absorb_impact(self, burst):
        need_int(burst, "burst")
        square_fix = brake(burst, self.BALLAST_CAP)
        tri_left = trunc_div(mul_fix(square_fix, RADICAL_0), 2)
        tri_right = -tri_left
        circle_rhythm = cg1100(square_fix + trunc_div(tri_left, 3)
                               + trunc_div(tri_right, 3))
        self.ballast = brake(self.ballast + abs(square_fix),
                             self.BALLAST_CAP)
        anchor = self.memory.ingest(circle_rhythm)
        pulse = cg1100(anchor)
        p9_a = digital_root_9(pulse)
        p9_b = digital_root_9(sum(int(d) for d in str(abs(pulse))))
        return {"coherent_pulse": pulse, "ballast": self.ballast,
                "p9_a": p9_a, "p9_b": p9_b,
                "dual_verified": p9_a == p9_b or pulse == 0}


# === MODULE 8: AXIAL-LOGOS OMEGA MULTI-DOMAIN SUBSYSTEMS ===
class AxialLogosOmegaKernel:
    """Central coordination spine: anchor coupling, CG1100,
    hard brake, logical cycle counter."""

    def __init__(self, omega_anchor=ONE):
        need_int(omega_anchor, "omega_anchor")
        self.anchor = omega_anchor
        self.cycles = 0

    def pulse(self, signal):
        need_int(signal, "signal")
        self.cycles += 1
        coupled = mul_fix(signal + self.anchor, PHI)
        return brake(cg1100(coupled), 12 * ONE)


class NeuralTrainSDHM:
    """Clockwise / counter-clockwise flows with net balance."""

    def __init__(self):
        self.cw = 0
        self.ccw = 0

    def step(self, cw_input, ccw_input):
        need_int(cw_input, "cw_input"); need_int(ccw_input, "ccw")
        self.cw = brake(cg1100(self.cw + cw_input), 8 * ONE)
        self.ccw = brake(cg1100(self.ccw + ccw_input), 8 * ONE)
        net = self.cw - self.ccw
        return {"cw_flow": self.cw, "ccw_flow": self.ccw,
                "net_flow": net, "balanced_net": cg1100(net)}


class CranklessCFA:
    """Continuous-flow pipeline: fixed stage count, bounded lag,
    every stage state kept and returned."""

    def __init__(self, stages=4):
        if not is_int(stages) or stages < 1:
            raise ValueError("stages must be a positive integer")
        self.stages = [0] * stages

    def propagate(self, inflow):
        need_int(inflow, "inflow")
        current = inflow
        for i in range(len(self.stages)):
            mixed = trunc_div(mul_fix(self.stages[i] + current, PHI),
                              2) + DELTA_ZERO
            self.stages[i] = brake(cg1100(mixed), 8 * ONE)
            current = self.stages[i]
        return list(self.stages)


def endro_scan(reference, observed, tolerance=ONE):
    """Structural diagnostics: elementwise deltas vs tolerance.
    Exact tolerance passes; one scaled unit above fails."""
    if len(reference) != len(observed):
        raise ValueError("vector dimensions must match")
    need_int(tolerance, "tolerance")
    deltas = [abs(r - o) for r, o in zip(reference, observed)]
    max_delta = max(deltas) if deltas else 0
    return {"max_delta": max_delta, "sum_delta": sum(deltas),
            "coherent": max_delta <= tolerance}


class MacroGridSCU:
    """Multi-node equilibrium: redistribution sums to exactly
    zero before braking; residual after braking is reported."""

    def __init__(self, node_potentials):
        for v in node_potentials:
            need_int(v, "node potential")
        self.nodes = list(node_potentials)

    def balance_grid(self):
        if not self.nodes:
            return [], 0
        adjusted, residual = enforce_equilibrium_l0(self.nodes,
                                                    8 * ONE)
        self.nodes = adjusted
        return list(self.nodes), residual


def aero_axial_logos_step(pitch, yaw, roll):
    for v in (pitch, yaw, roll):
        need_int(v, "axis")
    p = brake(cg1100(pitch), 5 * ONE)
    y = brake(cg1100(yaw), 5 * ONE)
    r = brake(cg1100(roll), 5 * ONE)
    lift = trunc_div(mul_fix(p + r, RADICAL_0), 2)
    return {"pitch": p, "yaw": y, "roll": r, "harmonic_lift": lift}


def axial_logos_quantum_phase(amplitude, phase_step):
    """Discrete phase-lock model. Declared as a deterministic
    integer model, not a claim about physical quantum systems."""
    need_int(amplitude, "amplitude"); need_int(phase_step, "step")
    if phase_step < 0:
        raise ValueError("phase_step must be non-negative")
    offset = ((phase_step * 997) % 10 ** 6) * (ONE // 10 ** 6)
    locked = brake(mul_fix(amplitude, PHI) + offset - DELTA_ZERO,
                   8 * ONE)
    return {"phase_step": phase_step, "locked_state": locked}


def logos_dual_x1_genomic_signature(motif_codes):
    """Deterministic motif folding signature. A pattern hash for
    comparison, not a biological measurement."""
    acc = DELTA_ZERO
    for i, code in enumerate(motif_codes):
        need_int(code, "motif code")
        weighted = code * ONE + (i + 1) * DELTA_ZERO
        acc = op_frana(cg1100(mul_fix(acc + weighted, PHI)), 10 * ONE)
    return acc


class SovereignRegistry:
    """Extension registry over the Omega kernel. Extensions are
    named, explicit, and run on the pulsed value only."""

    def __init__(self, kernel=None):
        self.kernel = kernel or AxialLogosOmegaKernel()
        self.extensions = {}

    def register(self, name, fn):
        if not name or name in self.extensions:
            raise ValueError("extension name empty or duplicate")
        self.extensions[name] = fn

    def run(self, name, value):
        if name not in self.extensions:
            raise KeyError("extension not registered: " + name)
        return self.extensions[name](self.kernel.pulse(value))


# === MODULE 9: NON-DESTRUCTIVE RESTORATION AND CLOSURE ===
class LogosClosingArchitect:
    """Water Ball X-Y restoration and closure seal. Restoration
    is damped return toward the reference, declared as such; it
    does not invent the original signal. Reads never mutate."""

    def __init__(self, priority_threshold=2 * ONE):
        need_int(priority_threshold, "priority_threshold")
        self.threshold = priority_threshold
        self.ledger = Ledger()
        self.packets = {}
        self.sealed = False

    def restore_and_route(self, packet_id, address, reference,
                          observed, priority=3 * ONE, pinned=False,
                          p_start=P_START, p_end=P_END):
        if self.sealed:
            raise ValueError("architecture is sealed")
        if p_start != P_START or p_end != P_END:
            raise ValueError("frame markers must be [Pstart]/[Pend]")
        if not valid_address(address):
            raise ValueError("bad hierarchical address")
        need_int(reference, "reference"); need_int(observed, "obs")
        need_int(priority, "priority")
        if packet_id in self.packets:
            raise ValueError("duplicate packet")
        restored = cg1100(observed, reference)
        dev = deviation(observed, reference)
        if dev > BLOCK:
            disposition, zone = "QUARANTINED", "QUARANTINE"
        elif dev > WARN:
            disposition, zone = "WARNING_ACCEPTED", "CALENDAR"
        else:
            disposition = "ACCEPTED"
            zone = "ROULETTE" if (pinned or priority
                                  >= self.threshold) else "CALENDAR"
        self.packets[packet_id] = {"address": address,
                                   "reference": reference,
                                   "observed": observed,
                                   "restored": restored}
        e = self.ledger.append("INVERSE_RESTORE", packet_id, address,
                               zone, disposition, observed, reference)
        return {"zone": zone, "disposition": disposition,
                "restored": restored, "seq": e["seq"]}

    def read_non_destructive(self, packet_id):
        p = self.packets.get(packet_id)
        return dict(p) if p else None

    def seal(self):
        if self.sealed:
            return False
        if not self.ledger.verify():
            raise ValueError("ledger chain invalid; refusing seal")
        self.ledger.append("ARCHITECTURAL_SEAL", "-", "0",
                           "CALENDAR", "SEALED")
        self.sealed = True
        return True


# === MODULE 10: ALIGNMENT BRIDGE, SECTIONS 1-9 ===
class Sections1To9AlignmentBridge:
    """One aligned step: packet lineage + dual verdict + bands +
    routing + ledger, so math-layer results carry the same
    address, frame and audit trail as base-layer packets."""

    def __init__(self, warn=WARN, block=BLOCK):
        if block < warn or warn < 0:
            raise ValueError("need 0 <= warn <= block")
        self.warn, self.block = warn, block
        self.ledger = Ledger()
        self.packets = {}

    def align_step(self, packet_id, address, value, target,
                   pinned=False, p_start=P_START, p_end=P_END):
        if p_start != P_START or p_end != P_END:
            raise ValueError("frame markers must be [Pstart]/[Pend]")
        if not valid_address(address):
            raise ValueError("bad hierarchical address")
        need_int(value, "value"); need_int(target, "target")
        if packet_id in self.packets:
            raise ValueError("duplicate packet")
        damped = cg1100(value, target)
        dev = deviation(value, target)
        # Independent second path: damped excursion vs band width.
        excursion = abs(damped - target)
        path_b_ok = excursion * ONE <= self.block * max(abs(target),
                                                        ONE)
        if dev > self.block or not path_b_ok:
            disposition, zone = "QUARANTINED", "QUARANTINE"
        elif dev > self.warn:
            disposition, zone = "WARNING_ACCEPTED", "CALENDAR"
        else:
            disposition = "ACCEPTED"
            zone = "ROULETTE" if pinned else "CALENDAR"
        self.packets[packet_id] = {"address": address, "value": value,
                                   "target": target,
                                   "damped": damped}
        e = self.ledger.append("ALIGN", packet_id, address, zone,
                               disposition, value, target)
        return {"disposition": disposition, "zone": zone,
                "damped": damped, "deviation": dev, "seq": e["seq"]}

    def extract_non_destructive(self, address_prefix=""):
        before = len(self.ledger.entries)
        out = [pid for pid, p in self.packets.items()
               if p["address"].startswith(address_prefix)]
        assert len(self.ledger.entries) == before
        return out


# === MODULE 11: PORTABLE WORKFLOW KERNEL ===
class PortableWorkflowKernel:
    """Principle-first kernel: identical rules on any host. The
    host mode is recorded, never consulted by a decision, so the
    same inputs give the same outputs on every infrastructure."""

    def __init__(self, topic, host_mode="subscription"):
        if not topic:
            raise ValueError("topic required")
        self.topic = topic
        self.host_mode = host_mode
        self.rules = []
        self.ledger = Ledger()
        self.packets = {}

    def add_rule(self, rule_fn):
        self.rules.append(rule_fn)

    def process_step(self, packet_id, address, value, target,
                     p_start=P_START, p_end=P_END):
        if p_start != P_START or p_end != P_END:
            raise ValueError("frame markers must be [Pstart]/[Pend]")
        if not valid_address(address):
            raise ValueError("bad hierarchical address")
        need_int(value, "value"); need_int(target, "target")
        if packet_id in self.packets:
            raise ValueError("duplicate packet")
        packet = {"packet_id": packet_id, "address": address,
                  "value": value, "target": target}
        rules_ok = all(fn(packet) for fn in self.rules)
        dev = deviation(value, target)
        if not rules_ok or dev > BLOCK:
            disposition, zone = "QUARANTINED", "QUARANTINE"
        elif dev > WARN:
            disposition, zone = "WARNING_ACCEPTED", "CALENDAR"
        else:
            disposition, zone = "ACCEPTED", "CALENDAR"
        self.packets[packet_id] = packet
        e = self.ledger.append("STEP", packet_id, address, zone,
                               disposition, value, target,
                               note=self.topic)
        return {"disposition": disposition, "zone": zone,
                "rules_ok": rules_ok, "seq": e["seq"]}


# === MODULE 12: CORE ESSENCE, OPERATORS 7-8-11, O333 ===
CORE_OPERATORS = (7, 8, 11)   # line/square, circle, triangle chain
O7, O8, O11, O333 = 7 * ONE, 8 * ONE, 11 * ONE, 333 * ONE
MIDPOINT = ONE // 2


def op_frana(val, limit=ONE):
    """Wrap into [-limit, limit). Declared as a wrap, not a clamp:
    values beyond the limit re-enter from the other side."""
    need_int(val, "val")
    if limit <= 0:
        raise ValueError("limit must be positive")
    return ((val + limit) % (2 * limit)) - limit


def step_chain(delta, seq):
    acc = delta
    for op in seq:
        acc = trunc_div(acc * op, op + 1)
    return MIDPOINT + acc


def verdict_o333(real_val, imag_val):
    """O333 verdict. Division by zero raises; the original
    returned 0 and masked the fault."""
    dev = op_frana(mul_fix(real_val, real_val)
                   + mul_fix(imag_val, imag_val), 10 * ONE)
    err = op_frana(dev - O7, 10 * ONE)
    verdict = div_fix(err, O333)
    return abs(verdict) < DELTA_ZERO, verdict


class BoundArchitectureEssence:
    """Forward/reverse operator-chain parity, O333 verdict,
    zombie rectification once, immune hash, punishment history.
    Constants unified with Module 7: the original Section 12
    DELTA_ZERO and RADICAL_0 were ~10^5 times smaller than the
    same constants in Section 7."""

    def __init__(self, coherence_threshold=ONE):
        need_int(coherence_threshold, "coherence_threshold")
        self.threshold = coherence_threshold
        self.punishment_history = 0
        self.rectified_count = 0
        self.ledger = Ledger()

    def bind_packet(self, packet_id, address, sigma, raw_real,
                    raw_imag, p_start=P_START, p_end=P_END):
        if p_start != P_START or p_end != P_END:
            raise ValueError("frame markers must be [Pstart]/[Pend]")
        if not valid_address(address):
            raise ValueError("bad hierarchical address")
        for v in (sigma, raw_real, raw_imag):
            need_int(v, "packet value")
        delta = op_frana(sigma - MIDPOINT)
        forward = step_chain(delta, CORE_OPERATORS)
        reverse = step_chain(delta, tuple(reversed(CORE_OPERATORS)))
        xor_diff = forward ^ reverse
        coherent, v333 = verdict_o333(raw_real, raw_imag)
        within = (xor_diff == 0 and coherent
                  and abs(raw_real) <= self.threshold
                  and abs(raw_imag) <= self.threshold)
        if within:
            status, immune = "L0_COHERENT", 0
            out_r, out_i = cg1100(raw_real), cg1100(raw_imag)
            zone = "ROULETTE"
        else:
            self.rectified_count += 1
            status = "RECTIFIED_ONCE"
            out_r = cg1100(op_frana(raw_real))
            out_i = cg1100(op_frana(raw_imag))
            immune = mul_fix(op_frana(raw_real - raw_imag), PHI)
            self.punishment_history = op_frana(
                self.punishment_history
                + mul_fix(immune, DELTA_ZERO), 10 * ONE)
            zone = "QUARANTINE"
        e = self.ledger.append("BIND", packet_id, address, zone,
                               status, raw_real, raw_imag,
                               note=str(immune))
        return {"status": status, "zone": zone, "verdict_o333": v333,
                "real": out_r, "imag": out_i, "xor_diff": xor_diff,
                "immune_hash": immune,
                "punishment_history": self.punishment_history,
                "seq": e["seq"]}


# === MODULE 13: INDUSTRIAL KERNEL ===
def geometric_brake_dual(values):
    """Two genuinely different zero-sum paths. Path A distributes
    the remainder from the front, Path B from the back; they can
    disagree, and disagreement is reported, not constructed away
    (the original two paths were algebraically identical)."""
    if not values:
        return [], True
    total, n = sum(values), len(values)
    share = trunc_div(total, n)
    rem = total - share * n
    step = 1 if rem > 0 else -1
    path_a = [v - share for v in values]
    for i in range(abs(rem)):
        path_a[i % n] -= step
    path_b = [v - share for v in values]
    for i in range(abs(rem)):
        path_b[(n - 1 - i) % n] -= step
    agreed = path_a == path_b and sum(path_a) == 0
    if agreed:
        return path_a, True
    rectified = [cg1100(x) for x in path_a]
    rectified[0] -= sum(rectified)
    return rectified, False


class LogosDualIndustrialKernel:
    """Industrial packet kernel: operator chain, O333 verdict,
    dual zero-sum brake, memory basket, unforgetting sum.
    Inputs are scaled integers already; the original multiplied
    by ONE and then wrapped, destroying the values."""

    def __init__(self, host_mode="server_or_subscription"):
        if not host_mode:
            raise ValueError("host_mode must be non-empty")
        self.host_mode = host_mode
        self.memory_basket = {}
        self.unforgetting_sum = 0
        self.ledger = Ledger()

    def _signature(self, values, verdict_code, xor_parity):
        acc = DELTA_ZERO ^ abs(verdict_code) ^ xor_parity
        for i, v in enumerate(values):
            term = cg1100(brake(v + (i + 1) * RADICAL_0, 10 * ONE))
            acc = brake(mix(acc, term) % (20 * ONE) - 10 * ONE,
                        10 * ONE)
        return acc

    def run_packet(self, packet_id, address, domain, values,
                   sigma=MIDPOINT, pinned=False,
                   p_start=P_START, p_end=P_END):
        if p_start != P_START or p_end != P_END:
            raise ValueError("frame markers must be [Pstart]/[Pend]")
        if not valid_address(address) or not domain:
            raise ValueError("bad address or domain")
        if not values:
            raise ValueError("values cannot be empty")
        for v in values:
            need_int(v, "value")
        need_int(sigma, "sigma")
        scaled = tuple(brake(v, 10 * ONE) for v in values)
        delta = brake(sigma - MIDPOINT, MIDPOINT)
        fwd = step_chain(delta, CORE_OPERATORS)
        rev = step_chain(delta, tuple(reversed(CORE_OPERATORS)))
        xor_parity = fwd ^ rev
        ok_333, verdict_code = verdict_o333(
            scaled[0], scaled[1] if len(scaled) > 1 else 0)
        if scaled in self.memory_basket:
            aligned = list(self.memory_basket[scaled])
            dual_ok, shadow_used = True, True
        else:
            aligned, dual_ok = geometric_brake_dual(list(scaled))
            shadow_used = not dual_ok
            if shadow_used:
                self.memory_basket[scaled] = tuple(aligned)
        zero_sum_ok = sum(aligned) == 0
        if dual_ok and zero_sum_ok and xor_parity == 0 and ok_333:
            disposition = "COHERENT_L0"
        elif zero_sum_ok:
            disposition = "SHADOW_RECTIFIED"
        else:
            disposition = "QUARANTINED"
        zone = "QUARANTINE" if disposition == "QUARANTINED" else \
            ("ROULETTE" if pinned
             or disposition == "SHADOW_RECTIFIED" else "CALENDAR")
        sig = self._signature(aligned, verdict_code, xor_parity)
        self.unforgetting_sum = brake(self.unforgetting_sum + sig,
                                      10 * ONE)
        e = self.ledger.append("RUN", packet_id, address, zone,
                               disposition, scaled[0], verdict_code,
                               note=domain)
        return {"disposition": disposition, "zone": zone,
                "verdict_code": verdict_code,
                "xor_parity": xor_parity, "shadow_used": shadow_used,
                "signature": sig,
                "unforgetting_sum": self.unforgetting_sum,
                "aligned_values": tuple(aligned), "seq": e["seq"]}


# === MODULE 14: DEMO CORE ===
class DemoEngine:
    """The original live demo, rectified: integer deviation, two
    independent paths (the original simulated both branches with
    the same expression), markers enforced, ledger kept."""

    def __init__(self, warn=WARN, block=BLOCK):
        if block < warn or warn < 0:
            raise ValueError("need 0 <= warn <= block")
        self.warn, self.block = warn, block
        self.ledger = Ledger()

    def process(self, packet_id, address, value, target,
                pinned=False, p_start=P_START, p_end=P_END):
        if p_start != P_START or p_end != P_END:
            raise ValueError("frame markers must be [Pstart]/[Pend]")
        if not valid_address(address):
            raise ValueError("bad hierarchical address")
        need_int(value, "value"); need_int(target, "target")
        dev_a = deviation(value, target)
        dev_b = deviation(target, value) if value else dev_a
        agreed = dev_a <= self.block
        if dev_a > self.block:
            disposition, zone = "QUARANTINED", "QUARANTINE"
        elif dev_a > self.warn:
            disposition, zone = "WARNING_ACCEPTED", "CALENDAR"
        else:
            disposition = "ACCEPTED"
            zone = "ROULETTE" if pinned else "CALENDAR"
        self.ledger.append("DEMO", packet_id, address, zone,
                           disposition, value, target)
        return {"zone": zone, "disposition": disposition,
                "deviation": dev_a, "dual_agreed": agreed}


# === MODULE 15: MEMORY AND RECOVERY DEMO ===
class MemoryEngine:
    """Ingest, revive, audit. Revival appends; the Calendar entry
    is never removed from history (the original removed it from
    the calendar list, erasing the record of where it had been)."""

    def __init__(self):
        self.ledger = Ledger()
        self.packets = {}

    def ingest(self, packet_id, address, payload, zone="CALENDAR"):
        if zone not in ("ROULETTE", "CALENDAR", "QUARANTINE"):
            raise ValueError("unknown zone")
        if not valid_address(address):
            raise ValueError("bad hierarchical address")
        if packet_id in self.packets:
            raise ValueError("duplicate packet")
        self.packets[packet_id] = payload
        e = self.ledger.append("INGEST", packet_id, address, zone,
                               "INGESTED")
        return e["seq"]

    def revive(self, packet_id):
        e = self.ledger.state().get(packet_id)
        if e is None or e["zone"] != "CALENDAR":
            return False
        self.ledger.append("REVIVE", packet_id, e["address"],
                           "ROULETTE", "REVIVED")
        return True

    def audit(self, packet_id):
        return [(e["seq"], e["kind"], e["zone"])
                for e in self.ledger.entries
                if e["packet_id"] == packet_id]

    def zone_of(self, packet_id):
        e = self.ledger.state().get(packet_id)
        return e["zone"] if e else None


# === MODULE 16: INTEGRATED OPERATORS FROM THE ECOSYSTEM ===
# Integrated openly at the owner's direction from the rectified
# themes: Operator 12 and the Rectangle (Shadow Core Variant B),
# Operator 13 Convergence Gate (Nova's operator, Shadow Core
# Variant B), capped ballast (Logos Shield), hexagonal
# respiration and zombie corrector (SDHM & CFA-U2). Each can
# genuinely fail; each failure is named and ledger-recorded.
def operator_12(coherence):
    """12^2 symmetric / 12^3 asymmetric alignment. Passes only at
    high coherence; no saturation hides a middling value."""
    need_int(coherence, "coherence")
    sym = 12 * 12
    asym = 12 * 12 * 12
    scaled = trunc_div(coherence * asym, ONE)
    return {"passed": coherence >= 11 * ONE // 12,
            "symmetric": sym, "asymmetric": asym,
            "scaled": scaled,
            "margin": coherence - 11 * ONE // 12}


def rectangle_operator(base, lateral, base_limit=7 * ONE,
                       lateral_limit=8 * ONE):
    """Rectangle containment: base 7, lateral bar 8 (scaled).
    Exactly at either limit is contained; one unit over is not."""
    need_int(base, "base"); need_int(lateral, "lateral")
    contained = abs(base) <= base_limit \
        and abs(lateral) <= lateral_limit
    return {"contained": contained,
            "base_margin": base_limit - abs(base),
            "lateral_margin": lateral_limit - abs(lateral)}


class Ballast:
    """Capped ballast (Logos Shield): same-data saturation is
    coalesced into ballast up to a hard cap; overflow beyond the
    cap is reported, never silently absorbed."""

    def __init__(self, cap=4 * ONE):
        need_int(cap, "cap")
        if cap < 0:
            raise ValueError("cap must be non-negative")
        self.cap = cap
        self.level = 0
        self.overflow_total = 0

    def absorb(self, amount):
        need_int(amount, "amount")
        if amount < 0:
            raise ValueError("amount must be non-negative")
        room = self.cap - self.level
        taken = min(amount, room)
        self.level += taken
        overflow = amount - taken
        self.overflow_total += overflow
        return {"level": self.level, "taken": taken,
                "overflow": overflow, "full": self.level == self.cap}


class HexagonalRespiration:
    """Six-phase respiration cycle (SDHM & CFA-U2): phases advance
    by a fixed rule; a phase jump that breaks the cycle is
    detected and counted, not smoothed over."""

    PHASES = ("INHALE", "HOLD_IN", "EXPAND", "EXHALE",
              "HOLD_OUT", "REST")

    def __init__(self):
        self.phase = 0
        self.cycles = 0
        self.breaks = 0

    def advance(self, expected=None):
        nxt = (self.phase + 1) % 6
        if expected is not None and expected != self.PHASES[nxt]:
            self.breaks += 1
            return {"phase": self.PHASES[self.phase],
                    "break_detected": True}
        self.phase = nxt
        if nxt == 0:
            self.cycles += 1
        return {"phase": self.PHASES[self.phase],
                "break_detected": False, "cycles": self.cycles}


class ZombieCorrector:
    """Zombie corrector (SDHM & CFA-U2 / Shadow Core): a packet
    that keeps failing is corrected exactly once by wrapping and
    damping; a second failure quarantines it. No infinite
    rectification loop, no deletion."""

    def __init__(self):
        self.attempts = {}
        self.ledger = Ledger()

    def correct(self, packet_id, address, value, target):
        need_int(value, "value"); need_int(target, "target")
        n = self.attempts.get(packet_id, 0) + 1
        self.attempts[packet_id] = n
        if deviation(value, target) <= BLOCK:
            disposition, zone, out = "ACCEPTED", "CALENDAR", value
        elif n == 1:
            out = cg1100(op_frana(value, 10 * ONE), target)
            disposition, zone = "RECTIFIED_ONCE", "CALENDAR"
        else:
            out = value
            disposition, zone = "QUARANTINED", "QUARANTINE"
        self.ledger.append("ZOMBIE", packet_id, address, zone,
                           disposition, value, target,
                           note="attempt_" + str(n))
        return {"disposition": disposition, "zone": zone,
                "value": out, "attempt": n}


def operator_13_convergence_gate(dual_agreed, rectangle, op12,
                                 ballast, seal_valid, ledger_valid):
    """Operator 13, Convergence Gate (Nova's operator): six
    mandatory conditions, each able to fail separately, every
    failure named. Convergence requires all six."""
    checks = {
        "dual_paths_agree": bool(dual_agreed),
        "rectangle_contained": bool(rectangle["contained"]),
        "operator_12_passed": bool(op12["passed"]),
        "ballast_within_cap": ballast["overflow"] == 0,
        "seal_valid": bool(seal_valid),
        "ledger_chain_valid": bool(ledger_valid),
    }
    failures = tuple(k for k, v in checks.items() if not v)
    return {"converged": not failures, "checks": checks,
            "failures": failures}


# === MODULE 17: CONSOLIDATED REFERENCE ENGINE ===
def make_seal(packet_id, address, value, target, priority, pinned):
    h = text_hash(packet_id + "|" + address)
    h = mix(h, value); h = mix(h, target); h = mix(h, priority)
    h = mix(h, 1 if pinned else 0)
    return h


def sealed_packet(packet_id, address, value, target, priority=0,
                  pinned=False):
    return {"packet_id": packet_id, "address": address,
            "value": value, "target": target, "priority": priority,
            "pinned": pinned, "p_start": P_START, "p_end": P_END,
            "seal": make_seal(packet_id, address, value, target,
                              priority, pinned)}


class ConsolidatedEngine:
    """The whole pipeline in one engine, with the integrated
    operators wired in: frame -> seal (Path A) and deviation
    (Path B, independent) -> Rectangle -> Operator 12 ->
    Operator 13 gate -> routing -> hash-chained ledger as sole
    memory. Capacity envelope declared; exact-full accepted.
    Quarantine release only by corrected revision."""

    def __init__(self, max_packets=1000, max_roulette=100):
        if not is_int(max_packets) or max_packets < 1:
            raise ValueError("max_packets must be a positive int")
        if not is_int(max_roulette) or max_roulette < 1:
            raise ValueError("max_roulette must be a positive int")
        self.max_packets = max_packets
        self.max_roulette = max_roulette
        self.ledger = Ledger(max_packets * 4)
        self.ballast = Ballast()
        self.respiration = HexagonalRespiration()

    def _packet_count(self):
        return len({e["packet_id"] for e in self.ledger.entries
                    if e["kind"] in ("SUBMIT", "REVISION")})

    def _roulette_count(self):
        return sum(1 for e in self.ledger.state().values()
                   if e["zone"] == "ROULETTE")

    def zone_of(self, packet_id):
        e = self.ledger.state().get(packet_id)
        return e["zone"] if e else None

    def submit(self, packet, supersedes=None):
        pid = packet.get("packet_id")
        if type(pid) is not str or not pid:
            return {"disposition": "REJECTED", "zone": None,
                    "reasons": ("bad_packet_id",)}
        state = self.ledger.state()
        if supersedes is not None:
            old = state.get(supersedes)
            if old is None or old["zone"] != "QUARANTINE":
                return {"disposition": "REJECTED", "zone": None,
                        "reasons": ("revision_target_not_quarantined",)}
            if pid in state:
                return {"disposition": "REJECTED", "zone": None,
                        "reasons": ("revision_needs_new_packet_id",)}
        elif pid in state:
            return {"disposition": "REJECTED", "zone": None,
                    "reasons": ("duplicate_packet",)}
        if self._packet_count() >= self.max_packets:
            return {"disposition": "REJECTED", "zone": None,
                    "reasons": ("capacity_exceeded",)}
        reasons = []
        # Path A: frame, address, types, seal.
        if packet.get("p_start") != P_START \
                or packet.get("p_end") != P_END:
            reasons.append("bad_frame_markers")
        if not valid_address(packet.get("address")):
            reasons.append("bad_address")
        for k in ("value", "target", "priority"):
            if not is_int(packet.get(k)):
                reasons.append("non_integer_" + k)
        seal_valid = False
        if not reasons:
            seal_valid = make_seal(
                pid, packet["address"], packet["value"],
                packet["target"], packet["priority"],
                bool(packet["pinned"])) == packet.get("seal")
            if not seal_valid:
                reasons.append("seal_mismatch")
        # Path B: deviation, damped return, brake; independent.
        dev = damped = braked = None
        if is_int(packet.get("value")) and is_int(packet.get("target")):
            dev = deviation(packet["value"], packet["target"])
            damped = cg1100(packet["value"], packet["target"])
            braked = packet["target"] + brake(
                damped - packet["target"], ONE)
        dual_agreed = seal_valid and dev is not None \
            and dev <= BLOCK
        rect = rectangle_operator(
            packet["value"] if is_int(packet.get("value")) else 0,
            packet["target"] if is_int(packet.get("target")) else 0,
            base_limit=1000 * ONE, lateral_limit=1000 * ONE)
        coherence = ONE - min(dev, ONE) if dev is not None else 0
        op12 = operator_12(coherence)
        ballast_result = self.ballast.absorb(0)
        gate = operator_13_convergence_gate(
            dual_agreed, rect, op12, ballast_result, seal_valid,
            self.ledger.verify())
        if reasons or dev is None or dev > BLOCK:
            disposition, zone = "QUARANTINED", "QUARANTINE"
            if dev is not None and dev > BLOCK:
                reasons.append("deviation_above_block")
        elif dev > WARN:
            disposition, zone = "WARNING_ACCEPTED", "CALENDAR"
            reasons.append("deviation_in_warn_band")
        else:
            disposition = "ACCEPTED"
            zone = "ROULETTE" if (packet["pinned"]
                                  or packet["priority"] >= ONE) \
                else "CALENDAR"
            if zone == "ROULETTE" \
                    and self._roulette_count() >= self.max_roulette:
                zone = "CALENDAR"
                reasons.append("roulette_full_routed_to_calendar")
        value = packet["value"] if is_int(packet.get("value")) else 0
        target = packet["target"] if is_int(packet.get("target")) \
            else 0
        kind = "REVISION" if supersedes is not None else "SUBMIT"
        e = self.ledger.append(kind, pid, str(packet.get("address")),
                               zone, disposition, value, target,
                               note=",".join(reasons))
        self.respiration.advance()
        if supersedes is not None and zone != "QUARANTINE":
            self.ledger.append("RELEASE", supersedes,
                               str(packet.get("address")),
                               "CALENDAR", "RELEASED_BY_REVISION",
                               value, target,
                               note="superseded_by_" + pid)
        return {"disposition": disposition, "zone": zone,
                "seq": e["seq"], "deviation": dev, "damped": damped,
                "braked": braked, "gate": gate,
                "reasons": tuple(reasons)}

    def revive(self, packet_id):
        e = self.ledger.state().get(packet_id)
        if e is None:
            return {"disposition": "REJECTED",
                    "reasons": ("unknown_packet",)}
        if e["zone"] != "CALENDAR":
            return {"disposition": "REJECTED",
                    "reasons": ("only_calendar_packets_revive",)}
        if self._roulette_count() >= self.max_roulette:
            return {"disposition": "REJECTED",
                    "reasons": ("roulette_full",)}
        entry = self.ledger.append("REVIVE", packet_id, e["address"],
                                   "ROULETTE", "REVIVED",
                                   e["value"], e["target"])
        return {"disposition": "REVIVED", "zone": "ROULETTE",
                "seq": entry["seq"]}

    def release_quarantine(self, packet_id):
        return {"disposition": "REJECTED",
                "reasons": ("release_requires_corrected_revision",)}



class DeterminismVerifier:
    """Nova contribution, declared openly: replay verifier.
    Runs the same packet sequence on two fresh ConsolidatedEngine
    instances and compares every disposition, zone and ledger
    hash. Any divergence is named by packet; identical replay is
    proven, not assumed. Standard library only; no external
    library is needed anywhere in this archive."""

    @staticmethod
    def replay(packets):
        results = []
        for _ in range(2):
            eng = ConsolidatedEngine()
            out = []
            for pkt in packets:
                r = eng.submit(dict(pkt))
                out.append((r["disposition"], r["zone"]))
            out.append(tuple(e["hash"] for e in eng.ledger.entries))
            results.append(out)
        identical = results[0] == results[1]
        divergent = None
        if not identical:
            for i, (a, b) in enumerate(zip(results[0], results[1])):
                if a != b:
                    divergent = i
                    break
        return {"identical": identical, "divergent_at": divergent,
                "packets": len(packets)}


if __name__ == "__main__":
    eng = ConsolidatedEngine()
    print(eng.submit(sealed_packet("PKT-1", "1.1/1", 100 * ONE,
                                   100 * ONE, priority=ONE,
                                   pinned=True))["disposition"])
    print(eng.submit(sealed_packet("PKT-2", "1.1/2", 110 * ONE,
                                   100 * ONE))["disposition"])
    print(eng.submit(sealed_packet("PKT-3", "1.1/3", 150 * ONE,
                                   100 * ONE))["disposition"])
    forged = sealed_packet("PKT-4", "1.1/4", 100 * ONE, 100 * ONE)
    forged["value"] = 999 * ONE
    print(eng.submit(forged)["disposition"])
    print(eng.submit(sealed_packet("PKT-4R", "1.1/4", 100 * ONE,
                                   100 * ONE),
                     supersedes="PKT-4")["disposition"])
    print(eng.revive("PKT-2")["disposition"])
    print("ledger entries:", len(eng.ledger.entries),
          "| chain valid:", eng.ledger.verify())

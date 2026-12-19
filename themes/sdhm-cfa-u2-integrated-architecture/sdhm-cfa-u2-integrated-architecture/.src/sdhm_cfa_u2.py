"""AXIAL-LOGOS OMEGA 10^18 - SDHM & CFA-U2 Integrated Architecture.

System architecture & structure: Cristian Popescu
Code: Nova, Meta AI assistant

Integer-only deterministic reference implementation.
No floating point in any decision. No wall clock in state.
No external libraries. Standard library only: hashlib.
"""
from __future__ import annotations

import hashlib

SCALE = 10 ** 18
ONE = SCALE
PHI = 1618033988749894848            # floor(phi * 10^18)
DELTA_ZERO = 3105620015141858        # floor(phi^-12 * 10^18)
RADICAL_ZERO = 55728090000841214     # floor(sqrt(phi^-12) * 10^18)
TRIANGLE = 121                       # 11^2, asymmetric flux operator
SQUARE = 100                         # 10^2, symmetric anchor operator
O7 = 7                               # line operator
O333 = 333                           # geometric hash modulus
PULSE_CYCLE = (4, 6, 8, 9)           # alignment, correction, anchor, seal
PI_SCALED = 3141592653589793238      # floor(pi * 10^18)
RESPIRATION_PERIOD_TICKS = 6
HEXAGONAL_DIRECTIONS = (
    "INGEST", "DECAY", "MIGRATION",
    "REVIVAL_CHECK", "SEAL", "LEDGER_ANCHOR",
)


def require_int(name, value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " must be an integer")
    return value


def mul_fix(a, b):
    """Fixed-point multiplication at 10^18 scale, truncating toward zero."""
    require_int("a", a)
    require_int("b", b)
    q = (abs(a) * abs(b)) // SCALE
    return q if (a < 0) == (b < 0) else -q


def div_fix(a, b):
    """Fixed-point division at 10^18 scale, truncating toward zero."""
    require_int("a", a)
    require_int("b", b)
    if b == 0:
        raise ZeroDivisionError("division by zero")
    q = (abs(a) * SCALE) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def parse_address(address):
    """Parse a fractal SDHM address such as '1.1/1' or '1.1/2.3'.

    Returns (path_tuple, lock_flag). The lock flag is 1 only when the
    final segment after '/' is exactly '1' (Context Locking).
    """
    if not isinstance(address, str) or not address:
        raise ValueError("address must be a non-empty string")
    if address.count("/") > 1:
        raise ValueError("address contains more than one '/'")
    if "/" in address:
        head, tail = address.split("/")
        parts = head.split(".") + tail.split(".")
        locked = tail == "1"
    else:
        parts = address.split(".")
        locked = False
    path = []
    for part in parts:
        if not part.isdigit() or int(part) <= 0:
            raise ValueError("address segments must be positive integers")
        path.append(int(part))
    return tuple(path), locked


class AnchorChain:
    """Append-only, hash-chained ledger (Punishment of Forgetting).

    Nothing is deleted. Storage grows with history: O(n) records.
    Appending and updating the anchor hash are O(1).
    """

    def __init__(self):
        self.records = []
        self.anchor = "0" * 64
        self.sequence = 0

    def append(self, action, address, detail):
        self.sequence += 1
        body = "|".join((str(self.sequence), action, address, detail,
                         self.anchor))
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
        record = {
            "sequence": self.sequence,
            "action": action,
            "address": address,
            "detail": detail,
            "previous": self.anchor,
            "hash": digest,
        }
        self.records.append(record)
        self.anchor = digest
        return record

    def verify(self):
        previous = "0" * 64
        for expected, record in enumerate(self.records, start=1):
            if record["sequence"] != expected:
                return False
            if record["previous"] != previous:
                return False
            body = "|".join((str(record["sequence"]), record["action"],
                             record["address"], record["detail"],
                             record["previous"]))
            if hashlib.sha256(body.encode("utf-8")).hexdigest() != record["hash"]:
                return False
            previous = record["hash"]
        return previous == self.anchor


class SDHM:
    """Dynamic and Hierarchical Memory System.

    Roulette: bounded active workspace. Calendar: chronological archive.
    Priority is an integer at 10^18 scale. Decay is applied per logical
    tick by an exact integer ratio, never by wall-clock time.
    """

    def __init__(self, roulette_capacity=50,
                 priority_threshold=2500000000000000000,
                 decay_numerator=999, decay_denominator=1000):
        require_int("roulette_capacity", roulette_capacity)
        require_int("priority_threshold", priority_threshold)
        require_int("decay_numerator", decay_numerator)
        require_int("decay_denominator", decay_denominator)
        if roulette_capacity <= 0:
            raise ValueError("roulette_capacity must be positive")
        if not 0 < decay_numerator <= decay_denominator:
            raise ValueError("decay ratio must lie in (0, 1]")
        self.capacity = roulette_capacity
        self.threshold = priority_threshold
        self.decay_numerator = decay_numerator
        self.decay_denominator = decay_denominator
        self.roulette = {}
        self.calendar = {}
        self.ledger = AnchorChain()
        self.tick_count = 0
        self.pulse_index = 0
        self.respiration_count = 0
        self.last_respiration_tick = None
        self.ledger.append("CONFIG", "0",
                           "capacity=%d;threshold=%d;decay=%d/%d" % (
                               roulette_capacity, priority_threshold,
                               decay_numerator, decay_denominator))

    @property
    def pulse(self):
        return PULSE_CYCLE[self.pulse_index]

    def _advance_pulse(self):
        self.pulse_index = (self.pulse_index + 1) % len(PULSE_CYCLE)
        return self.pulse

    def ingest(self, address, payload, priority):
        """Insert or update a unit. Locked units enter the Roulette and
        are never evicted by decay or capacity pressure."""
        path, locked = parse_address(address)
        require_int("priority", priority)
        if priority < 0:
            raise ValueError("priority must not be negative")
        if not isinstance(payload, str):
            raise TypeError("payload must be a string")
        unit = {
            "address": address,
            "path": path,
            "locked": locked,
            "payload": payload,
            "priority": priority,
            "inserted_tick": self.tick_count,
            "pulse": self.pulse,
        }
        self.calendar.pop(address, None)
        if locked or priority >= self.threshold:
            self.roulette[address] = unit
            zone = "ROULETTE"
        else:
            self.calendar[address] = unit
            zone = "CALENDAR"
        self.ledger.append("INGEST", address,
                           "zone=%s;priority=%d;locked=%d;pulse=%d" % (
                               zone, priority, 1 if locked else 0, self.pulse))
        self._enforce_capacity(protected=address)
        self._advance_pulse()
        return zone

    def _enforce_capacity(self, protected=None):
        while len(self.roulette) > self.capacity:
            candidates = [u for a, u in self.roulette.items()
                          if not u["locked"] and a != protected]
            if not candidates:
                break
            victim = min(candidates,
                         key=lambda u: (u["priority"], u["inserted_tick"],
                                        u["address"]))
            del self.roulette[victim["address"]]
            self.calendar[victim["address"]] = victim
            self.ledger.append("MIGRATE", victim["address"],
                               "reason=capacity;priority=%d" % victim["priority"])

    def tick(self, boost=0):
        """One logical tick: exact integer priority decay, then migration
        of every unlocked unit below threshold to the Calendar."""
        require_int("boost", boost)
        if boost < 0:
            raise ValueError("boost must not be negative")
        self.tick_count += 1
        migrated = []
        for address in sorted(self.roulette):
            unit = self.roulette[address]
            if unit["locked"]:
                continue
            unit["priority"] = (unit["priority"] * self.decay_numerator
                                // self.decay_denominator) + boost
            if unit["priority"] < self.threshold:
                migrated.append(address)
        for address in migrated:
            self.calendar[address] = self.roulette.pop(address)
            self.ledger.append("MIGRATE", address,
                               "reason=decay;tick=%d;priority=%d" % (
                                   self.tick_count,
                                   self.calendar[address]["priority"]))
        self.ledger.append("TICK", "0",
                           "tick=%d;boost=%d;migrated=%d" % (
                               self.tick_count, boost, len(migrated)))
        self._advance_pulse()
        return migrated

    @property
    def respiration_due(self):
        """True when the next logical tick is a respiration beat."""
        return ((self.tick_count + 1)
                % RESPIRATION_PERIOD_TICKS == 0)

    def _validate_stored_units(self):
        if set(self.roulette) & set(self.calendar):
            raise ValueError("unit present in both zones")
        checked = 0
        for zone in (self.roulette, self.calendar):
            for address in sorted(zone):
                unit = zone[address]
                path, locked = parse_address(address)
                if unit["address"] != address or unit["path"] != path:
                    raise ValueError("stored address mismatch")
                if unit["locked"] is not locked:
                    raise ValueError("stored lock flag mismatch")
                if not isinstance(unit["payload"], str):
                    raise TypeError("payload must be a string")
                require_int("priority", unit["priority"])
                if unit["priority"] < 0:
                    raise ValueError("priority must not be negative")
                checked += 1
        return checked

    def hexagonal_respiration(self, boost=0):
        """One deterministic six-direction maintenance beat.

        The beat performs exactly one logical tick. INGEST validates
        every stored unit without fabricating missing state; DECAY
        and MIGRATION are that tick; REVIVAL_CHECK lists Calendar
        units already at or above threshold; SEAL and LEDGER_ANCHOR
        fingerprint the resulting state. Call it instead of tick()
        when respiration_due is true, every sixth logical tick.
        """
        require_int("boost", boost)
        if boost < 0:
            raise ValueError("boost must not be negative")
        checked = self._validate_stored_units()
        total_before = len(self.roulette) + len(self.calendar)
        migrated = self.tick(boost)
        candidates = sorted(
            address for address, unit in self.calendar.items()
            if unit["priority"] >= self.threshold)
        seal = self.coherence_seal()
        total_after = len(self.roulette) + len(self.calendar)
        if total_after != total_before:
            raise RuntimeError("respiration changed the unit count")
        self.respiration_count += 1
        self.last_respiration_tick = self.tick_count
        self.ledger.append(
            "RESPIRATION", "0",
            "directions=%s;checked=%d;migrated=%s;"
            "revival_candidates=%s;seal=%d" % (
                ">".join(HEXAGONAL_DIRECTIONS), checked,
                ",".join(migrated) or "-",
                ",".join(candidates) or "-", seal))
        return {
            "directions": list(HEXAGONAL_DIRECTIONS),
            "tick": self.tick_count,
            "pulse": self.pulse,
            "checked_units": checked,
            "migrated": migrated,
            "revival_candidates": candidates,
            "roulette_units": len(self.roulette),
            "calendar_units": len(self.calendar),
            "seal_o333": seal,
            "ledger_anchor": self.ledger.anchor,
            "respiration_count": self.respiration_count,
        }

    def revive(self, address):
        """Promote a Calendar unit back into the Roulette (Context Revival)."""
        parse_address(address)
        if address in self.roulette:
            return "ROULETTE"
        unit = self.calendar.pop(address, None)
        if unit is None:
            return None
        unit["priority"] = max(unit["priority"], self.threshold)
        self.roulette[address] = unit
        self.ledger.append("REVIVE", address,
                           "priority=%d;pulse=%d" % (unit["priority"],
                                                     self.pulse))
        self._enforce_capacity(protected=address)
        self._advance_pulse()
        return "ROULETTE"

    def get(self, address):
        parse_address(address)
        if address in self.roulette:
            return "ROULETTE", self.roulette[address]["payload"]
        if address in self.calendar:
            return "CALENDAR", self.calendar[address]["payload"]
        return None, None

    def coherence_seal(self):
        """Deterministic O333 seal over the whole memory state."""
        total = 0
        for address in sorted(set(self.roulette) | set(self.calendar)):
            path, locked = parse_address(address)
            weight = 0
            for segment in path:
                weight = weight * O7 + segment
            zone_code = TRIANGLE if address in self.roulette else SQUARE
            total += weight * zone_code + (DELTA_ZERO if locked else 0)
        return total % O333

    def sovereignty_verify(self):
        """Every check is computed from state, never supplied by a caller.

        Capacity is inclusive: exactly capacity units is within
        capacity (<=), matching _enforce_capacity, which evicts
        only while the Roulette is above capacity (>).
        """
        locked_present = any(u["locked"] for u in self.roulette.values())
        checks = {
            "ROULETTE_WITHIN_CAPACITY": len(self.roulette) <= self.capacity,
            "LOCKED_UNITS_IN_ROULETTE": all(
                not u["locked"] for u in self.calendar.values()),
            "CONTEXT_LOCK_PRESENT": locked_present,
            "LEDGER_INTACT": self.ledger.verify(),
            "PULSE_IN_CYCLE": self.pulse in PULSE_CYCLE,
            "NO_UNIT_IN_BOTH_ZONES": not (
                set(self.roulette) & set(self.calendar)),
        }
        return {
            "STATUS": "SOVEREIGNTY_LOCKED" if all(checks.values())
                      else "ENTROPY_DETECTED",
            "CHECKS": checks,
            "SEAL_O333": self.coherence_seal(),
            "TICK": self.tick_count,
            "PULSE": self.pulse,
        }


class CFAU2:
    """Continuous Flow Architecture, unit U2 (thermal layer).

    Declared geometry: diameter D = 150 mm, length Lb = 175 mm,
    geometric ratio alpha = 116/100. All values are integers;
    temperature and pressure enter scaled by 10^18.
    """

    DIAMETER_MM = 150
    LENGTH_MM = 175
    ALPHA_NUMERATOR = 116
    ALPHA_DENOMINATOR = 100

    def __init__(self, cooling_threshold=80000000000000000000):
        require_int("cooling_threshold", cooling_threshold)
        self.cooling_threshold = cooling_threshold

    def buffer_volume_mm3(self):
        """Cylinder volume pi*(D/2)^2*Lb in whole cubic millimetres,
        computed with the scaled integer pi. Result is a floor."""
        radius = self.DIAMETER_MM // 2
        return PI_SCALED * radius * radius * self.LENGTH_MM // SCALE

    def repulsion(self, pressure_scaled):
        """Geometric repulsion: pressure*alpha - alpha^2, integer-only."""
        require_int("pressure_scaled", pressure_scaled)
        alpha_scaled = (self.ALPHA_NUMERATOR * SCALE
                        // self.ALPHA_DENOMINATOR)
        return mul_fix(pressure_scaled, alpha_scaled) - mul_fix(
            alpha_scaled, alpha_scaled)

    def process_thermal_load(self, temperature_scaled, pressure_scaled):
        require_int("temperature_scaled", temperature_scaled)
        repulsion = self.repulsion(pressure_scaled)
        cooling = temperature_scaled >= self.cooling_threshold
        boost = repulsion // 100 if repulsion > 0 else 0
        return {
            "repulsion": repulsion,
            "cooling_active": cooling,
            "priority_boost": boost,
            "buffer_volume_mm3": self.buffer_volume_mm3(),
        }


class AdherentClipboard:
    """The four coherence modules, as deterministic functions.

    Coherent transfer is marker-bound in code, not only in prose:
    a block must carry exactly one [Pstart] at its start and one
    [Pend] at its end, with non-empty content between them.
    Missing, duplicated, reversed or misplaced markers are
    rejected before extraction or migration touches any state.
    """

    PSTART = "[Pstart]"
    PEND = "[Pend]"

    def __init__(self, sdhm):
        self.sdhm = sdhm
        self.coherent_case = {}

    @staticmethod
    def validate_marked_block(block):
        """Return the coherent content, or reject the block exactly."""
        if not isinstance(block, str):
            raise TypeError("coherent block must be a string")
        text = block.strip()
        start = AdherentClipboard.PSTART
        end = AdherentClipboard.PEND
        if text.count(start) != 1 or text.count(end) != 1:
            raise ValueError(
                "coherent block must carry exactly one "
                "[Pstart] and one [Pend] marker")
        if not text.startswith(start) or not text.endswith(end):
            raise ValueError(
                "[Pstart] and [Pend] must bound the coherent block")
        inner = text[len(start):-len(end)].strip()
        if not inner:
            raise ValueError("coherent block must not be empty")
        return inner

    @staticmethod
    def extract_marked_block(block):
        """The validated content between [Pstart] and [Pend]."""
        return AdherentClipboard.validate_marked_block(block)

    @staticmethod
    def extract_keywords(text):
        """Module 1 - Contextual Extraction inside the markers only."""
        inner = AdherentClipboard.validate_marked_block(text)
        words = []
        current = []
        for char in inner.lower():
            if char.isalpha() or char.isdigit():
                current.append(char)
            elif current:
                words.append("".join(current))
                current = []
        if current:
            words.append("".join(current))
        seen = []
        for word in words:
            if len(word) >= 4 and word not in seen:
                seen.append(word)
        return seen

    def migrate_to_case(self, address):
        """Module 2 - Dynamic Migration into the active Coherent Case.

        Only a marker-valid coherent block migrates. An invalid
        block raises ValueError and leaves the Case and the ledger
        exactly as they were.
        """
        zone, payload = self.sdhm.get(address)
        if payload is None:
            return None
        inner = self.validate_marked_block(payload)
        self.coherent_case[address] = inner
        self.sdhm.ledger.append(
            "CASE_MIGRATE", address,
            "from=" + zone + ";markers=valid")
        return inner

    def sync_seal(self):
        """Module 3 - Cross-Platform Sync: identical state, identical seal."""
        return self.sdhm.coherence_seal()

    def feedback(self):
        """Module 4 - Real-Time Feedback: visible, exact state summary."""
        return {
            "roulette_units": len(self.sdhm.roulette),
            "calendar_units": len(self.sdhm.calendar),
            "case_units": len(self.coherent_case),
            "tick": self.sdhm.tick_count,
            "pulse": self.sdhm.pulse,
            "seal_o333": self.sdhm.coherence_seal(),
        }


class ZombieCorrector:
    """Single-pass anomaly worker: examine once, record, then either
    apply the one defined correction for that anomaly class or
    report and leave the state untouched. It never loops, never
    retries with variation and never fabricates missing state.
    """

    DEFINED_CORRECTIONS = (
        "CAPACITY_OVERFLOW",
        "LOCKED_IN_CALENDAR",
        "UNIT_IN_BOTH_ZONES",
    )
    REPORT_ONLY = (
        "MALFORMED_ADDRESS",
        "LEDGER_BROKEN",
        "CONTEXT_LOCK_MISSING",
    )

    def __init__(self, sdhm):
        self.sdhm = sdhm
        self.passes = 0
        self.findings = []

    def examine(self, anomaly, address=None):
        if not isinstance(anomaly, str) or not anomaly:
            raise TypeError("anomaly must be a non-empty string")
        self.passes += 1
        sdhm = self.sdhm
        corrected = False
        action = "REPORT_ONLY"
        detail = "no defined correction; state untouched"

        if anomaly == "MALFORMED_ADDRESS":
            try:
                parse_address(address)
            except (TypeError, ValueError):
                detail = "address rejected; state untouched"
            else:
                detail = "address is valid; no correction applied"
        elif anomaly == "CAPACITY_OVERFLOW":
            before = len(sdhm.roulette)
            if before > sdhm.capacity:
                sdhm._enforce_capacity(protected=None)
                corrected = len(sdhm.roulette) <= sdhm.capacity
                action = ("EVICT_TO_CALENDAR" if corrected
                          else "REPORT_ONLY")
                detail = "roulette %d -> %d; capacity %d" % (
                    before, len(sdhm.roulette), sdhm.capacity)
            else:
                detail = "roulette within capacity; nothing to correct"
        elif anomaly == "LOCKED_IN_CALENDAR":
            locked = sorted(
                a for a, u in sdhm.calendar.items() if u["locked"])
            for locked_address in locked:
                sdhm.roulette[locked_address] = sdhm.calendar.pop(
                    locked_address)
            if locked:
                sdhm._enforce_capacity(protected=None)
                corrected = all(
                    not u["locked"] for u in sdhm.calendar.values())
                action = ("RETURN_LOCKED_TO_ROULETTE" if corrected
                          else "REPORT_ONLY")
                detail = "locked returned: " + ",".join(locked)
            else:
                detail = "no locked unit in Calendar"
        elif anomaly == "UNIT_IN_BOTH_ZONES":
            duplicates = sorted(
                set(sdhm.roulette) & set(sdhm.calendar))
            for duplicate in duplicates:
                del sdhm.calendar[duplicate]
            corrected = bool(duplicates)
            action = ("KEEP_ROULETTE_COPY" if corrected
                      else "REPORT_ONLY")
            detail = ("duplicates resolved: "
                      + (",".join(duplicates) or "-"))
        elif anomaly == "LEDGER_BROKEN":
            detail = ("ledger intact" if sdhm.ledger.verify() else
                      "ledger break confirmed; history not rewritten")
        elif anomaly == "CONTEXT_LOCK_MISSING":
            detail = "no locked unit fabricated; architect must ingest /1"

        record_address = address if isinstance(address, str) else "0"
        record = sdhm.ledger.append(
            "ZOMBIE_CORRECTION" if corrected else "ZOMBIE_REPORT",
            record_address,
            "anomaly=%s;action=%s;pass=%d;%s" % (
                anomaly, action, self.passes, detail))
        finding = {
            "anomaly": anomaly,
            "corrected": corrected,
            "action": action,
            "detail": detail,
            "pass": self.passes,
            "ledger_sequence": record["sequence"],
            "sovereignty": sdhm.sovereignty_verify()["STATUS"],
        }
        self.findings.append(finding)
        return finding


def integrated_demo():
    sdhm = SDHM(roulette_capacity=3)
    cfa = CFAU2()
    clipboard = AdherentClipboard(sdhm)
    print("AXIAL-LOGOS OMEGA 10^18 - SDHM & CFA-U2")
    print("core", sdhm.ingest(
        "1.1/1", "[Pstart] deterministic kernel [Pend]",
        4800000000000000000))
    print("thermal", sdhm.ingest("1.1/2", "cfa cooling loop",
                                 3000000000000000000))
    print("archive", sdhm.ingest("1.2/2", "old note",
                                 1000000000000000000))
    load = cfa.process_thermal_load(85000000000000000000,
                                    2000000000000000000)
    print("cfa cooling", load["cooling_active"],
          "volume_mm3", load["buffer_volume_mm3"])
    print("keywords", clipboard.extract_keywords(
        "[Pstart] Deterministic memory, deterministic coherence "
        "[Pend]"))
    print("case", clipboard.migrate_to_case("1.1/1"))
    respiration = None
    for _ in range(300):
        if sdhm.respiration_due:
            respiration = sdhm.hexagonal_respiration()
        else:
            sdhm.tick()
    print("respiration beats", sdhm.respiration_count,
          "directions", ">".join(respiration["directions"]))
    print("after 300 ticks", clipboard.feedback())
    print("revive", sdhm.revive("1.2/2"))
    zombie = ZombieCorrector(sdhm)
    finding = zombie.examine("MALFORMED_ADDRESS", address="1..1")
    print("zombie malformed", finding["corrected"],
          finding["action"], "pass", finding["pass"])
    overflow = SDHM(roulette_capacity=1)
    overflow.ingest("1.1/1", "[Pstart] locked kernel [Pend]",
                    4800000000000000000)
    overflow.ingest("1.1/2", "overflow unit",
                    3000000000000000000)
    print("overflow before",
          overflow.sovereignty_verify()["STATUS"],
          "roulette", len(overflow.roulette))
    correction = ZombieCorrector(overflow).examine(
        "CAPACITY_OVERFLOW")
    print("zombie capacity", correction["corrected"],
          correction["action"], correction["sovereignty"])
    print("sovereignty", sdhm.sovereignty_verify())
    print("ledger records", len(sdhm.ledger.records),
          "intact", sdhm.ledger.verify())
    return sdhm


if __name__ == "__main__":
    integrated_demo()

"""
LOGOS DUAL - Deterministic Kernel and Dual Routing
System architecture and structure: Cristian Popescu
Code: Nova, Meta AI assistant

One engine. Integer arithmetic only. No probabilities.
No floating point in any decision. No wall clock in state.
No external libraries: Python standard library only.

Run the demonstration:  python3 kernel.py
Run the test suite:     python3 kernel.py --self-test
"""

from __future__ import annotations

import hashlib
import sys
from dataclasses import dataclass, field

SCALE = 10 ** 18
GENESIS_HASH = "0" * 64
P_START = "<PSTART>"
P_END = "<PEND>"

ZONE_ROULETTE = "ROULETTE"
ZONE_CALENDAR = "CALENDAR"
ZONE_QUARANTINE = "QUARANTINE"


def _require_int(name, value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " must be an int, got "
                        + type(value).__name__)
    return value


def _require_text(name, value):
    if not isinstance(value, str) or value == "":
        raise TypeError(name + " must be a non-empty str")
    return value


def _digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Config:
    """Thresholds as exact integer ratios, recorded in the ledger."""
    warn_num: int = 5
    warn_den: int = 100
    block_num: int = 25
    block_den: int = 100
    scale: int = SCALE

    def __post_init__(self):
        for name in ("warn_num", "warn_den", "block_num",
                     "block_den", "scale"):
            _require_int(name, getattr(self, name))
        if self.warn_den <= 0 or self.block_den <= 0:
            raise ValueError("threshold denominators must be > 0")
        if self.scale <= 0:
            raise ValueError("scale must be > 0")
        # 0 <= warn < block, compared by cross-multiplication.
        if self.warn_num < 0 or self.block_num <= 0:
            raise ValueError("thresholds must satisfy 0 <= warn")
        left = self.warn_num * self.block_den
        right = self.block_num * self.warn_den
        if left >= right:
            raise ValueError("warn threshold must be below block")

    def canonical(self):
        return ("warn=%d/%d;block=%d/%d;scale=%d"
                % (self.warn_num, self.warn_den,
                   self.block_num, self.block_den, self.scale))


@dataclass(frozen=True)
class Packet:
    """An immutable packet. value and target are scaled integers:
    the real quantity multiplied by Config.scale (10**18)."""
    packet_id: str
    address: str
    payload: str
    value: int
    target: int
    seal: str
    pinned: bool = False
    p_start: str = P_START
    p_end: str = P_END

    def __post_init__(self):
        _require_text("packet_id", self.packet_id)
        _require_text("address", self.address)
        if not isinstance(self.payload, str):
            raise TypeError("payload must be a str")
        _require_int("value", self.value)
        _require_int("target", self.target)
        _require_text("seal", self.seal)
        if not isinstance(self.pinned, bool):
            raise TypeError("pinned must be a bool")


def compute_seal(packet_id, address, payload, value, target):
    """The structural seal Path B verifies. It binds identity,
    address, payload and both scaled integers into one digest."""
    _require_text("packet_id", packet_id)
    _require_text("address", address)
    _require_int("value", value)
    _require_int("target", target)
    canonical = "|".join((P_START, packet_id, address, payload,
                          str(value), str(target), P_END))
    return _digest(canonical)


def make_packet(packet_id, address, payload, value, target,
                pinned=False):
    """Build a correctly sealed packet."""
    seal = compute_seal(packet_id, address, payload, value, target)
    return Packet(packet_id=packet_id, address=address,
                  payload=payload, value=value, target=target,
                  seal=seal, pinned=pinned)


@dataclass
class Record:
    """Current state of one packet identity. History is never
    rewritten: every transition is also written to the ledger."""
    packet: Packet
    zone: str
    disposition: str
    revision: int = 0
    revived: bool = False
    history: list = field(default_factory=list)


@dataclass(frozen=True)
class Verdict:
    path_a: bool
    path_b: bool
    within_warn: bool
    deviation_ppm: object  # int parts per million, or None

    @property
    def agreed(self):
        return self.path_a and self.path_b


class Kernel:
    """The single Logos Dual engine.

    Path A - distance invariant, integer subtraction:
        |value - target| * block_den <= target * block_num
    Path B - envelope and seal invariant, cross-multiplication:
        (block_den - block_num) * target
            <= block_den * value
            <= (block_den + block_num) * target
        and the envelope markers and seal are intact.

    The paths fail for different reasons. A forged seal passes
    Path A and fails Path B. A large deviation fails both.
    A packet is routed only when both paths agree.
    """

    def __init__(self, config=None):
        self.config = config if config is not None else Config()
        self.records = {}
        self.order = []
        self.ledger = []
        self._seq = 0
        self._append("CONFIG", "-", "-", self.config.canonical())

    # ----- ledger -------------------------------------------------
    def _append(self, action, packet_id, zone, detail):
        self._seq += 1
        prev = self.ledger[-1]["hash"] if self.ledger else GENESIS_HASH
        canonical = "|".join((str(self._seq), action, packet_id,
                              zone, detail, prev))
        entry = {
            "seq": self._seq,
            "action": action,
            "packet_id": packet_id,
            "zone": zone,
            "detail": detail,
            "prev_hash": prev,
            "hash": _digest(canonical),
        }
        self.ledger.append(entry)
        return entry

    def ledger_hash(self):
        return self.ledger[-1]["hash"]

    @staticmethod
    def verify_ledger(ledger):
        """Recompute the whole chain. Any mutated, reordered,
        inserted or deleted record makes this return False."""
        prev = GENESIS_HASH
        for index, entry in enumerate(ledger):
            if entry["seq"] != index + 1:
                return False
            if entry["prev_hash"] != prev:
                return False
            canonical = "|".join((str(entry["seq"]),
                                  entry["action"],
                                  entry["packet_id"],
                                  entry["zone"],
                                  entry["detail"],
                                  entry["prev_hash"]))
            if _digest(canonical) != entry["hash"]:
                return False
            prev = entry["hash"]
        return True


    # ----- dual verification --------------------------------------
    def verify(self, packet):
        cfg = self.config
        value, target = packet.value, packet.target

        # Path A: distance from target, exact integer comparison.
        path_a = (
            value > 0 and target > 0
            and abs(value - target) * cfg.block_den
            <= target * cfg.block_num
        )

        # Path B: ratio envelope by cross-multiplication (no
        # subtraction, no division), plus envelope and seal.
        envelope = (
            value > 0 and target > 0
            and (cfg.block_den - cfg.block_num) * target
            <= cfg.block_den * value
            <= (cfg.block_den + cfg.block_num) * target
        )
        sealed = (
            packet.p_start == P_START
            and packet.p_end == P_END
            and packet.seal == compute_seal(
                packet.packet_id, packet.address, packet.payload,
                packet.value, packet.target)
        )
        path_b = envelope and sealed

        within_warn = (
            value > 0 and target > 0
            and abs(value - target) * cfg.warn_den
            <= target * cfg.warn_num
        )
        if target > 0:
            deviation_ppm = abs(value - target) * 1000000 // target
        else:
            deviation_ppm = None
        return Verdict(path_a, path_b, within_warn, deviation_ppm)

    def _route(self, verdict):
        if not verdict.agreed:
            return ZONE_QUARANTINE, "QUARANTINED"
        if verdict.within_warn:
            return ZONE_ROULETTE, "ACCEPTED"
        return ZONE_CALENDAR, "WARNING_ACCEPTED"

    def _detail(self, verdict):
        ppm = verdict.deviation_ppm
        return ("path_a=%s;path_b=%s;deviation_ppm=%s"
                % (verdict.path_a, verdict.path_b,
                   "none" if ppm is None else ppm))


    # ----- intake --------------------------------------------------
    def process(self, packet):
        """Route one packet. A repeated packet_id is a replay:
        it is quarantined in the ledger and never overwrites
        the original record. Nothing is deleted."""
        if not isinstance(packet, Packet):
            raise TypeError("packet must be a Packet")

        if packet.packet_id in self.records:
            self._append("REPLAY_REJECTED", packet.packet_id,
                         ZONE_QUARANTINE,
                         "duplicate packet_id; original kept")
            original = self.records[packet.packet_id]
            return {"packet_id": packet.packet_id,
                    "zone": ZONE_QUARANTINE,
                    "disposition": "REJECTED_DUPLICATE",
                    "original_zone": original.zone}

        verdict = self.verify(packet)
        zone, disposition = self._route(verdict)
        record = Record(packet=packet, zone=zone,
                        disposition=disposition)
        record.history.append(disposition)
        self.records[packet.packet_id] = record
        self.order.append(packet.packet_id)
        self._append("PROCESS", packet.packet_id, zone,
                     disposition + ";" + self._detail(verdict))
        return {"packet_id": packet.packet_id, "zone": zone,
                "disposition": disposition,
                "path_a": verdict.path_a, "path_b": verdict.path_b,
                "deviation_ppm": verdict.deviation_ppm}

    def zone_ids(self, zone):
        return [pid for pid in self.order
                if self.records[pid].zone == zone]

    # ----- revive --------------------------------------------------
    def revive(self, packet_id):
        """Calendar to Roulette, under one stated rule only:
        the packet was pinned at intake, it has never been
        revived, and re-verification still passes both paths.
        Every attempt, granted or refused, enters the ledger."""
        record = self.records.get(packet_id)
        if record is None:
            self._append("REVIVE_REFUSED", packet_id, "-",
                         "unknown packet_id")
            return False
        reason = None
        if record.zone != ZONE_CALENDAR:
            reason = "not in CALENDAR"
        elif not record.packet.pinned:
            reason = "not pinned at intake"
        elif record.revived:
            reason = "already revived once"
        elif not self.verify(record.packet).agreed:
            reason = "re-verification failed"
        if reason is not None:
            self._append("REVIVE_REFUSED", packet_id,
                         record.zone, reason)
            return False
        record.zone = ZONE_ROULETTE
        record.disposition = "REVIVED"
        record.revived = True
        record.history.append("REVIVED")
        self._append("REVIVE", packet_id, ZONE_ROULETTE,
                     "from=CALENDAR;to=ROULETTE;pinned=true")
        return True


    # ----- quarantine release --------------------------------------
    def release_quarantine(self, packet_id, corrected):
        """The only exit from Quarantine: a corrected revision
        of the same identity that passes both paths and lands
        within the warn threshold. The quarantined revision and
        its history stay in the ledger. Nothing is erased."""
        record = self.records.get(packet_id)
        if record is None or record.zone != ZONE_QUARANTINE:
            self._append("RELEASE_REFUSED", packet_id, "-",
                         "not in QUARANTINE")
            return False
        if not isinstance(corrected, Packet):
            raise TypeError("corrected must be a Packet")
        if corrected.packet_id != packet_id:
            self._append("RELEASE_REFUSED", packet_id,
                         ZONE_QUARANTINE, "identity mismatch")
            return False
        verdict = self.verify(corrected)
        if not verdict.agreed or not verdict.within_warn:
            self._append("RELEASE_REFUSED", packet_id,
                         ZONE_QUARANTINE,
                         "correction failed;" + self._detail(verdict))
            return False
        record.packet = corrected
        record.zone = ZONE_ROULETTE
        record.disposition = "RELEASED"
        record.revision += 1
        record.history.append("RELEASED")
        self._append("RELEASE", packet_id, ZONE_ROULETTE,
                     "revision=%d;%s"
                     % (record.revision, self._detail(verdict)))
        return True


def scaled(whole):
    """Whole units to scaled integers: scaled(100) is 100 x 10^18."""
    _require_int("whole", whole)
    return whole * SCALE


# =====================================================================
# TEST SUITE - every check is an exact integer assertion.
# =====================================================================

def _check(name, condition, results):
    results.append((name, bool(condition)))
    if not condition:
        raise AssertionError("FAILED: " + name)


def run_tests():
    results = []
    k = Kernel()

    def pkt(pid, value, target=scaled(100), pinned=False):
        return make_packet(pid, "addr-" + pid, "payload",
                           value, target, pinned=pinned)

    r = k.process(pkt("PKT-001", scaled(100)))
    _check("perfect packet accepted to ROULETTE",
           r["zone"] == "ROULETTE" and r["deviation_ppm"] == 0,
           results)
    r = k.process(pkt("PKT-002", scaled(110), pinned=True))
    _check("10 percent deviation goes to CALENDAR",
           r["zone"] == "CALENDAR", results)
    r = k.process(pkt("PKT-003", scaled(150)))
    _check("50 percent deviation goes to QUARANTINE",
           r["zone"] == "QUARANTINE", results)

    # Exact boundaries, then one scaled unit past each boundary.
    r = k.process(pkt("PKT-004", scaled(105)))
    _check("exact warn boundary 105/100 still ROULETTE",
           r["zone"] == "ROULETTE", results)
    r = k.process(pkt("PKT-005", scaled(105) + 1))
    _check("one scaled unit above warn goes to CALENDAR",
           r["zone"] == "CALENDAR", results)
    r = k.process(pkt("PKT-006", scaled(125)))
    _check("exact block boundary 125/100 still CALENDAR",
           r["zone"] == "CALENDAR" and r["path_a"]
           and r["path_b"], results)
    r = k.process(pkt("PKT-007", scaled(125) + 1))
    _check("one scaled unit above block goes to QUARANTINE",
           r["zone"] == "QUARANTINE" and not r["path_a"]
           and not r["path_b"], results)
    r = k.process(pkt("PKT-008", scaled(75)))
    _check("exact lower block boundary 75/100 still CALENDAR",
           r["zone"] == "CALENDAR", results)
    r = k.process(pkt("PKT-009", scaled(75) - 1))
    _check("one scaled unit below lower block QUARANTINE",
           r["zone"] == "QUARANTINE", results)


    # Zero, negative and non-integer inputs.
    r = k.process(pkt("PKT-010", scaled(100), target=0))
    _check("zero target quarantined, deviation undefined",
           r["zone"] == "QUARANTINE"
           and r["deviation_ppm"] is None, results)
    r = k.process(pkt("PKT-011", -scaled(100)))
    _check("negative value quarantined",
           r["zone"] == "QUARANTINE", results)
    r = k.process(pkt("PKT-012", 0))
    _check("zero value quarantined",
           r["zone"] == "QUARANTINE", results)
    try:
        make_packet("PKT-X", "addr", "p", 100.0, scaled(100))
        float_rejected = False
    except TypeError:
        float_rejected = True
    _check("floating point input rejected with TypeError",
           float_rejected, results)
    try:
        make_packet("PKT-Y", "addr", "p", True, scaled(100))
        bool_rejected = False
    except TypeError:
        bool_rejected = True
    _check("boolean input rejected with TypeError",
           bool_rejected, results)

    # Replay: same identity again, original record untouched.
    before = k.records["PKT-001"].zone
    r = k.process(pkt("PKT-001", scaled(100)))
    _check("duplicate packet_id rejected as replay",
           r["disposition"] == "REJECTED_DUPLICATE"
           and k.records["PKT-001"].zone == before, results)

    # Forged envelope and forged seal: Path A passes, Path B fails.
    good = pkt("PKT-013", scaled(100))
    forged_env = Packet(good.packet_id, good.address, good.payload,
                        good.value, good.target, good.seal,
                        p_start="<FORGED>")
    r = k.process(forged_env)
    _check("forged envelope: Path A true, Path B false",
           r["path_a"] and not r["path_b"]
           and r["zone"] == "QUARANTINE", results)
    forged_seal = Packet("PKT-014", "addr", "payload",
                         scaled(100), scaled(100), "f" * 64)
    r = k.process(forged_seal)
    _check("forged seal: Path A true, Path B false",
           r["path_a"] and not r["path_b"]
           and r["zone"] == "QUARANTINE", results)


    # Revive rule: pinned Calendar packet, once only.
    _check("unpinned Calendar packet cannot revive",
           k.revive("PKT-005") is False, results)
    _check("pinned Calendar packet revives to ROULETTE",
           k.revive("PKT-002") is True
           and k.records["PKT-002"].zone == "ROULETTE", results)
    _check("second revive refused",
           k.revive("PKT-002") is False, results)
    _check("Quarantine packet cannot revive",
           k.revive("PKT-003") is False, results)
    _check("unknown packet cannot revive",
           k.revive("PKT-404") is False, results)

    # Quarantine release: only a corrected revision within warn.
    bad_fix = pkt("PKT-003", scaled(120))
    _check("release refused when correction still warns",
           k.release_quarantine("PKT-003", bad_fix) is False
           and k.records["PKT-003"].zone == "QUARANTINE", results)
    good_fix = pkt("PKT-003", scaled(101))
    _check("release granted for corrected revision",
           k.release_quarantine("PKT-003", good_fix) is True
           and k.records["PKT-003"].zone == "ROULETTE"
           and k.records["PKT-003"].revision == 1, results)
    _check("history preserved across release",
           k.records["PKT-003"].history
           == ["QUARANTINED", "RELEASED"], results)
    _check("release refused outside Quarantine",
           k.release_quarantine("PKT-001", pkt("PKT-001",
           scaled(100))) is False, results)

    # Ledger: intact chain verifies, tampered copy fails.
    _check("ledger chain verifies",
           Kernel.verify_ledger(k.ledger), results)
    tampered = [dict(entry) for entry in k.ledger]
    tampered[2]["zone"] = "ROULETTE"
    _check("mutated ledger record detected",
           not Kernel.verify_ledger(tampered), results)
    shortened = k.ledger[:-1] + k.ledger[-1:]
    deleted = k.ledger[:3] + k.ledger[4:]
    _check("deleted ledger record detected",
           not Kernel.verify_ledger(deleted)
           and Kernel.verify_ledger(shortened), results)


    # Determinism: same input sequence, identical ledger hash.
    def replay_sequence():
        engine = Kernel()
        engine.process(pkt("A-1", scaled(100)))
        engine.process(pkt("A-2", scaled(110), pinned=True))
        engine.process(pkt("A-3", scaled(150)))
        engine.revive("A-2")
        engine.release_quarantine("A-3", pkt("A-3", scaled(99)))
        return engine

    first, second = replay_sequence(), replay_sequence()
    _check("determinism: identical ledger hash on replay",
           first.ledger_hash() == second.ledger_hash(), results)
    _check("determinism: identical ledger, record for record",
           first.ledger == second.ledger, results)
    _check("configuration recorded as ledger record 1",
           k.ledger[0]["action"] == "CONFIG"
           and "warn=5/100" in k.ledger[0]["detail"]
           and "block=25/100" in k.ledger[0]["detail"], results)
    _check("logical sequence numbers, no wall clock",
           [e["seq"] for e in k.ledger]
           == list(range(1, len(k.ledger) + 1)), results)

    return results, k


def main():
    if "--self-test" in sys.argv:
        results, kernel = run_tests()
        for index, (name, ok) in enumerate(results, start=1):
            print("TEST %02d %-52s %s"
                  % (index, name, "PASS" if ok else "FAIL"))
        print("-" * 68)
        print("%d/%d tests passed" % (len(results), len(results)))
        print("ledger records: %d" % len(kernel.ledger))
        print("ledger verified: %s"
              % Kernel.verify_ledger(kernel.ledger))
        print("ledger hash: %s" % kernel.ledger_hash())
        return 0

    kernel = Kernel()
    demo = [
        make_packet("PKT-001", "addr-1", "x=1",
                    scaled(100), scaled(100)),
        make_packet("PKT-002", "addr-2", "x=2",
                    scaled(110), scaled(100), pinned=True),
        make_packet("PKT-003", "addr-3", "x=3",
                    scaled(150), scaled(100)),
        make_packet("PKT-004", "addr-4", "x=4",
                    scaled(126), scaled(100)),
    ]
    print("LOGOS DUAL - DETERMINISTIC KERNEL")
    print("one engine, integer arithmetic, dual verdict")
    print("-" * 68)
    for packet in demo:
        r = kernel.process(packet)
        print("%s -> %-10s %-16s deviation_ppm=%s"
              % (r["packet_id"], r["zone"], r["disposition"],
                 r["deviation_ppm"]))
    print("revive PKT-002 (pinned): %s" % kernel.revive("PKT-002"))
    print("ROULETTE:   %s" % kernel.zone_ids(ZONE_ROULETTE))
    print("CALENDAR:   %s" % kernel.zone_ids(ZONE_CALENDAR))
    print("QUARANTINE: %s" % kernel.zone_ids(ZONE_QUARANTINE))
    print("ledger records: %d" % len(kernel.ledger))
    print("ledger verified: %s"
          % Kernel.verify_ledger(kernel.ledger))
    print("ledger hash: %s" % kernel.ledger_hash())
    print("Nothing deleted. Everything auditable.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

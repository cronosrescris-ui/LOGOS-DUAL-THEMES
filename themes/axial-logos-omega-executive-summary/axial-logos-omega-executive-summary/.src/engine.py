# AXIAL-LOGOS OMEGA / Logos Dual - consolidated reference engine.
# Integer arithmetic only. No probabilities. No float in any decision.
# No wall clock in state: logical sequence numbers only. No libraries.
ONE = 10 ** 18
WARN = 5 * ONE // 100          # 5% deviation band, scaled
BLOCK = 25 * ONE // 100        # 25% deviation band, scaled
CG1100_NUM, CG1100_DEN = 10, 11
BRAKE_LIMIT = ONE              # max excursion kept after the brake
P_START, P_END = "[Pstart]", "[Pend]"


def _is_int(x):
    return type(x) is int      # bool and float are rejected


def _trunc_div(a, b):
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def cg1100(value, target):
    """Damped return toward target: target + trunc((value-target)*10/11).
    Truncation toward zero is symmetric; floor division is not."""
    return target + _trunc_div((value - target) * CG1100_NUM, CG1100_DEN)


def geometric_brake(value, target):
    """Clamp the excursion from target to +/- BRAKE_LIMIT."""
    d = value - target
    if d > BRAKE_LIMIT:
        d = BRAKE_LIMIT
    elif d < -BRAKE_LIMIT:
        d = -BRAKE_LIMIT
    return target + d


def balance_to_zero(channels):
    """Zero-sum corrections driving the channel total to L = 0.
    The corrections sum to exactly -sum(channels); nothing is lost."""
    total = sum(channels)
    n = len(channels)
    base = _trunc_div(-total, n)
    corr = [base] * n
    corr[0] += -total - base * n
    return corr


def _mix(h, x):
    h = (h ^ (x & 0xFFFFFFFFFFFFFFFF)) * 1099511628211
    return h & 0xFFFFFFFFFFFFFFFF


def _text_hash(text):
    h = 1469598103934665603
    for ch in text:
        h = _mix(h, ord(ch))
    return h


def make_seal(packet_id, address, value, target, priority, pinned):
    """Deterministic seal over the canonical packet fields."""
    h = _text_hash(packet_id + "|" + address)
    h = _mix(h, value)
    h = _mix(h, target)
    h = _mix(h, priority)
    h = _mix(h, 1 if pinned else 0)
    return h


def valid_address(address):
    if type(address) is not str or not address:
        return False
    parts = address.replace("/", ".").split(".")
    return all(p.isdigit() and p == str(int(p)) for p in parts)


class LogosDualEngine:
    """One pipeline: frame -> dual verdict -> routing -> ledger.
    The hash-chained append-only ledger is the sole memory; every
    zone and status is derived by replaying it. Verification is
    honestly O(n) in the number of ledger entries."""

    def __init__(self, max_packets=1000, max_roulette=100):
        if not _is_int(max_packets) or max_packets < 1:
            raise ValueError("max_packets must be a positive integer")
        if not _is_int(max_roulette) or max_roulette < 1:
            raise ValueError("max_roulette must be a positive integer")
        self.max_packets = max_packets
        self.max_roulette = max_roulette
        self.ledger = []

    # --- ledger primitives -------------------------------------------
    def _append(self, kind, packet_id, address, zone, disposition,
                value, target, reasons):
        seq = len(self.ledger) + 1
        prev = self.ledger[-1]["hash"] if self.ledger else 0
        h = _mix(prev, seq)
        h = _mix(h, _text_hash(kind + "|" + packet_id + "|" + address))
        h = _mix(h, _text_hash(zone + "|" + disposition))
        h = _mix(h, value)
        h = _mix(h, target)
        entry = {"seq": seq, "kind": kind, "packet_id": packet_id,
                 "address": address, "zone": zone,
                 "disposition": disposition, "value": value,
                 "target": target, "reasons": tuple(reasons),
                 "prev": prev, "hash": h}
        self.ledger.append(entry)
        return entry

    def verify_ledger(self):
        """Recompute the whole chain. O(n); no shortcut is claimed."""
        prev = 0
        for i, e in enumerate(self.ledger):
            if type(e) is not dict or e.get("seq") != i + 1:
                return False
            if e.get("prev") != prev:
                return False
            h = _mix(prev, e["seq"])
            h = _mix(h, _text_hash(e["kind"] + "|" + e["packet_id"]
                                   + "|" + e["address"]))
            h = _mix(h, _text_hash(e["zone"] + "|" + e["disposition"]))
            h = _mix(h, e["value"])
            h = _mix(h, e["target"])
            if h != e.get("hash"):
                return False
            prev = e["hash"]
        return True

    def _state(self):
        """Replay the ledger: latest zone/disposition per packet."""
        state = {}
        for e in self.ledger:
            state[e["packet_id"]] = e
        return state

    def zone_of(self, packet_id):
        e = self._state().get(packet_id)
        return e["zone"] if e else None

    def _packet_count(self):
        return len({e["packet_id"] for e in self.ledger
                    if e["kind"] in ("SUBMIT", "REVISION")})

    def _roulette_count(self):
        return sum(1 for e in self._state().values()
                   if e["zone"] == "ROULETTE")

    # --- dual verdict: two truly independent paths -------------------
    def _path_a(self, p):
        """Path A: frame, address, types and seal, recomputed forward."""
        reasons = []
        if p.get("p_start") != P_START or p.get("p_end") != P_END:
            reasons.append("bad_frame_markers")
        if not valid_address(p.get("address")):
            reasons.append("bad_address")
        for k in ("value", "target", "priority"):
            if not _is_int(p.get(k)):
                reasons.append("non_integer_" + k)
        if reasons:
            return False, reasons
        seal = make_seal(p["packet_id"], p["address"], p["value"],
                         p["target"], p["priority"], bool(p["pinned"]))
        if seal != p.get("seal"):
            reasons.append("seal_mismatch")
        return not reasons, reasons

    def _path_b(self, p):
        """Path B: deviation and brake recomputed in reverse order,
        without reading Path A's result or the seal."""
        if not (_is_int(p.get("value")) and _is_int(p.get("target"))):
            return None, ["non_integer_value_or_target"]
        v, t = p["value"], p["target"]
        if t == 0:
            dev = 0 if v == 0 else ONE
        else:
            dev = abs(v - t) * ONE // abs(t)
        damped = cg1100(v, t)
        braked = geometric_brake(damped, t)
        if dev > BLOCK:
            band = "QUARANTINED"
        elif dev > WARN:
            band = "WARNING_ACCEPTED"
        else:
            band = "ACCEPTED"
        return (dev, damped, braked, band), []

    # --- pipeline ------------------------------------------------------
    def submit(self, packet, supersedes=None):
        pid = packet.get("packet_id")
        if type(pid) is not str or not pid:
            return {"disposition": "REJECTED", "zone": None,
                    "reasons": ("bad_packet_id",)}
        state = self._state()
        is_revision = supersedes is not None
        if is_revision:
            old = state.get(supersedes)
            if old is None or old["zone"] != "QUARANTINE":
                return {"disposition": "REJECTED", "zone": None,
                        "reasons": ("revision_target_not_quarantined",)}
            if pid == supersedes or pid in state:
                return {"disposition": "REJECTED", "zone": None,
                        "reasons": ("revision_needs_new_packet_id",)}
        elif pid in state:
            return {"disposition": "REJECTED", "zone": None,
                    "reasons": ("duplicate_packet",)}
        if self._packet_count() >= self.max_packets:
            return {"disposition": "REJECTED", "zone": None,
                    "reasons": ("capacity_exceeded",)}
        ok_a, reasons_a = self._path_a(packet)
        result_b, reasons_b = self._path_b(packet)
        reasons = reasons_a + reasons_b
        if not ok_a or result_b is None:
            disposition, zone = "QUARANTINED", "QUARANTINE"
            dev = damped = braked = None
        else:
            dev, damped, braked, disposition = result_b
            if disposition == "QUARANTINED":
                zone = "QUARANTINE"
                reasons.append("deviation_above_block")
            elif disposition == "WARNING_ACCEPTED":
                zone = "CALENDAR"
                reasons.append("deviation_in_warn_band")
            elif packet["pinned"] or packet["priority"] >= ONE:
                zone = "ROULETTE"
            else:
                zone = "CALENDAR"
            if zone == "ROULETTE" and \
                    self._roulette_count() >= self.max_roulette:
                zone = "CALENDAR"
                reasons.append("roulette_full_routed_to_calendar")
        value = packet["value"] if _is_int(packet.get("value")) else 0
        target = packet["target"] if _is_int(packet.get("target")) else 0
        kind = "REVISION" if is_revision else "SUBMIT"
        entry = self._append(kind, pid, str(packet.get("address")),
                             zone, disposition, value, target, reasons)
        if is_revision and zone != "QUARANTINE":
            self._append("RELEASE", supersedes, str(packet.get("address")),
                         "CALENDAR", "RELEASED_BY_REVISION",
                         value, target, ("superseded_by_" + pid,))
        return {"disposition": disposition, "zone": zone, "seq": entry["seq"],
                "deviation": dev, "damped": damped, "braked": braked,
                "reasons": tuple(reasons)}

    def revive(self, packet_id):
        """Calendar -> Roulette. Quarantine can never revive directly."""
        e = self._state().get(packet_id)
        if e is None:
            return {"disposition": "REJECTED", "reasons": ("unknown_packet",)}
        if e["zone"] != "CALENDAR":
            return {"disposition": "REJECTED",
                    "reasons": ("only_calendar_packets_revive",)}
        if self._roulette_count() >= self.max_roulette:
            return {"disposition": "REJECTED", "reasons": ("roulette_full",)}
        entry = self._append("REVIVE", packet_id, e["address"], "ROULETTE",
                             "REVIVED", e["value"], e["target"], ())
        return {"disposition": "REVIVED", "zone": "ROULETTE",
                "seq": entry["seq"]}

    def release_quarantine(self, packet_id):
        """Direct release is refused by construction: only a corrected
        revision submitted with supersedes=packet_id can release it."""
        return {"disposition": "REJECTED",
                "reasons": ("release_requires_corrected_revision",)}


def packet(packet_id, address, value, target, priority=0, pinned=False):
    """Build a correctly framed and sealed packet."""
    return {"packet_id": packet_id, "address": address, "value": value,
            "target": target, "priority": priority, "pinned": pinned,
            "p_start": P_START, "p_end": P_END,
            "seal": make_seal(packet_id, address, value, target,
                              priority, pinned)}


if __name__ == "__main__":
    eng = LogosDualEngine()
    print(eng.submit(packet("PKT-1", "1.1/1", 100 * ONE, 100 * ONE,
                            priority=ONE, pinned=True)))
    print(eng.submit(packet("PKT-2", "1.1/2", 110 * ONE, 100 * ONE)))
    print(eng.submit(packet("PKT-3", "1.1/3", 150 * ONE, 100 * ONE)))
    forged = packet("PKT-4", "1.1/4", 100 * ONE, 100 * ONE)
    forged["value"] = 999 * ONE
    print(eng.submit(forged))
    print(eng.submit(packet("PKT-4R", "1.1/4", 100 * ONE, 100 * ONE),
                     supersedes="PKT-4"))
    print(eng.revive("PKT-2"))
    print("ledger entries:", len(eng.ledger),
          "| chain valid:", eng.verify_ledger())
    for pid in ("PKT-1", "PKT-2", "PKT-3", "PKT-4", "PKT-4R"):
        print(pid, "->", eng.zone_of(pid))

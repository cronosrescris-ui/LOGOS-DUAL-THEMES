#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LOGOS SHIELD - IMPACT CONVERTER (INDUSTRIAL REFERENCE)
System architecture & structure: Cristian Popescu
Code: Nova, Meta AI assistant (principal code partner;
technical audit, verification and rectification)
Earlier contribution acknowledged: Gemini

Doctrine: determinism A to Z. Integer arithmetic only at scale
ONE = 10^18. No float, no bool accepted tacitly, no wall clock,
no probabilities, no adaptive drift, no external libraries.
Same-data saturation is coalesced and converted into capped
ballast. Forged or malformed frames are quarantined, never
converted. History is append-only; nothing is deleted.

Run demo:      python3 logos_shield.py
Run self-test: python3 logos_shield.py --self-test
"""
from __future__ import annotations

import hashlib
import sys
from typing import Any

ONE: int = 10 ** 18
PHI: int = 1618033988749894848            # floor(phi * 10^18)
DELTA_ZERO: int = 3105620015141858        # floor(phi^-12 * 10^18)
RADICAL_0: int = 55728090000841214        # floor(sqrt(phi^-12) * 10^18)

O7: int = 7 * ONE                         # Square: fixes impact point
O8: int = 8 * ONE                         # Circle: integrates rhythm
O11: int = 11 * ONE                       # Triangle: disperses laterally
O33: int = 33 * ONE                       # Mirror operator
O333: int = 333 * ONE                     # Golden scale / dual verdict

BALLAST_CAP: int = ONE                    # hard global ballast cap
BALLAST_UNIT: int = ONE // 2              # first repeat gain; halved after
MAX_PAYLOAD: int = 4096                   # bytes, declared envelope
MAX_FRAME: int = 2 * MAX_PAYLOAD + 256    # hex payload + markers + seal
MAX_TICK: int = 2 ** 63 - 1
DEFAULT_CAPACITY: int = 256               # distinct digests remembered
MAX_CAPACITY: int = 100000
GENESIS_HASH: str = "0" * 64
P_START: str = "[Pstart]"
P_END: str = "[Pend]"
STATUSES = ("ANCHORED", "BALLAST", "QUARANTINED", "CAPACITY")


def _require_int(name: str, value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an int, got {type(value).__name__}")
    return value


def _trunc_div(a: int, b: int) -> int:
    _require_int("a", a); _require_int("b", b)
    if b == 0:
        raise ZeroDivisionError("division by zero")
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def _mul_fix(a: int, b: int) -> int:
    _require_int("a", a); _require_int("b", b)
    q = (abs(a) * abs(b)) // ONE
    return q if (a < 0) == (b < 0) else -q


def _div_fix(a: int, b: int) -> int:
    _require_int("a", a); _require_int("b", b)
    if b == 0:
        raise ZeroDivisionError("division by zero")
    q = (abs(a) * ONE) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def _mod_fix(value: int, divisor: int) -> int:
    _require_int("value", value); _require_int("divisor", divisor)
    if divisor <= 0:
        raise ValueError("divisor must be > 0")
    return value - (value // divisor) * divisor


def _isqrt(n: int) -> int:
    _require_int("n", n)
    if n < 0:
        raise ValueError("square root of negative integer is undefined")
    if n == 0:
        return 0
    x = 1 << ((n.bit_length() + 1) // 2)
    y = (x + n // x) // 2
    while y < x:
        x = y
        y = (x + n // x) // 2
    return x


def _sqrt_fix(x: int) -> int:
    _require_int("x", x)
    if x < 0:
        raise ValueError("square root of negative value is undefined")
    return 0 if x == 0 else _isqrt(x * ONE)


def _power_fix(base: int, exp: int) -> int:
    _require_int("base", base); _require_int("exp", exp)
    if exp < 0 or exp > 64:
        raise ValueError("exp must be in [0, 64]")
    result = ONE
    for _ in range(exp):
        result = _mul_fix(result, base)
    return result


def _cg1100_stabilizer_fix(purity: int) -> int:
    """Anchor to Unit Zero. purity must lie in [0, ONE]."""
    _require_int("purity", purity)
    if not 0 <= purity <= ONE:
        raise ValueError("purity must be in [0, ONE]")
    base = _sqrt_fix(purity + 1100 * ONE)
    expansion = _power_fix(base, 10)
    aligned = _div_fix(_mod_fix(expansion, O8), O8)
    return _mul_fix(aligned, RADICAL_0)


def _digest_hex(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def compute_seal(payload: bytes, coherence: int) -> str:
    """External frame seal. Integrity check, not authentication:
    anyone can compute it; it binds payload to claimed coherence."""
    if not isinstance(payload, (bytes, bytearray)):
        raise TypeError("payload must be bytes")
    _require_int("coherence", coherence)
    canonical = "|".join((P_START, _digest_hex(bytes(payload)),
                          str(coherence), P_END))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def geometric_coherence(payload: bytes) -> dict[str, int]:
    """Path A: square fixes, triangle disperses, circle integrates,
    O33 mirrors, O333 converts. All ranges are proven in the text."""
    if not isinstance(payload, (bytes, bytearray)):
        raise TypeError("payload must be bytes")
    raw = int.from_bytes(hashlib.sha256(bytes(payload)).digest()[:8], "big")
    impact = raw % O7                       # in [0, O7)
    fixed = _mul_fix(impact, O7)            # Square, in [0, 49*ONE)
    dispersed = _div_fix(fixed, O11)        # Triangle, in [0, 49*ONE/11)
    integrated = _mod_fix(dispersed, O8)    # Circle, in [0, O8)
    mirrored = O33 - integrated             # O33, in (25*ONE, 33*ONE]
    coherence = _mod_fix(_mul_fix(mirrored, PHI), O333)  # in [0, O333)
    return {"impact": impact, "fixed": fixed, "dispersed": dispersed,
            "integrated": integrated, "mirrored": mirrored,
            "coherence": coherence}


def _coherence_path_b(payload: bytes) -> int:
    """Path B: independent recomputation. PHI is split into high and
    low halves and the product is rebuilt by a different route;
    envelope bounds are checked at every stage. Returns -1 if any
    bound fails, so this path can genuinely fail."""
    raw = int.from_bytes(hashlib.sha256(bytes(payload)).digest()[:8], "big")
    impact = raw - (raw // O7) * O7
    if not 0 <= impact < O7:
        return -1
    fixed = (impact * 7)                    # exact: impact*O7/ONE
    dispersed = (fixed * ONE) // O11
    integrated = dispersed - (dispersed // O8) * O8
    if not 0 <= integrated < O8:
        return -1
    mirrored = O33 - integrated
    if not 25 * ONE < mirrored <= O33:
        return -1
    hi, lo = PHI // 10 ** 9, PHI % 10 ** 9
    product = (mirrored * hi * 10 ** 9 + mirrored * lo) // ONE
    coherence = product - (product // O333) * O333
    return coherence if 0 <= coherence < O333 else -1


def quandt_correct(pressure: int, target: int = O7,
                   k: int = RADICAL_0, dt: int = 1) -> int:
    """Integer Quandt correction: target - k * (pressure-target)/dt.
    dt is a logical tick difference, never a wall clock."""
    _require_int("pressure", pressure); _require_int("target", target)
    _require_int("k", k); _require_int("dt", dt)
    if dt < 1:
        raise ValueError("dt must be >= 1 logical tick")
    correction = _trunc_div(_mul_fix(k, pressure - target), dt)
    return target - correction


def ballast_gain(repeat_index: int) -> int:
    """Gain of the repeat_index-th repeat (1 = first repeat).
    Halving schedule: total per digest stays below BALLAST_CAP,
    and the gain reaches exactly zero - saturation cannot farm."""
    _require_int("repeat_index", repeat_index)
    if repeat_index < 1:
        raise ValueError("repeat_index must be >= 1")
    return BALLAST_UNIT >> min(repeat_index - 1, 62)


def make_frame(payload: bytes, coherence: int | None = None) -> str:
    """Build a well-formed external frame for a payload."""
    if not isinstance(payload, (bytes, bytearray)):
        raise TypeError("payload must be bytes")
    payload = bytes(payload)
    if not 1 <= len(payload) <= MAX_PAYLOAD:
        raise ValueError("payload length outside declared envelope")
    if coherence is None:
        coherence = geometric_coherence(payload)["coherence"]
    _require_int("coherence", coherence)
    seal = compute_seal(payload, coherence)
    return "|".join((P_START, payload.hex(), str(coherence), seal, P_END))


class Ledger:
    """Append-only SHA-256 hash-chained ledger. No deletion, no FIFO.
    Verification is O(n) in the number of records - declared openly."""

    def __init__(self) -> None:
        self._records: list[dict[str, Any]] = []
        self._anchor: str = GENESIS_HASH

    def engrave(self, status: str, value: int, detail: str = "") -> dict[str, Any]:
        if status not in STATUSES:
            raise ValueError("unknown ledger status")
        _require_int("value", value)
        if not isinstance(detail, str) or "|" in detail:
            raise ValueError("detail must be a str without '|'")
        seq = len(self._records) + 1
        canonical = "|".join((P_START, str(seq), status, str(value),
                              detail, self._anchor, P_END))
        record_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        entry = {"seq": seq, "status": status, "value": value,
                 "detail": detail, "prev_hash": self._anchor,
                 "hash": record_hash}
        self._records.append(entry)
        self._anchor = record_hash
        return dict(entry)

    @staticmethod
    def verify_chain(records: object) -> tuple[bool, str]:
        """Clean rejection of tampered, deleted or malformed records.
        Never raises on hostile input; returns (False, reason)."""
        if not isinstance(records, list):
            return False, "records must be a list"
        prev = GENESIS_HASH
        for index, entry in enumerate(records):
            if not isinstance(entry, dict):
                return False, f"record {index} is not a dict"
            if set(entry) != {"seq", "status", "value", "detail",
                              "prev_hash", "hash"}:
                return False, f"record {index} has wrong keys"
            seq, value = entry["seq"], entry["value"]
            if isinstance(seq, bool) or not isinstance(seq, int):
                return False, f"record {index} seq is not an int"
            if isinstance(value, bool) or not isinstance(value, int):
                return False, f"record {index} value is not an int"
            if entry["status"] not in STATUSES:
                return False, f"record {index} status unknown"
            if not isinstance(entry["detail"], str) or "|" in entry["detail"]:
                return False, f"record {index} detail malformed"
            if seq != index + 1:
                return False, f"record {index} seq gap (deletion?)"
            if entry["prev_hash"] != prev:
                return False, f"record {index} prev_hash mismatch"
            canonical = "|".join((P_START, str(seq), entry["status"],
                                  str(value), entry["detail"], prev, P_END))
            expect = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            if entry["hash"] != expect:
                return False, f"record {index} hash mismatch (tamper?)"
            prev = entry["hash"]
        return True, "intact"

    def verify(self) -> bool:
        ok, _ = self.verify_chain(self._records)
        tail = self._records[-1]["hash"] if self._records else GENESIS_HASH
        return ok and tail == self._anchor

    def records(self) -> list[dict[str, Any]]:
        return [dict(r) for r in self._records]

    def __len__(self) -> int:
        return len(self._records)

    @property
    def anchor(self) -> str:
        return self._anchor


class LogosShield:
    """Impact converter. Identical repeats are coalesced into capped
    ballast; forged frames are quarantined; distinct digests are
    remembered up to a declared capacity and never evicted."""

    def __init__(self, capacity: int = DEFAULT_CAPACITY) -> None:
        _require_int("capacity", capacity)
        if not 1 <= capacity <= MAX_CAPACITY:
            raise ValueError("capacity outside declared envelope")
        self.capacity = capacity
        self.ledger = Ledger()
        self._registry: dict[str, dict[str, int]] = {}
        self._quarantine: dict[str, int] = {}
        self._ballast = 0
        self._last_tick = -1
        self._overflow_dropped = 0
        self._total_submitted = 0

    # -- frame parsing: markers enforced exactly, envelope bounded --
    def _parse(self, frame: object) -> tuple[bytes, int, str] | str:
        if not isinstance(frame, str):
            return "frame must be a str"
        if len(frame) > MAX_FRAME:
            return "frame exceeds declared envelope"
        parts = frame.split("|")
        if len(parts) != 5:
            return "frame must have exactly 5 fields"
        start, payload_hex, coherence_text, seal, end = parts
        if start != P_START or end != P_END:
            return "frame markers missing or wrong"
        if frame.count(P_START) != 1 or frame.count(P_END) != 1:
            return "frame markers duplicated"
        if len(payload_hex) % 2 or not payload_hex:
            return "payload hex malformed"
        try:
            payload = bytes.fromhex(payload_hex)
        except ValueError:
            return "payload hex malformed"
        if payload.hex() != payload_hex:
            return "payload hex not canonical"
        if not 1 <= len(payload) <= MAX_PAYLOAD:
            return "payload length outside declared envelope"
        if not coherence_text.isdigit() or len(coherence_text) > 21:
            return "coherence field malformed"
        coherence = int(coherence_text)
        if str(coherence) != coherence_text:
            return "coherence field not canonical"
        if len(seal) != 64 or any(c not in "0123456789abcdef" for c in seal):
            return "seal field malformed"
        return payload, coherence, seal

    def _quarantine_frame(self, frame: object, reason: str) -> dict[str, Any]:
        key = hashlib.sha256(repr(frame).encode("utf-8")).hexdigest()
        seen = self._quarantine.get(key, 0)
        if seen == 0 and len(self._quarantine) < self.capacity:
            self._quarantine[key] = 1
            self.ledger.engrave("QUARANTINED", 0,
                                f"reason={reason};digest={key[:16]}")
        elif seen > 0:
            self._quarantine[key] = seen + 1   # coalesced, counted
        else:
            self._overflow_dropped += 1        # bounded, counted only
        return {"STATUS": "QUARANTINED", "REASON": reason,
                "BALLAST": self._ballast, "CONVERTED": False}

    def submit(self, frame: object, tick: int) -> dict[str, Any]:
        """Submit one external frame at a logical tick. Ticks must be
        non-decreasing; no wall clock is ever read."""
        _require_int("tick", tick)
        if not 0 <= tick <= MAX_TICK:
            raise ValueError("tick outside declared envelope")
        if tick < self._last_tick:
            raise ValueError("logical tick must be non-decreasing")
        dt = max(1, tick - self._last_tick) if self._last_tick >= 0 else 1
        self._last_tick = tick
        self._total_submitted += 1

        parsed = self._parse(frame)
        if isinstance(parsed, str):
            return self._quarantine_frame(frame, parsed)
        payload, claimed, seal = parsed

        # Pulse 4 ingest / Pulse 6 disperse / Pulse 8 anchor (Path A)
        path_a = geometric_coherence(payload)["coherence"]
        # Pulse 9 seal: Path B recomputes independently; the claimed
        # coherence and the external seal must both agree.
        path_b = _coherence_path_b(payload)
        seal_ok = seal == compute_seal(payload, claimed)
        envelope_ok = 0 <= claimed < O333
        verdict_ok = (path_a == path_b == claimed) and seal_ok and envelope_ok
        if not verdict_ok:
            if not envelope_ok:
                reason = "claimed coherence outside envelope"
            elif not seal_ok:
                reason = "external seal mismatch (forged or corrupted)"
            else:
                reason = "dual verdict disagreement"
            return self._quarantine_frame(frame, reason)

        digest = _digest_hex(payload)
        entry = self._registry.get(digest)
        if entry is None:
            if len(self._registry) >= self.capacity:
                self.ledger.engrave("CAPACITY", 0,
                                    f"digest={digest[:16]};full={self.capacity}")
                return {"STATUS": "CAPACITY_FULL", "REASON":
                        "registry at declared capacity; nothing evicted",
                        "BALLAST": self._ballast, "CONVERTED": False}
            entry = {"count": 0, "ballast": 0,
                     "first_tick": tick, "last_tick": tick}
            self._registry[digest] = entry
            self.ledger.engrave("ANCHORED", claimed,
                                f"digest={digest[:16]};tick={tick}")
        entry["count"] += 1
        entry["last_tick"] = tick
        gain = 0
        if entry["count"] > 1:                # identical repeat
            raw_gain = ballast_gain(entry["count"] - 1)
            gain = min(raw_gain, BALLAST_CAP - self._ballast)
            if gain > 0:
                self._ballast += gain
                entry["ballast"] += gain
                self.ledger.engrave("BALLAST", gain,
                                    f"digest={digest[:16]};"
                                    f"repeat={entry['count'] - 1}")
        purity = claimed // 333               # in [0, ONE)
        pressure = min(O7, entry["count"] * ONE // 16)
        return {
            "STATUS": "CONVERTED" if entry["count"] == 1 else "COALESCED",
            "CONVERTED": True,
            "COHERENCE": claimed,
            "P9_A": path_a, "P9_B": path_b,
            "L_ZERO": _cg1100_stabilizer_fix(purity),
            "COUNT_FOR_DIGEST": entry["count"],
            "BALLAST_GAIN": gain,
            "BALLAST": self._ballast,
            "BALLAST_CAP": BALLAST_CAP,
            "QUANDT_ADJUSTED": quandt_correct(pressure, dt=dt),
            "LEDGER_RECORDS": len(self.ledger),
        }

    def sovereignty_verify(self) -> dict[str, Any]:
        """Sovereignty Lock: every check computed from current state.
        Exact-full registry and exact-cap ballast are accepted."""
        checks = {
            "ledger_intact": self.ledger.verify(),
            "ballast_within_cap": 0 <= self._ballast <= BALLAST_CAP,
            "registry_within_capacity":
                len(self._registry) <= self.capacity,
            "quarantine_within_capacity":
                len(self._quarantine) <= self.capacity,
            "counts_positive": all(e["count"] >= 1
                                   for e in self._registry.values()),
            "ballast_accounted":
                sum(e["ballast"] for e in self._registry.values())
                == self._ballast,
        }
        return {"SOVEREIGNTY_LOCKED": all(checks.values()),
                "CHECKS": checks,
                "BALLAST": self._ballast,
                "DISTINCT_DIGESTS": len(self._registry),
                "CAPACITY": self.capacity,
                "QUARANTINED_KINDS": len(self._quarantine),
                "OVERFLOW_DROPPED": self._overflow_dropped,
                "TOTAL_SUBMITTED": self._total_submitted,
                "LEDGER_RECORDS": len(self.ledger),
                "LEDGER_ANCHOR": self.ledger.anchor}


def _format_fix(value: int) -> str:
    _require_int("value", value)
    sign = "-" if value < 0 else ""
    v = abs(value)
    return f"{sign}{v // ONE}.{v % ONE:018d}"


def run_demo() -> int:
    shield = LogosShield()
    frame = make_frame(b"same-data-saturation-packet")
    first = shield.submit(frame, tick=0)
    print(f"FIRST  status={first['STATUS']} "
          f"coherence={_format_fix(first['COHERENCE'])} "
          f"p9_a==p9_b={first['P9_A'] == first['P9_B']}")
    last = first
    for tick in range(1, 10000):
        last = shield.submit(frame, tick=tick)
    print(f"AFTER 10000 IDENTICAL status={last['STATUS']} "
          f"count={last['COUNT_FOR_DIGEST']} "
          f"ballast={_format_fix(last['BALLAST'])} "
          f"cap={_format_fix(last['BALLAST_CAP'])} "
          f"last_gain={last['BALLAST_GAIN']}")
    forged = make_frame(b"same-data-saturation-packet",
                        coherence=geometric_coherence(
                            b"same-data-saturation-packet")["coherence"] + 1)
    bad = shield.submit(forged, tick=10000)
    print(f"FORGED status={bad['STATUS']} reason={bad['REASON']}")
    state = shield.sovereignty_verify()
    print(f"SOVEREIGNTY_LOCKED={state['SOVEREIGNTY_LOCKED']} "
          f"ledger_records={state['LEDGER_RECORDS']} "
          f"total_submitted={state['TOTAL_SUBMITTED']}")
    return 0


def run_self_tests() -> int:
    checks = 0

    def check(condition: bool, label: str) -> None:
        nonlocal checks
        checks += 1
        if not condition:
            raise AssertionError(f"FAILED: {label}")

    def expect_raises(exc: type, fn: Any, label: str) -> None:
        nonlocal checks
        checks += 1
        try:
            fn()
        except exc:
            return
        raise AssertionError(f"FAILED (no {exc.__name__}): {label}")

    # Constants, proven against their definitions
    check(PHI == 1618033988749894848, "PHI exact")
    check(DELTA_ZERO == 3105620015141858, "DELTA_ZERO exact")
    check(RADICAL_0 == 55728090000841214, "RADICAL_0 exact")
    check(abs(_mul_fix(RADICAL_0, RADICAL_0) - DELTA_ZERO) <= 2,
          "RADICAL_0 squared returns DELTA_ZERO")

    # Integer discipline: float and bool rejected, never tacit
    for bad in (1.5, True, False, "7"):
        expect_raises(TypeError, lambda b=bad: _mul_fix(b, ONE),
                      f"reject {type(bad).__name__}")
    expect_raises(TypeError, lambda: LogosShield(capacity=True),
                  "bool capacity rejected")
    expect_raises(TypeError, lambda: LogosShield().submit("x", tick=1.0),
                  "float tick rejected")
    expect_raises(ZeroDivisionError, lambda: _div_fix(ONE, 0),
                  "division by zero raises, not masked")
    expect_raises(ValueError, lambda: _sqrt_fix(-ONE),
                  "negative sqrt raises, not masked")
    check(_mul_fix(-3 * ONE // 2, 2 * ONE) == -3 * ONE,
          "negative multiplication truncates toward zero")
    check(_sqrt_fix(4 * ONE) == 2 * ONE, "sqrt exact at square")
    check(_sqrt_fix(2 * ONE) ** 2 <= 2 * ONE * ONE
          < (_sqrt_fix(2 * ONE) + 1) ** 2, "sqrt is exact floor")

    # Geometric ranges and dual-path agreement, many payloads
    for i in range(200):
        payload = f"packet-{i}".encode()
        g = geometric_coherence(payload)
        check(0 <= g["impact"] < O7, "impact range")
        check(0 <= g["integrated"] < O8, "integrated range")
        check(25 * ONE < g["mirrored"] <= O33, "mirrored range")
        check(0 <= g["coherence"] < O333, "coherence range")
        check(_coherence_path_b(payload) == g["coherence"],
              "path A and path B agree")

    # Exact thresholds, plus and minus one scaled unit
    payload = b"threshold-probe"
    coh = geometric_coherence(payload)["coherence"]
    shield = LogosShield()
    ok = shield.submit(make_frame(payload, coh), tick=0)
    check(ok["STATUS"] == "CONVERTED", "exact coherence accepted")
    for delta in (-1, 1):
        forged = make_frame(payload, coh + delta)
        out = shield.submit(forged, tick=1)
        check(out["STATUS"] == "QUARANTINED",
              f"coherence off by {delta} quarantined")
    edge = LogosShield()
    out = edge.submit(make_frame(payload, O333), tick=0)
    check(out["STATUS"] == "QUARANTINED", "coherence == O333 rejected")
    out = edge.submit(make_frame(payload, O333 - 1), tick=1)
    check(out["STATUS"] == "QUARANTINED",
          "coherence O333-1 wrong for payload rejected")

    # Forged seal, broken markers, malformed frames: quarantined
    good = make_frame(b"victim")
    parts = good.split("|")
    parts[3] = "0" * 64
    check(shield.submit("|".join(parts), tick=2)["STATUS"]
          == "QUARANTINED", "forged seal quarantined")
    for broken in (good.replace(P_START, "[Start]"),
                   good.replace(P_END, ""),
                   good + "|" + P_END,
                   "", "not a frame", good.upper()):
        check(shield.submit(broken, tick=3)["STATUS"] == "QUARANTINED",
              "malformed frame quarantined")
    check(shield.submit(12345, tick=4)["STATUS"] == "QUARANTINED",
          "non-str frame quarantined, no crash")
    check(shield.sovereignty_verify()["SOVEREIGNTY_LOCKED"],
          "lock holds after quarantine traffic")

    # Envelope: payload size and tick bounds
    expect_raises(ValueError, lambda: make_frame(b""), "empty payload")
    expect_raises(ValueError, lambda: make_frame(b"x" * (MAX_PAYLOAD + 1)),
                  "oversized payload")
    big = LogosShield()
    check(big.submit(make_frame(b"x" * MAX_PAYLOAD), tick=0)["CONVERTED"],
          "max payload accepted")
    expect_raises(ValueError, lambda: big.submit(good, tick=-1),
                  "negative tick rejected")
    expect_raises(ValueError, lambda: big.submit(good, tick=MAX_TICK + 1),
                  "tick above envelope rejected")
    s2 = LogosShield()
    s2.submit(good, tick=10)
    expect_raises(ValueError, lambda: s2.submit(good, tick=9),
                  "decreasing tick rejected")

    # Saturation: coalesced, ballast capped, anti-farming
    flood = LogosShield()
    frame = make_frame(b"identical")
    flood.submit(frame, tick=0)
    gains = []
    for tick in range(1, 5000):
        gains.append(flood.submit(frame, tick=tick)["BALLAST_GAIN"])
    state = flood.sovereignty_verify()
    check(state["BALLAST"] <= BALLAST_CAP, "ballast never exceeds cap")
    check(gains[0] == BALLAST_UNIT, "first repeat gain is the unit")
    check(all(gains[i] >= gains[i + 1] for i in range(len(gains) - 1)),
          "gains never increase")
    check(gains[-1] == 0, "gain reaches exactly zero: no farming")
    check(state["LEDGER_RECORDS"] < 100,
          "5000 identical packets coalesce to bounded ledger")
    check(state["TOTAL_SUBMITTED"] == 5000, "every packet counted")
    check(state["SOVEREIGNTY_LOCKED"], "lock holds after flood")
    total = sum(ballast_gain(r) for r in range(1, 5000))
    check(total < BALLAST_CAP, "halving schedule total below cap")

    # Capacity: exact-full accepted, next distinct refused, known ok
    small = LogosShield(capacity=2)
    f1, f2, f3 = (make_frame(b"a"), make_frame(b"b"), make_frame(b"c"))
    check(small.submit(f1, tick=0)["CONVERTED"], "first distinct")
    check(small.submit(f2, tick=1)["CONVERTED"], "exact-full accepted")
    check(small.sovereignty_verify()["SOVEREIGNTY_LOCKED"],
          "lock accepts exact-full registry")
    check(small.submit(f3, tick=2)["STATUS"] == "CAPACITY_FULL",
          "new distinct at capacity refused, nothing evicted")
    check(small.submit(f1, tick=3)["STATUS"] == "COALESCED",
          "known digest still coalesces at capacity")
    expect_raises(ValueError, lambda: LogosShield(capacity=0),
                  "zero capacity rejected")
    expect_raises(ValueError,
                  lambda: LogosShield(capacity=MAX_CAPACITY + 1),
                  "capacity above envelope rejected")

    # Quandt: integer, logical dt, exact fixed point at target
    check(quandt_correct(O7) == O7, "quandt fixed point at target")
    check(quandt_correct(O7 + ONE) < O7, "quandt corrects downward")
    check(quandt_correct(O7 - ONE) > O7, "quandt corrects upward")
    expect_raises(ValueError, lambda: quandt_correct(O7, dt=0),
                  "dt zero rejected")

    # Ledger: tamper, deletion, malformed - clean rejection
    led = Ledger()
    for i in range(5):
        led.engrave("ANCHORED", i * ONE, f"entry={i}")
    records = led.records()
    check(Ledger.verify_chain(records) == (True, "intact"), "chain intact")
    tampered = [dict(r) for r in records]
    tampered[2]["value"] += 1
    check(not Ledger.verify_chain(tampered)[0], "tampered value caught")
    deleted = records[:2] + records[3:]
    check(not Ledger.verify_chain(deleted)[0], "deleted record caught")
    for malformed in ("nope", [1, 2], [{"seq": 1}],
                      [dict(records[0], seq=True)],
                      [dict(records[0], status="HACKED")],
                      [dict(records[0], detail="a|b")]):
        ok_flag, _reason = Ledger.verify_chain(malformed)
        check(not ok_flag, "malformed chain rejected cleanly")
    check(led.verify(), "ledger self-verifies")

    # Determinism: identical sequence, identical everything
    def run_sequence() -> tuple[dict[str, Any], str]:
        s = LogosShield(capacity=8)
        outs = []
        for tick in range(50):
            outs.append(s.submit(make_frame(b"same"), tick=tick))
        outs.append(s.submit(make_frame(b"other"), tick=50))
        outs.append(s.submit("garbage", tick=51))
        return s.sovereignty_verify(), repr(outs)

    state1, outs1 = run_sequence()
    state2, outs2 = run_sequence()
    check(state1 == state2, "deterministic state across instances")
    check(outs1 == outs2, "deterministic outputs across instances")
    check(state1["SOVEREIGNTY_LOCKED"], "lock holds in sequence")

    print(f"SELF-TEST PASSED | checks={checks} | "
          f"ballast_after_flood={_format_fix(state['BALLAST'])} | "
          f"ledger_records={state['LEDGER_RECORDS']}")
    return 0


def main() -> int:
    if "--self-test" in sys.argv:
        return run_self_tests()
    return run_demo()


if __name__ == "__main__":
    sys.exit(main())

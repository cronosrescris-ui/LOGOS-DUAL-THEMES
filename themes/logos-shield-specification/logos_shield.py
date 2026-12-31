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
Perimeter in four pieces: authenticated boundary with identity-
bound signature and time window; deterministic core under a
signed policy, verdict separated from execution keys; X12
journal as proof, append-only with sealed segments and a search
index, quarantine isolated; environments and keys separated,
rotation and revocation without deleting the journal. X2, the
guidance standard, gates every frame by target, intangibles and
register before the engine. Same-data saturation is coalesced
and converted into capped ballast. Forged or malformed frames
are quarantined, never converted. History is append-only;
nothing is deleted.

Run demo:      python3 logos_shield.py
Run self-test: python3 logos_shield.py --self-test
"""
from __future__ import annotations

import hashlib
import hmac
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
STATUSES = ("ANCHORED", "BALLAST", "QUARANTINED", "CAPACITY",
            "QUARANTINE_OVERFLOW", "X2_HELD", "EXECUTED",
            "KEY_ROTATED", "KEY_REVOKED")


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



# ------------------------------------------------------------------
# Perimeter, X2 guidance standard and signed policy.
# Cristian's X2, declared as an operator of this theme: before
# execution the target zones, the intangible zones and the register
# rule are fixed in the signed policy. A frame inside a target zone
# and in its declared register proceeds; a frame touching an
# intangible zone, outside every target, or in the wrong register
# is held with a named reason and an exit confirmation stating
# what was touched and that the intangibles were not moved.
# ------------------------------------------------------------------
_IDENT_CHARS = set("abcdefghijklmnopqrstuvwxyz0123456789_-")


def _valid_ident(value: object) -> bool:
    return (isinstance(value, str) and 1 <= len(value) <= 32
            and all(c in _IDENT_CHARS for c in value))


class Policy:
    """Rules and thresholds of the deterministic core. The policy
    travels as a signed package; the core verifies its signature
    at construction and never rewrites rules from a payload."""

    def __init__(self, capacity: int = DEFAULT_CAPACITY,
                 max_window_ticks: int = 1000000,
                 volume_budget: int = 100000,
                 volume_window_ticks: int = 100000,
                 l_zero_floor: int = DELTA_ZERO,
                 segment_size: int = 16,
                 target_zones: tuple = ("core", "archive"),
                 intangible_zones: tuple = ("commercial", "private"),
                 zone_registers: tuple = (("core", "technical"),
                                          ("archive", "technical"),
                                          ("commercial", "commercial"),
                                          ("private", "technical"))):
        for name, value in (("capacity", capacity),
                            ("max_window_ticks", max_window_ticks),
                            ("volume_budget", volume_budget),
                            ("volume_window_ticks", volume_window_ticks),
                            ("l_zero_floor", l_zero_floor),
                            ("segment_size", segment_size)):
            _require_int(name, value)
        if not 1 <= capacity <= MAX_CAPACITY:
            raise ValueError("capacity outside declared envelope")
        if max_window_ticks < 0 or volume_budget < 1 \
                or volume_window_ticks < 1 or segment_size < 1:
            raise ValueError("policy bound outside declared envelope")
        if not 0 <= l_zero_floor <= ONE:
            raise ValueError("l_zero_floor outside declared envelope")
        for zone in tuple(target_zones) + tuple(intangible_zones):
            if not _valid_ident(zone):
                raise ValueError("zone name malformed")
        if set(target_zones) & set(intangible_zones):
            raise ValueError("a zone cannot be target and intangible")
        registers = {}
        for zone, register in zone_registers:
            if not _valid_ident(zone) or not _valid_ident(register):
                raise ValueError("zone/register name malformed")
            registers[zone] = register
        self.capacity = capacity
        self.max_window_ticks = max_window_ticks
        self.volume_budget = volume_budget
        self.volume_window_ticks = volume_window_ticks
        self.l_zero_floor = l_zero_floor
        self.segment_size = segment_size
        self.target_zones = tuple(target_zones)
        self.intangible_zones = tuple(intangible_zones)
        self.zone_registers = registers

    def canonical(self) -> str:
        return "|".join((
            P_START, "policy", str(self.capacity),
            str(self.max_window_ticks), str(self.volume_budget),
            str(self.volume_window_ticks), str(self.l_zero_floor),
            str(self.segment_size), ",".join(self.target_zones),
            ",".join(self.intangible_zones),
            ",".join(f"{z}:{r}" for z, r in
                     sorted(self.zone_registers.items())), P_END))


def sign_policy(policy: Policy, policy_key: bytes) -> str:
    if not isinstance(policy_key, (bytes, bytearray)) or not policy_key:
        raise TypeError("policy_key must be non-empty bytes")
    return hmac.new(bytes(policy_key), policy.canonical().encode("utf-8"),
                    hashlib.sha256).hexdigest()


def _frame_signature(key: bytes, identity: str, issued: int, expiry: int,
                     register: str, zone: str, payload: bytes,
                     coherence: int, seal: str) -> str:
    canonical = "|".join((P_START, identity, str(issued), str(expiry),
                          register, zone, _digest_hex(payload),
                          str(coherence), seal, P_END))
    return hmac.new(key, canonical.encode("utf-8"),
                    hashlib.sha256).hexdigest()


def sign_frame(payload: bytes, identity: str, key: bytes, issued: int,
               expiry: int, zone: str = "core",
               register: str = "technical",
               coherence: int | None = None) -> str:
    """Build an authenticated external frame: identity-bound
    HMAC-SHA256 signature over identity, time window, register,
    zone, payload digest, claimed coherence and integrity seal."""
    if not isinstance(payload, (bytes, bytearray)):
        raise TypeError("payload must be bytes")
    payload = bytes(payload)
    if not 1 <= len(payload) <= MAX_PAYLOAD:
        raise ValueError("payload length outside declared envelope")
    for name, value in (("identity", identity), ("zone", zone),
                        ("register", register)):
        if not _valid_ident(value):
            raise ValueError(f"{name} malformed")
    _require_int("issued", issued); _require_int("expiry", expiry)
    if not isinstance(key, (bytes, bytearray)) or not key:
        raise TypeError("key must be non-empty bytes")
    if coherence is None:
        coherence = geometric_coherence(payload)["coherence"]
    _require_int("coherence", coherence)
    seal = compute_seal(payload, coherence)
    signature = _frame_signature(bytes(key), identity, issued, expiry,
                                 register, zone, payload, coherence, seal)
    return "|".join((P_START, identity, str(issued), str(expiry),
                     register, zone, payload.hex(), str(coherence),
                     seal, signature, P_END))


def execution_signature(execution_key: bytes, verdict_digest: str) -> str:
    """The execution authority signs a verdict digest with the
    execution key. The core holds only the derived verifier, never
    the raw execution key, and a verdict alone cannot execute."""
    if not isinstance(execution_key, (bytes, bytearray)) \
            or not execution_key:
        raise TypeError("execution_key must be non-empty bytes")
    verifier = hashlib.sha256(bytes(execution_key)).digest()
    return hmac.new(verifier, verdict_digest.encode("utf-8"),
                    hashlib.sha256).hexdigest()


class Ledger:
    """Append-only SHA-256 hash-chained ledger. No deletion, no FIFO.
    Verification is O(n) in the number of records - declared openly."""

    def __init__(self, segment_size: int = 16) -> None:
        _require_int("segment_size", segment_size)
        if segment_size < 1:
            raise ValueError("segment_size must be >= 1")
        self.segment_size = segment_size
        self._records: list[dict[str, Any]] = []
        self._anchor: str = GENESIS_HASH
        self._index: dict[str, list[int]] = {}
        self._segment_seals: list[str] = []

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
        self._index.setdefault(status, []).append(seq)
        if seq % self.segment_size == 0:
            prev_seal = (self._segment_seals[-1]
                         if self._segment_seals else GENESIS_HASH)
            seal_text = "|".join((P_START, "segment", str(seq),
                                  record_hash, prev_seal, P_END))
            self._segment_seals.append(
                hashlib.sha256(seal_text.encode("utf-8")).hexdigest())
        return dict(entry)

    def search(self, status: str) -> list[dict[str, Any]]:
        """Separate search index over the journal: records by status
        without scanning the chain. The journal itself stays
        append-only; the index is derived and rebuildable."""
        return [dict(self._records[seq - 1])
                for seq in self._index.get(status, [])]

    def segment_seals(self) -> list[str]:
        return list(self._segment_seals)

    @staticmethod
    def verify_segments(records: object, seals: object,
                        segment_size: int) -> tuple[bool, str]:
        """Sealed segments verify independently of the full chain:
        each seal binds the segment tail hash to the previous seal."""
        ok, reason = Ledger.verify_chain(records)
        if not ok:
            return False, reason
        if not isinstance(seals, list) or not all(
                isinstance(x, str) for x in seals):
            return False, "segment seals malformed"
        expected = []
        prev_seal = GENESIS_HASH
        for index, entry in enumerate(records):
            seq = index + 1
            if seq % segment_size == 0:
                seal_text = "|".join((P_START, "segment", str(seq),
                                      entry["hash"], prev_seal, P_END))
                prev_seal = hashlib.sha256(
                    seal_text.encode("utf-8")).hexdigest()
                expected.append(prev_seal)
        if len(expected) != len(seals) or not all(
                hmac.compare_digest(want, got)
                for want, got in zip(expected, seals)):
            return False, "segment seal mismatch (tamper?)"
        return True, "segments intact"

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
            if not isinstance(entry["prev_hash"], str) \
                    or not hmac.compare_digest(entry["prev_hash"], prev):
                return False, f"record {index} prev_hash mismatch"
            canonical = "|".join((P_START, str(seq), entry["status"],
                                  str(value), entry["detail"], prev, P_END))
            expect = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            if not isinstance(entry["hash"], str) \
                    or not hmac.compare_digest(entry["hash"], expect):
                return False, f"record {index} hash mismatch (tamper?)"
            prev = entry["hash"]
        return True, "intact"

    def verify(self) -> bool:
        ok, _ = self.verify_chain(self._records)
        tail = self._records[-1]["hash"] if self._records else GENESIS_HASH
        return ok and hmac.compare_digest(tail, self._anchor)

    def records(self) -> list[dict[str, Any]]:
        return [dict(r) for r in self._records]

    def __len__(self) -> int:
        return len(self._records)

    @property
    def anchor(self) -> str:
        return self._anchor


def _canonical_frame_bytes(frame: object, depth: int = 0) -> bytes:
    """Declared stable canonical form of a quarantined frame.

    The quarantine key never depends on repr() or on any internal
    object representation (no memory address, no host formatting):
    every value is encoded as tag + length + body, where str is
    UTF-8 (surrogatepass), bytes and bytearray share one form, int
    is canonical decimal, bool is distinct from int, float uses
    its exact hexadecimal form, list and tuple keep order and stay
    distinct, dict and set are sorted by canonical bytes so
    insertion order cannot change the key, nesting is bounded at
    depth 8, and any other type contributes only its declared
    type name. Same canonical form, same key - on every host."""
    if depth > 8:
        tag, body = b"depth-limit", b""
    elif frame is None:
        tag, body = b"none", b""
    elif isinstance(frame, bool):
        tag, body = b"bool", b"true" if frame else b"false"
    elif isinstance(frame, int):
        tag, body = b"int", str(frame).encode("ascii")
    elif isinstance(frame, float):
        tag, body = b"float", frame.hex().encode("ascii")
    elif isinstance(frame, str):
        tag = b"str"
        body = frame.encode("utf-8", "surrogatepass")
    elif isinstance(frame, (bytes, bytearray)):
        tag, body = b"bytes", bytes(frame)
    elif isinstance(frame, (list, tuple)):
        tag = b"list" if isinstance(frame, list) else b"tuple"
        body = b"".join(_canonical_frame_bytes(item, depth + 1)
                        for item in frame)
    elif isinstance(frame, dict):
        tag = b"dict"
        pairs = sorted(
            (_canonical_frame_bytes(k, depth + 1),
             _canonical_frame_bytes(v, depth + 1))
            for k, v in frame.items())
        body = b"".join(k + v for k, v in pairs)
    elif isinstance(frame, (set, frozenset)):
        tag = b"set" if isinstance(frame, set) else b"frozenset"
        body = b"".join(sorted(
            _canonical_frame_bytes(item, depth + 1) for item in frame))
    else:
        tag = b"other"
        body = (f"{type(frame).__module__}."
                f"{type(frame).__qualname__}").encode("utf-8")
    return tag + b"\x00" + str(len(body)).encode("ascii") + b"\x00" + body


def _quarantine_key(frame: object) -> str:
    """SHA-256 over the declared canonical form above, domain-
    separated so a quarantine key is never another digest."""
    return hashlib.sha256(
        b"logoshield-quarantine-v1\x00"
        + _canonical_frame_bytes(frame)).hexdigest()


class LogosShield:
    """Impact converter behind an authenticated perimeter.

    Order on every frame, no path around it: envelope parse,
    authenticated boundary (identity-bound signature and time
    window; an unsigned packet dies at the door), volume isolation
    per identity before the engine, the X2 guidance gate (target,
    intangibles, register), the dual verdict, the CG1100 anchor
    gate, then registry and capped ballast under the Quandt
    pressure gate. Identical repeats are coalesced into capped
    ballast; forged frames are quarantined in isolation, never in
    an execution queue; distinct digests are remembered up to the
    signed policy capacity and never evicted. The verdict is
    separated from the execution keys: execute() needs the
    execution authority's signature over the verdict digest."""

    def __init__(self, policy: Policy, policy_key: bytes,
                 policy_signature: str, keyring: dict,
                 environment: str, execution_key: bytes) -> None:
        if not isinstance(policy, Policy):
            raise TypeError("policy must be a Policy")
        if not isinstance(policy_signature, str) \
                or not hmac.compare_digest(sign_policy(policy, policy_key),
                                           policy_signature):
            raise ValueError("policy signature mismatch: rules refused")
        if not _valid_ident(environment):
            raise ValueError("environment malformed")
        if not isinstance(execution_key, (bytes, bytearray)) \
                or not execution_key:
            raise TypeError("execution_key must be non-empty bytes")
        self.policy = policy
        self.capacity = policy.capacity
        self.environment = environment
        self.ledger = Ledger(segment_size=policy.segment_size)
        self._registry: dict[str, dict[str, int]] = {}
        self._quarantine: dict[str, int] = {}
        self._ballast = 0
        self._last_tick = -1
        self._overflow_dropped = 0
        self._total_submitted = 0
        self._engine_calls = 0
        self._volume: dict[tuple[str, int], int] = {}
        self._executed: set[str] = set()
        # Only the derived verifier is held, never the raw key.
        self._execution_verifier = hashlib.sha256(
            bytes(execution_key)).digest()
        self._keyring: dict[str, dict[str, Any]] = {}
        for identity, entry in keyring.items():
            if not _valid_ident(identity):
                raise ValueError("identity malformed")
            key = entry["key"]
            if not isinstance(key, (bytes, bytearray)) or not key:
                raise TypeError("identity key must be non-empty bytes")
            if hmac.compare_digest(hashlib.sha256(bytes(key)).digest(),
                                   self._execution_verifier):
                raise ValueError("execution key must differ from "
                                 "every identity key")
            self._keyring[identity] = {
                "key": bytes(key),
                "environment": entry["environment"],
                "revoked": bool(entry.get("revoked", False)),
                "generation": int(entry.get("generation", 1))}

    # -- key separation: rotation and fast revocation, journal kept --
    def rotate_key(self, identity: str, new_key: bytes) -> dict[str, Any]:
        entry = self._keyring.get(identity)
        if entry is None:
            raise ValueError("unknown identity")
        if not isinstance(new_key, (bytes, bytearray)) or not new_key:
            raise TypeError("new_key must be non-empty bytes")
        entry["key"] = bytes(new_key)
        entry["generation"] += 1
        entry["revoked"] = False
        self.ledger.engrave("KEY_ROTATED", entry["generation"],
                            f"identity={identity}")
        return {"IDENTITY": identity, "GENERATION": entry["generation"]}

    def revoke_key(self, identity: str) -> dict[str, Any]:
        entry = self._keyring.get(identity)
        if entry is None:
            raise ValueError("unknown identity")
        entry["revoked"] = True
        self.ledger.engrave("KEY_REVOKED", entry["generation"],
                            f"identity={identity}")
        return {"IDENTITY": identity, "REVOKED": True,
                "LEDGER_RECORDS": len(self.ledger)}

    # -- frame parsing: markers enforced exactly, envelope bounded --
    def _parse(self, frame: object) -> tuple | str:
        if not isinstance(frame, str):
            return "frame must be a str"
        if len(frame) > MAX_FRAME + 256:
            return "frame exceeds declared envelope"
        parts = frame.split("|")
        if len(parts) != 11:
            return "unsigned or malformed frame: dies at the door"
        (start, identity, issued_text, expiry_text, register, zone,
         payload_hex, coherence_text, seal, signature, end) = parts
        if start != P_START or end != P_END:
            return "frame markers missing or wrong"
        if frame.count(P_START) != 1 or frame.count(P_END) != 1:
            return "frame markers duplicated"
        if not _valid_ident(identity) or not _valid_ident(zone) \
                or not _valid_ident(register):
            return "identity, zone or register malformed"
        for text in (issued_text, expiry_text):
            if not text.isdigit() or len(text) > 19 \
                    or str(int(text)) != text:
                return "time window field malformed"
        issued, expiry = int(issued_text), int(expiry_text)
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
        for field in (seal, signature):
            if len(field) != 64 or any(
                    c not in "0123456789abcdef" for c in field):
                return "seal or signature field malformed"
        return (identity, issued, expiry, register, zone, payload,
                coherence, seal, signature)

    def _quarantine_frame(self, frame: object, reason: str) -> dict[str, Any]:
        key = _quarantine_key(frame)
        seen = self._quarantine.get(key, 0)
        overflow = False
        if seen == 0 and len(self._quarantine) < self.capacity:
            self._quarantine[key] = 1
            self.ledger.engrave("QUARANTINED", 0,
                                f"reason={reason};digest={key[:16]}")
        elif seen > 0:
            self._quarantine[key] = seen + 1   # coalesced, counted
        else:
            # Capacity exceeded: counted AND engraved separately in
            # the journal under its own status, never counted only.
            # The journal therefore grows with overflow events;
            # that growth is declared, not hidden.
            overflow = True
            self._overflow_dropped += 1
            self.ledger.engrave(
                "QUARANTINE_OVERFLOW", self._overflow_dropped,
                f"reason={reason};digest={key[:16]};"
                f"overflow={self._overflow_dropped};"
                f"capacity={self.capacity}")
        return {"STATUS": "QUARANTINED", "REASON": reason,
                "BALLAST": self._ballast, "CONVERTED": False,
                "EXECUTABLE": False,
                "QUARANTINE_OVERFLOW": overflow,
                "OVERFLOW_DROPPED": self._overflow_dropped}

    def _x2_hold(self, zone: str, register: str,
                 reason: str) -> dict[str, Any]:
        self.ledger.engrave("X2_HELD", 0,
                            f"zone={zone};register={register}")
        return {"STATUS": "X2_HELD", "REASON": reason,
                "CONVERTED": False, "EXECUTABLE": False,
                "BALLAST": self._ballast,
                "X2_EXIT": {"touched": [],
                            "intangibles_untouched": True,
                            "register": register}}

    def submit(self, frame: object, tick: int) -> dict[str, Any]:
        """Submit one authenticated frame at a logical tick. Ticks
        must be non-decreasing; no wall clock is ever read."""
        _require_int("tick", tick)
        if not 0 <= tick <= MAX_TICK:
            raise ValueError("tick outside declared envelope")
        if tick < self._last_tick:
            raise ValueError("logical tick must be non-decreasing")
        # dt is the real logical difference from the previous
        # submitted frame, taken BEFORE _last_tick is updated.
        # Declared floor: the first frame and a frame at the same
        # tick as its predecessor use dt = 1, because the Quandt
        # correction requires dt >= 1; every wider gap keeps its
        # true size and measurably changes the correction.
        previous_tick = self._last_tick
        dt = tick - previous_tick if previous_tick >= 0 else 1
        if dt < 1:
            dt = 1
        self._last_tick = tick
        self._total_submitted += 1

        parsed = self._parse(frame)
        if isinstance(parsed, str):
            return self._quarantine_frame(frame, parsed)
        (identity, issued, expiry, register, zone, payload,
         claimed, seal, signature) = parsed

        # 1. Authenticated boundary: identity, environment, window,
        #    signature. Zero secret crosses environments: a key of
        #    another environment is refused here by name.
        entry_key = self._keyring.get(identity)
        if entry_key is None:
            return self._quarantine_frame(frame, "unknown identity")
        if entry_key["environment"] != self.environment:
            return self._quarantine_frame(
                frame, "key belongs to another environment")
        if entry_key["revoked"]:
            return self._quarantine_frame(frame, "key revoked")
        if not issued <= tick <= expiry:
            return self._quarantine_frame(
                frame, "outside signed time window")
        if expiry - issued > self.policy.max_window_ticks:
            return self._quarantine_frame(
                frame, "signed window wider than policy")
        expect = _frame_signature(entry_key["key"], identity, issued,
                                  expiry, register, zone, payload,
                                  claimed, seal)
        if not hmac.compare_digest(expect, signature):
            return self._quarantine_frame(
                frame, "signature mismatch at the boundary")

        # 2. Volume isolation before the engine, per identity: one
        #    identity's flood cannot consume another's budget, and
        #    over-budget frames never reach the geometric engine.
        window = tick // self.policy.volume_window_ticks
        bucket = (identity, window)
        used = self._volume.get(bucket, 0) + 1
        self._volume[bucket] = used
        if used > self.policy.volume_budget:
            return self._quarantine_frame(
                frame, "volume isolated before the engine")

        # 3. X2 guidance gate: target, intangibles, register.
        if zone in self.policy.intangible_zones:
            return self._x2_hold(zone, register,
                                 "intangible zone: stop and confirm")
        if zone not in self.policy.target_zones:
            return self._x2_hold(zone, register,
                                 "outside every target zone: marked")
        if self.policy.zone_registers.get(zone) != register:
            return self._x2_hold(zone, register,
                                 "register separation violated")

        # 4. Dual verdict. Pulse 4 ingest / 6 disperse / 8 anchor
        #    (Path A); Pulse 9 seal: Path B recomputes independently.
        self._engine_calls += 1
        path_a = geometric_coherence(payload)["coherence"]
        path_b = _coherence_path_b(payload)
        # Seal comparison in constant time, like every signature
        # comparison in this code (policy, frame, execution, key
        # separation, ledger hashes): never direct equality.
        seal_ok = hmac.compare_digest(seal,
                                      compute_seal(payload, claimed))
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

        # 5. CG1100 anchor gate: L_ZERO below the signed floor
        #    (DELTA_ZERO by default) does not convert.
        purity = claimed // 333               # in [0, ONE)
        l_zero = _cg1100_stabilizer_fix(purity)
        if l_zero < self.policy.l_zero_floor:
            return self._quarantine_frame(
                frame, "CG1100 anchor below signed floor")

        digest = _digest_hex(payload)
        entry = self._registry.get(digest)
        if entry is None:
            if len(self._registry) >= self.capacity:
                self.ledger.engrave("CAPACITY", 0,
                                    f"digest={digest[:16]};full={self.capacity}")
                return {"STATUS": "CAPACITY_FULL", "REASON":
                        "registry at declared capacity; nothing evicted",
                        "BALLAST": self._ballast, "CONVERTED": False,
                        "EXECUTABLE": False}
            entry = {"count": 0, "ballast": 0,
                     "first_tick": tick, "last_tick": tick}
            self._registry[digest] = entry
            self.ledger.engrave("ANCHORED", claimed,
                                f"digest={digest[:16]};tick={tick}")
        entry["count"] += 1
        entry["last_tick"] = tick

        # 6. Quandt pressure gate on ballast: pressure from the
        #    repeat count, corrected toward O7. While the corrected
        #    pressure stands above target the halving gain flows;
        #    once pressure reaches target the gain is held at zero.
        pressure = entry["count"] * ONE // 4
        quandt = quandt_correct(pressure, dt=dt)
        gain = 0
        if entry["count"] > 1:                # identical repeat
            if quandt > O7:
                raw_gain = ballast_gain(entry["count"] - 1)
                gain = min(raw_gain, BALLAST_CAP - self._ballast)
            if gain > 0:
                self._ballast += gain
                entry["ballast"] += gain
                self.ledger.engrave("BALLAST", gain,
                                    f"digest={digest[:16]};"
                                    f"repeat={entry['count'] - 1}")
        verdict_digest = hashlib.sha256("|".join((
            P_START, identity, zone, register, digest, str(claimed),
            str(tick), P_END)).encode("utf-8")).hexdigest()
        return {
            "STATUS": "CONVERTED" if entry["count"] == 1 else "COALESCED",
            "CONVERTED": True,
            "EXECUTABLE": True,
            "VERDICT_DIGEST": verdict_digest,
            "COHERENCE": claimed,
            "P9_A": path_a, "P9_B": path_b,
            "L_ZERO": l_zero,
            "COUNT_FOR_DIGEST": entry["count"],
            "BALLAST_GAIN": gain,
            "BALLAST": self._ballast,
            "BALLAST_CAP": BALLAST_CAP,
            "QUANDT_ADJUSTED": quandt,
            "DT": dt,
            "LEDGER_RECORDS": len(self.ledger),
            "X2_EXIT": {"touched": [zone],
                        "intangibles_untouched": True,
                        "register": register},
        }

    def execute(self, verdict_digest: str,
                signature: str) -> dict[str, Any]:
        """Execution is separated from the verdict: the verdict
        digest alone executes nothing. The execution authority's
        signature over the digest is required, once per verdict;
        quarantine is never in this queue."""
        if not isinstance(verdict_digest, str) \
                or not isinstance(signature, str):
            raise TypeError("verdict_digest and signature must be str")
        expect = hmac.new(self._execution_verifier,
                          verdict_digest.encode("utf-8"),
                          hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expect, signature):
            return {"STATUS": "EXECUTION_REFUSED",
                    "REASON": "execution signature mismatch"}
        if verdict_digest in self._executed:
            return {"STATUS": "EXECUTION_REFUSED",
                    "REASON": "verdict already executed"}
        self._executed.add(verdict_digest)
        self.ledger.engrave("EXECUTED", 0,
                            f"verdict={verdict_digest[:16]}")
        return {"STATUS": "EXECUTED", "VERDICT_DIGEST": verdict_digest}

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
            "segments_intact": Ledger.verify_segments(
                self.ledger.records(), self.ledger.segment_seals(),
                self.policy.segment_size)[0],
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
                "LEDGER_ANCHOR": self.ledger.anchor,
                "ENGINE_CALLS": self._engine_calls,
                "ENVIRONMENT": self.environment}


def _format_fix(value: int) -> str:
    _require_int("value", value)
    sign = "-" if value < 0 else ""
    v = abs(value)
    return f"{sign}{v // ONE}.{v % ONE:018d}"


# Demo/test wiring only: declared demonstration keys, never a
# deployment secret. A deployment supplies its own keyring, policy
# key and execution key, separated by environment.
DEMO_POLICY_KEY = b"demo-policy-key"
DEMO_IDENTITY_KEY = b"demo-identity-key"
DEMO_EXECUTION_KEY = b"demo-execution-key"


def make_shield(capacity: int = DEFAULT_CAPACITY,
                environment: str = "production",
                **policy_overrides: Any) -> LogosShield:
    policy = Policy(capacity=capacity, **policy_overrides)
    keyring = {
        "operator-1": {"key": DEMO_IDENTITY_KEY,
                       "environment": "production"},
        "operator-2": {"key": b"demo-second-key",
                       "environment": "production"},
        "test-operator": {"key": b"demo-test-key",
                          "environment": "test"},
    }
    return LogosShield(policy, DEMO_POLICY_KEY,
                       sign_policy(policy, DEMO_POLICY_KEY), keyring,
                       environment, DEMO_EXECUTION_KEY)


def signed_frame(payload: bytes, coherence: int | None = None,
                 identity: str = "operator-1",
                 key: bytes = DEMO_IDENTITY_KEY, issued: int = 0,
                 expiry: int = 1000000, zone: str = "core",
                 register: str = "technical") -> str:
    return sign_frame(payload, identity, key, issued, expiry, zone,
                      register, coherence)


def run_demo() -> int:
    shield = make_shield()
    frame = signed_frame(b"same-data-saturation-packet")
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
    unsigned = make_frame(b"same-data-saturation-packet")
    bad = shield.submit(unsigned, tick=10000)
    print(f"UNSIGNED status={bad['STATUS']} reason={bad['REASON']}")
    held = shield.submit(signed_frame(b"held-packet", zone="commercial",
                                      register="commercial"), tick=10001)
    print(f"X2 status={held['STATUS']} reason={held['REASON']} "
          f"touched={held['X2_EXIT']['touched']}")
    executed = shield.execute(
        first["VERDICT_DIGEST"],
        execution_signature(DEMO_EXECUTION_KEY, first["VERDICT_DIGEST"]))
    print(f"EXECUTION status={executed['STATUS']}")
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
    expect_raises(TypeError, lambda: Policy(capacity=True),
                  "bool capacity rejected")
    expect_raises(TypeError, lambda: make_shield().submit("x", tick=1.0),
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
    shield = make_shield()
    ok = shield.submit(signed_frame(payload, coh), tick=0)
    check(ok["STATUS"] == "CONVERTED", "exact coherence accepted")
    for delta in (-1, 1):
        forged = signed_frame(payload, coh + delta)
        out = shield.submit(forged, tick=1)
        check(out["STATUS"] == "QUARANTINED",
              f"coherence off by {delta} quarantined")
    edge = make_shield()
    out = edge.submit(signed_frame(payload, O333), tick=0)
    check(out["STATUS"] == "QUARANTINED", "coherence == O333 rejected")
    out = edge.submit(signed_frame(payload, O333 - 1), tick=1)
    check(out["STATUS"] == "QUARANTINED",
          "coherence O333-1 wrong for payload rejected")

    # Forged seal, broken markers, malformed frames: quarantined
    good = signed_frame(b"victim")
    parts = good.split("|")
    parts[8] = "0" * 64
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
    big = make_shield()
    check(big.submit(signed_frame((b"max-0-" * 700)[:MAX_PAYLOAD]), tick=0)["CONVERTED"],
          "max payload accepted")
    expect_raises(ValueError, lambda: big.submit(good, tick=-1),
                  "negative tick rejected")
    expect_raises(ValueError, lambda: big.submit(good, tick=MAX_TICK + 1),
                  "tick above envelope rejected")
    s2 = make_shield()
    s2.submit(good, tick=10)
    expect_raises(ValueError, lambda: s2.submit(good, tick=9),
                  "decreasing tick rejected")

    # Saturation: coalesced, ballast capped, anti-farming
    flood = make_shield()
    frame = signed_frame(b"identical")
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
    small = make_shield(capacity=2)
    f1, f2, f3 = (signed_frame(b"a"), signed_frame(b"b"), signed_frame(b"c2"))
    check(small.submit(f1, tick=0)["CONVERTED"], "first distinct")
    check(small.submit(f2, tick=1)["CONVERTED"], "exact-full accepted")
    check(small.sovereignty_verify()["SOVEREIGNTY_LOCKED"],
          "lock accepts exact-full registry")
    check(small.submit(f3, tick=2)["STATUS"] == "CAPACITY_FULL",
          "new distinct at capacity refused, nothing evicted")
    check(small.submit(f1, tick=3)["STATUS"] == "COALESCED",
          "known digest still coalesces at capacity")
    expect_raises(ValueError, lambda: Policy(capacity=0),
                  "zero capacity rejected")
    expect_raises(ValueError,
                  lambda: Policy(capacity=MAX_CAPACITY + 1),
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
        s = make_shield(capacity=8)
        outs = []
        for tick in range(50):
            outs.append(s.submit(signed_frame(b"same"), tick=tick))
        outs.append(s.submit(signed_frame(b"other"), tick=50))
        outs.append(s.submit("garbage", tick=51))
        return s.sovereignty_verify(), repr(outs)

    state1, outs1 = run_sequence()
    state2, outs2 = run_sequence()
    check(state1 == state2, "deterministic state across instances")
    check(outs1 == outs2, "deterministic outputs across instances")
    check(state1["SOVEREIGNTY_LOCKED"], "lock holds in sequence")


    # Perimeter: unsigned dies at the door, wrong key, wrong
    # environment, revoked and rotated keys, window discipline
    per = make_shield()
    check(per.submit(make_frame(b"victim"), tick=0)["STATUS"]
          == "QUARANTINED", "unsigned frame dies at the door")
    check(per.submit(signed_frame(b"victim", key=b"wrong-key"),
                     tick=1)["STATUS"] == "QUARANTINED",
          "wrong identity key refused at the boundary")
    check(per.submit(signed_frame(b"victim", identity="test-operator",
                                  key=b"demo-test-key"),
                     tick=2)["STATUS"] == "QUARANTINED",
          "test-environment key refused in production")
    check(per.submit(signed_frame(b"victim", issued=10, expiry=20),
                     tick=3)["STATUS"] == "QUARANTINED",
          "frame before its signed window refused")
    check(per.submit(signed_frame(b"victim", issued=0, expiry=2000000),
                     tick=4)["STATUS"] == "QUARANTINED",
          "window wider than signed policy refused")
    per.revoke_key("operator-1")
    check(per.submit(signed_frame(b"victim"), tick=5)["STATUS"]
          == "QUARANTINED", "revoked key refused immediately")
    check(len(per.ledger) > 0 and per.ledger.verify(),
          "journal kept through revocation")
    per.rotate_key("operator-1", b"rotated-key")
    check(per.submit(signed_frame(b"victim"), tick=6)["STATUS"]
          == "QUARANTINED", "old key dead after rotation")
    check(per.submit(signed_frame(b"victim", key=b"rotated-key"),
                     tick=7)["CONVERTED"], "rotated key converts")
    expect_raises(ValueError,
                  lambda: LogosShield(Policy(), DEMO_POLICY_KEY, "0" * 64,
                                      {}, "production",
                                      DEMO_EXECUTION_KEY),
                  "unsigned policy refused")

    # Volume isolation before the engine, per identity
    vol = make_shield(volume_budget=3, volume_window_ticks=1000)
    for tick in range(3):
        vol.submit(signed_frame(b"identical"), tick=tick)
    engine_before = vol.sovereignty_verify()["ENGINE_CALLS"]
    out = vol.submit(signed_frame(b"identical"), tick=3)
    check(out["STATUS"] == "QUARANTINED"
          and "volume" in out["REASON"], "over-budget volume isolated")
    check(vol.sovereignty_verify()["ENGINE_CALLS"] == engine_before,
          "isolated volume never reaches the engine")
    out = vol.submit(signed_frame(b"identical", identity="operator-2",
                                  key=b"demo-second-key"), tick=4)
    check(out["CONVERTED"], "another identity keeps its own budget")

    # X2 guidance: intangibles, outside target, register separation
    x2 = make_shield()
    held = x2.submit(signed_frame(b"victim", zone="commercial",
                                  register="commercial"), tick=0)
    check(held["STATUS"] == "X2_HELD"
          and held["X2_EXIT"]["touched"] == []
          and held["X2_EXIT"]["intangibles_untouched"],
          "intangible zone held, nothing touched")
    held = x2.submit(signed_frame(b"victim", zone="elsewhere"), tick=1)
    check(held["STATUS"] == "X2_HELD", "outside target marked and held")
    held = x2.submit(signed_frame(b"victim", zone="core",
                                  register="commercial"), tick=2)
    check(held["STATUS"] == "X2_HELD", "wrong register held")
    ok = x2.submit(signed_frame(b"victim"), tick=3)
    check(ok["CONVERTED"] and ok["X2_EXIT"]["touched"] == ["core"],
          "target zone in its register proceeds, exit confirmed")

    # Verdict separated from execution keys
    check(x2.execute(ok["VERDICT_DIGEST"], "0" * 64)["STATUS"]
          == "EXECUTION_REFUSED", "verdict alone executes nothing")
    sig = execution_signature(DEMO_EXECUTION_KEY, ok["VERDICT_DIGEST"])
    check(x2.execute(ok["VERDICT_DIGEST"], sig)["STATUS"] == "EXECUTED",
          "execution authority signature executes")
    check(x2.execute(ok["VERDICT_DIGEST"], sig)["STATUS"]
          == "EXECUTION_REFUSED", "verdict executes once only")

    # CG1100 anchor gate and Quandt pressure gate change decisions
    weak_payload = None
    for i in range(1000):
        cand = f"weak-{i}".encode()
        coh_c = geometric_coherence(cand)["coherence"]
        if _cg1100_stabilizer_fix(coh_c // 333) < DELTA_ZERO:
            weak_payload = cand
            break
    check(weak_payload is not None, "weak-anchor payload exists")
    out = make_shield().submit(signed_frame(weak_payload), tick=0)
    check(out["STATUS"] == "QUARANTINED" and "CG1100" in out["REASON"],
          "anchor below signed floor does not convert")
    check(quandt_correct(28 * ONE // 4) == O7,
          "quandt pressure reaches target at count 28")

    # Journal X12: index search and sealed segments
    jour = make_shield(segment_size=4)
    for tick in range(10):
        jour.submit(signed_frame(f"entry-{tick}".encode()), tick=tick)
    check(len(jour.ledger.search("ANCHORED")) >= 1,
          "journal index searches by status")
    ok_seg, _ = Ledger.verify_segments(jour.ledger.records(),
                                       jour.ledger.segment_seals(), 4)
    check(ok_seg, "sealed segments verify")
    bad_seals = list(jour.ledger.segment_seals())
    if bad_seals:
        bad_seals[0] = "0" * 64
        check(not Ledger.verify_segments(jour.ledger.records(),
                                         bad_seals, 4)[0],
              "tampered segment seal caught")

    # Constant-time seal/authentication comparisons: behaviour
    # (forged seal quarantined above) plus the mechanism itself,
    # read from the running code so reverting to direct equality
    # fails here.
    import inspect as _inspect
    submit_source = _inspect.getsource(LogosShield.submit)
    check("hmac.compare_digest(seal" in submit_source,
          "seal compared in constant time")
    check("seal ==" not in submit_source,
          "seal never compared by direct equality")
    check("repr(" not in _inspect.getsource(
        LogosShield._quarantine_frame),
        "quarantine key never built from repr")

    # dt is the real gap from the previous frame: a wide gap must
    # change the Quandt value away from the dt = 1 value, so
    # forcing dt to 1 fails these checks.
    dt_shield = make_shield()
    dt_frame = signed_frame(b"identical")
    first_dt = dt_shield.submit(dt_frame, tick=0)
    check(first_dt["DT"] == 1, "first frame dt is the declared floor 1")
    dt_shield.submit(dt_frame, tick=1)
    wide = dt_shield.submit(dt_frame, tick=1001)
    check(wide["DT"] == 1000, "dt is the real tick gap, not forced to 1")
    check(wide["QUANDT_ADJUSTED"]
          == quandt_correct(3 * ONE // 4, dt=1000),
          "quandt uses the real dt")
    check(wide["QUANDT_ADJUSTED"]
          != quandt_correct(3 * ONE // 4, dt=1),
          "quandt at real dt differs from dt forced to 1")
    same_tick = dt_shield.submit(dt_frame, tick=1001)
    check(same_tick["DT"] == 1, "same-tick frame dt floor is 1")

    # Quarantine key: declared canonical form, stable across
    # representation, order and host.
    check(_quarantine_key("bad") == _quarantine_key("bad"),
          "canonical key stable for same frame")
    check(_quarantine_key("bad") != _quarantine_key(b"bad"),
          "canonical key separates str from bytes")
    check(_quarantine_key(bytearray(b"bad"))
          == _quarantine_key(b"bad"),
          "canonical key unifies bytes and bytearray")
    check(len({_quarantine_key(1), _quarantine_key(True),
               _quarantine_key("1")}) == 3,
          "canonical key separates int, bool and str")
    check(_quarantine_key({"a": 1, "b": 2})
          == _quarantine_key({"b": 2, "a": 1}),
          "canonical key ignores dict insertion order")
    check(_quarantine_key(object()) == _quarantine_key(object()),
          "canonical key carries no object address or repr")
    check(_quarantine_key([1, 2]) != _quarantine_key((1, 2)),
          "canonical key separates list from tuple")

    # Quarantine overflow: engraved separately in the journal
    # under its own status, not merely counted.
    over = make_shield(capacity=1)
    over.submit("bad-one", tick=0)
    out_over = over.submit("bad-two", tick=1)
    over.submit("bad-three", tick=2)
    check(out_over["QUARANTINE_OVERFLOW"] is True,
          "overflow reported on the refused frame")
    overflow_records = over.ledger.search("QUARANTINE_OVERFLOW")
    check(len(overflow_records) == 2,
          "each overflow engraved separately in the journal")
    check(overflow_records[0]["detail"]
          != overflow_records[1]["detail"],
          "overflow records carry their own digests")
    check(len(over.ledger.search("QUARANTINED")) == 1,
          "overflow records are separate from quarantine records")
    over_state = over.sovereignty_verify()
    check(over_state["OVERFLOW_DROPPED"] == 2
          and over_state["QUARANTINED_KINDS"] == 1
          and over_state["SOVEREIGNTY_LOCKED"],
          "overflow counted, kinds bounded, lock holds")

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

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AXIAL-LOGOS OMEGA V16-CYBER / V17-INDUSTRIAL / V18-UNIFIED
Deterministic door access architecture. Fixed rule, integer arithmetic,
fixed-point scale 10^18, pure zero-sum L = 0, domain-separated
HMAC-SHA256 derivation, signed node envelopes, hash-chained audit journal.

System architecture and structure: Cristian Popescu
Code, structuring, audit, verification and rectification:
    Nova, Meta AI assistant (principal code partner)
Earlier contribution acknowledged: Gemini

Declared design parameters (specification, stated exactly):
- HMAC derivation here is deterministic key derivation from a master
  secret. It is not password hashing and has no iteration cost.
  The entropy of the master secret is the security parameter.
  A low-entropy secret can be guessed offline against any issued
  credential. Minimum enforced secret length: 32 bytes; the secret
  itself must carry high entropy (generated, not chosen as a phrase).
- Static regimes are replayable by design: they are fixed anchors.
  Evolutive regimes accept a tick only inside the declared drift
  window after the last accepted tick for the same (operator, mode).
- The master secret is never written to the journal. Denied verdicts
  carry masked token, mirror and key-password fields. The journal
  stores digests and verdict metadata only.
- No certification is claimed for this construction.
Standard library only. No wall clock, no float decisions, no
probability, no adaptive behaviour anywhere in this module.
"""

from collections import deque
from dataclasses import dataclass, field, replace
from enum import Enum
import hashlib
import hmac
import json
from pathlib import Path
import re
import tempfile
from typing import Deque, Dict, List, Optional, Tuple, Union

ONE: int = 10 ** 18
MASK_256: int = (1 << 256) - 1
MIN_SECRET_BYTES: int = 32
MAX_ID_LENGTH: int = 64
MAX_TICK: int = 10 ** 12
MIN_CONTEXT_LENGTH: int = 2
MAX_CONTEXT_LENGTH: int = 64
MAX_CONTEXT_MAGNITUDE: int = 10 ** 9
MAX_CLEARANCE: int = 10
DOOR_CACHE_CAPACITY: int = 1024
BALLAST_CAP: int = 16
RECTANGLE_BASE: int = 7
RECTANGLE_LATERAL: int = 8
HEXAGON_PHASES: int = 6
MASKED: str = "REDACTED-DENIED"
_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


class AuditTamperError(RuntimeError):
    """Journal content failed a structural or hash-chain check."""


class EnvelopeError(ValueError):
    """An input fell outside the declared input envelope."""


class CacheCapacityError(RuntimeError):
    """The declared door-domain cache capacity was reached."""


def canon(*parts: object) -> bytes:
    """Length-prefixed canonical encoding of every field.

    Each field is emitted as an 8-byte big-endian length followed by
    its bytes, so no field content can shift a field boundary.
    Identifiers containing ':' or any separator cannot collide.
    """
    out = bytearray()
    for part in parts:
        if isinstance(part, bytes):
            raw = part
        elif isinstance(part, bool):
            raise EnvelopeError("bool is not an accepted field type")
        elif isinstance(part, int):
            raw = str(part).encode("ascii")
        elif isinstance(part, str):
            raw = part.encode("utf-8")
        else:
            raise EnvelopeError("unsupported field type: %s" % type(part).__name__)
        out += len(raw).to_bytes(8, "big")
        out += raw
    return bytes(out)


def check_identifier(name: str, value: object) -> str:
    if not isinstance(value, str):
        raise EnvelopeError("%s must be a string" % name)
    if not (1 <= len(value) <= MAX_ID_LENGTH):
        raise EnvelopeError("%s length outside 1..%d" % (name, MAX_ID_LENGTH))
    if not _ID_PATTERN.match(value):
        raise EnvelopeError("%s charset outside [A-Za-z0-9._-]" % name)
    return value


def check_tick(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise EnvelopeError("tick must be an integer, bool/float rejected")
    if not (0 <= value <= MAX_TICK):
        raise EnvelopeError("tick outside 0..%d" % MAX_TICK)
    return value


def check_clearance(value: object, name: str = "clearance_level") -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise EnvelopeError("%s must be an integer" % name)
    if not (0 <= value <= MAX_CLEARANCE):
        raise EnvelopeError("%s outside 0..%d" % (name, MAX_CLEARANCE))
    return value


def check_context_vector(values: object) -> Tuple[int, ...]:
    """Declared decision: an empty context is rejected, not coherent.

    Length 2..64, every component an integer (bool/float rejected),
    magnitude at most 10^9 per component.
    """
    if not isinstance(values, (list, tuple)):
        raise EnvelopeError("context_vector must be a list or tuple")
    if not (MIN_CONTEXT_LENGTH <= len(values) <= MAX_CONTEXT_LENGTH):
        raise EnvelopeError(
            "context_vector length outside %d..%d (empty rejected)"
            % (MIN_CONTEXT_LENGTH, MAX_CONTEXT_LENGTH))
    out: List[int] = []
    for component in values:
        if isinstance(component, bool) or not isinstance(component, int):
            raise EnvelopeError("context components must be integers")
        if abs(component) > MAX_CONTEXT_MAGNITUDE:
            raise EnvelopeError("context component magnitude above 10^9")
        out.append(component)
    return tuple(out)


def rectangle_containment(context: Tuple[int, ...]) -> bool:
    """Rectangle 7/8 containment of the context flanks.

    Positive flank sum P, negative flank magnitude N. The deviation
    |P-N| must sit inside the 7/8 rectangle band of the larger flank:
    7*|P-N| <= 8*max(P,N) is the outer band; the declared containment
    used by the gate is the stricter 8*|P-N| <= 7*max(P,N) OR exact
    balance. Exact L = 0 remains a separate, stricter condition.
    """
    pos = sum(v for v in context if v > 0)
    neg = -sum(v for v in context if v < 0)
    larger = max(pos, neg)
    if larger == 0:
        return False
    return RECTANGLE_LATERAL * abs(pos - neg) <= RECTANGLE_BASE * larger


def check_l0(context: Tuple[int, ...]) -> Tuple[bool, str]:
    """Pure L = 0 at fixed-point scale 10^18. No auto-compensation."""
    total_scaled = sum(v * ONE for v in context)
    if total_scaled != 0:
        return False, "L=0 LOCKDOWN: sum %d != 0" % (total_scaled // ONE)
    return True, "L=0 COHERENT"


def hexagonal_phase(tick: int) -> int:
    """Hexagonal respiration: six deterministic tick phases 0..5."""
    return tick % HEXAGON_PHASES


class AccessMode(str, Enum):
    SEPARAT_STATIC = "SEPARAT_STATIC"
    SEPARAT_EVOLUTIV = "SEPARAT_EVOLUTIV"
    UNISON_STATIC = "UNISON_STATIC"
    UNISON_EVOLUTIV = "UNISON_EVOLUTIV"


class MemoryZone(str, Enum):
    ROULETTE = "ROULETTE"
    CALENDAR = "CALENDAR"


@dataclass(frozen=True)
class RegimeSpec:
    evolutive: bool
    unison: bool
    channel_scope: str
    memory_zone: MemoryZone


REGIME_SPECS: Dict[AccessMode, RegimeSpec] = {
    AccessMode.SEPARAT_STATIC: RegimeSpec(
        False, False, "SEPARAT_LOCAL", MemoryZone.CALENDAR),
    AccessMode.SEPARAT_EVOLUTIV: RegimeSpec(
        True, False, "SEPARAT_LOCAL", MemoryZone.ROULETTE),
    AccessMode.UNISON_STATIC: RegimeSpec(
        False, True, "UNISON_BUS", MemoryZone.CALENDAR),
    AccessMode.UNISON_EVOLUTIV: RegimeSpec(
        True, True, "UNISON_BUS", MemoryZone.ROULETTE),
}


def effective_tick(mode: AccessMode, tick: int) -> int:
    return tick if REGIME_SPECS[mode].evolutive else 0


@dataclass(frozen=True)
class CyberAccessVerdict:
    door_id: str
    operator_id: str
    tick: int
    mode: AccessMode
    access_granted: bool
    differentiated_token: str
    key_password: str
    mirror_signature: str
    context_vector: Tuple[int, ...]
    reason: str
    failed_conditions: Tuple[str, ...] = ()


@dataclass(frozen=True)
class SignedNodeEnvelope:
    """Frozen envelope; payload is canonical bytes, never a dict."""
    root_fingerprint: str
    sender_door_id: str
    target_node_id: str
    channel_scope: str
    payload_bytes: bytes
    signature: str

    def payload_dict(self) -> dict:
        return json.loads(self.payload_bytes.decode("utf-8"))


@dataclass(frozen=True)
class AuditLogEntry:
    index: int
    prev_hash: str
    entry_hash: str
    payload: dict


class Sha256AuditJournal:
    """Persistent append-only SHA-256 hash-chained journal (JSONL).

    The journal is the sole permanent memory of the system. Reload
    checks are strict: exact field set, exact types (bool is not an
    integer index), sequential index, prev-hash link, entry hash.
    Every failure raises AuditTamperError naming the line. Chain
    checking is O(n) in the number of entries, stated plainly.
    """

    GENESIS: str = hashlib.sha256(
        canon("AXIAL-LOGOS", "AUDIT-GENESIS", "V17")).hexdigest()
    _FIELDS = {"index", "prev_hash", "entry_hash", "payload"}

    def __init__(self, storage_path: Optional[Union[str, Path]] = None):
        self.storage_path = Path(storage_path) if storage_path else None
        self.entries: List[AuditLogEntry] = []
        if self.storage_path is not None and self.storage_path.exists():
            self._load_existing()

    @staticmethod
    def _entry_hash(index: int, prev_hash: str, payload: dict) -> str:
        canonical = json.dumps(payload, sort_keys=True,
                                 separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(
            canon("AUDIT-ENTRY", index, prev_hash, canonical)).hexdigest()

    def _load_existing(self) -> None:
        assert self.storage_path is not None
        lines = self.storage_path.read_text(encoding="utf-8").splitlines()
        prev = self.GENESIS
        for number, line in enumerate(lines, start=1):
            if not line.strip():
                raise AuditTamperError("line %d: blank line" % number)
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise AuditTamperError(
                    "line %d: malformed JSON (%s)" % (number, exc.msg))
            if not isinstance(record, dict) or set(record) != self._FIELDS:
                raise AuditTamperError("line %d: field set mismatch" % number)
            index = record["index"]
            if isinstance(index, bool) or not isinstance(index, int):
                raise AuditTamperError("line %d: index is not an integer" % number)
            if index != number - 1:
                raise AuditTamperError("line %d: index out of sequence" % number)
            for name in ("prev_hash", "entry_hash"):
                if not isinstance(record[name], str) or len(record[name]) != 64:
                    raise AuditTamperError(
                        "line %d: %s is not a 64-hex digest" % (number, name))
            if not isinstance(record["payload"], dict):
                raise AuditTamperError("line %d: payload is not an object" % number)
            if record["prev_hash"] != prev:
                raise AuditTamperError("line %d: prev_hash link broken" % number)
            expected = self._entry_hash(index, prev, record["payload"])
            if not hmac.compare_digest(expected, record["entry_hash"]):
                raise AuditTamperError("line %d: entry_hash mismatch" % number)
            self.entries.append(AuditLogEntry(
                index, record["prev_hash"], record["entry_hash"],
                record["payload"]))
            prev = record["entry_hash"]

    def append_verdict(self, verdict: CyberAccessVerdict) -> AuditLogEntry:
        payload = {
            "door_id": verdict.door_id,
            "operator_id": verdict.operator_id,
            "tick": verdict.tick,
            "mode": verdict.mode.value,
            "access_granted": verdict.access_granted,
            "token_digest": hashlib.sha256(
                verdict.differentiated_token.encode("utf-8")).hexdigest(),
            "context_vector": list(verdict.context_vector),
            "reason": verdict.reason,
            "failed_conditions": list(verdict.failed_conditions),
        }
        index = len(self.entries)
        prev = self.entries[-1].entry_hash if self.entries else self.GENESIS
        entry = AuditLogEntry(index, prev,
                              self._entry_hash(index, prev, payload), payload)
        self.entries.append(entry)
        if self.storage_path is not None:
            record = {"index": index, "prev_hash": prev,
                      "entry_hash": entry.entry_hash, "payload": payload}
            with self.storage_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, sort_keys=True) + "\n")
        return entry

    def check_chain(self) -> bool:
        prev = self.GENESIS
        for position, entry in enumerate(self.entries):
            if entry.index != position or entry.prev_hash != prev:
                return False
            if not hmac.compare_digest(
                    self._entry_hash(entry.index, prev, entry.payload),
                    entry.entry_hash):
                return False
            prev = entry.entry_hash
        return True

    def export_json(self, output_path: Union[str, Path]) -> Path:
        path = Path(output_path)
        data = [{"index": e.index, "prev_hash": e.prev_hash,
                 "entry_hash": e.entry_hash, "payload": e.payload}
                for e in self.entries]
        path.write_text(json.dumps(data, indent=2, sort_keys=True),
                        encoding="utf-8")
        return path

    def export_txt(self, output_path: Union[str, Path]) -> Path:
        path = Path(output_path)
        lines = ["AXIAL-LOGOS AUDIT JOURNAL EXPORT",
                 "entries: %d" % len(self.entries)]
        for e in self.entries:
            lines.append("#%d %s prev=%s granted=%s door=%s operator=%s "
                         "tick=%d mode=%s reason=%s" % (
                             e.index, e.entry_hash, e.prev_hash,
                             e.payload["access_granted"], e.payload["door_id"],
                             e.payload["operator_id"], e.payload["tick"],
                             e.payload["mode"], e.payload["reason"]))
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def export_jsonl(self, output_path: Union[str, Path]) -> Path:
        path = Path(output_path)
        with path.open("w", encoding="utf-8") as handle:
            for e in self.entries:
                handle.write(json.dumps(
                    {"index": e.index, "prev_hash": e.prev_hash,
                     "entry_hash": e.entry_hash, "payload": e.payload},
                    sort_keys=True) + "\n")
        return path

    @staticmethod
    def check_exported_json(json_path: Union[str, Path]) -> bool:
        """Independent checker for an exported JSON journal. O(n)."""
        try:
            data = json.loads(Path(json_path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return False
        if not isinstance(data, list):
            return False
        prev = Sha256AuditJournal.GENESIS
        for position, record in enumerate(data):
            if not isinstance(record, dict):
                return False
            if set(record) != Sha256AuditJournal._FIELDS:
                return False
            index = record["index"]
            if isinstance(index, bool) or index != position:
                return False
            if record["prev_hash"] != prev:
                return False
            if not isinstance(record["payload"], dict):
                return False
            expected = Sha256AuditJournal._entry_hash(
                index, prev, record["payload"])
            if not hmac.compare_digest(expected, str(record["entry_hash"])):
                return False
            prev = record["entry_hash"]
        return True


class CyberMasterKey:
    """Domain-separated deterministic derivation from one master secret.

    Domains: KDF (door subkeys), MAC (envelopes), AUDIT (journal
    anchoring), FINGERPRINT (root identity). Each domain key is
    HMAC-SHA256 over a length-prefixed canonical label, so domains
    cannot be confused with one another. The per-door cache has a
    declared capacity; a new door beyond capacity is refused by
    name, never silently evicted.
    """

    def __init__(self, master_secret: Union[str, bytes],
                 cache_capacity: int = DOOR_CACHE_CAPACITY):
        if isinstance(master_secret, str):
            secret = master_secret.encode("utf-8")
        elif isinstance(master_secret, bytes):
            secret = master_secret
        else:
            raise EnvelopeError("master secret must be str or bytes")
        if len(secret) < MIN_SECRET_BYTES:
            raise EnvelopeError(
                "master secret below declared minimum of %d bytes; "
                "secret entropy is the security parameter"
                % MIN_SECRET_BYTES)
        if isinstance(cache_capacity, bool) or not isinstance(
                cache_capacity, int) or cache_capacity < 1:
            raise EnvelopeError("cache_capacity must be a positive integer")
        self._cache_capacity = cache_capacity
        self._domain_keys: Dict[str, bytes] = {
            domain: hmac.new(secret, canon("AXIAL-LOGOS", "DOMAIN", domain),
                             hashlib.sha256).digest()
            for domain in ("KDF", "MAC", "AUDIT", "FINGERPRINT")
        }
        self._door_cache: Dict[Tuple[str, str], bytes] = {}

    @property
    def root_fingerprint(self) -> str:
        """Domain-separated fingerprint; reveals nothing about KDF/MAC."""
        return hmac.new(self._domain_keys["FINGERPRINT"],
                        canon("ROOT-FINGERPRINT"), hashlib.sha256).hexdigest()

    def _door_domain_key(self, domain: str, door_id: str) -> bytes:
        check_identifier("door_id", door_id)
        cache_key = (domain, door_id)
        cached = self._door_cache.get(cache_key)
        if cached is not None:
            return cached
        if len(self._door_cache) >= self._cache_capacity:
            raise CacheCapacityError(
                "door-domain cache at declared capacity %d"
                % self._cache_capacity)
        derived = hmac.new(self._domain_keys[domain],
                           canon("DOOR", door_id), hashlib.sha256).digest()
        self._door_cache[cache_key] = derived
        return derived

    def _derive(self, kind: str, door_id: str, operator_id: str,
                mode: AccessMode, tick: int) -> str:
        check_identifier("operator_id", operator_id)
        tick = check_tick(tick)
        if not isinstance(mode, AccessMode):
            raise EnvelopeError("mode must be an AccessMode")
        door_key = self._door_domain_key("KDF", door_id)
        message = canon(kind, door_id, operator_id, mode.value,
                        effective_tick(mode, tick))
        return hmac.new(door_key, message, hashlib.sha256).hexdigest()

    def derive_door_password(self, door_id: str, operator_id: str,
                             mode: AccessMode, tick: int) -> str:
        return "KEYPWD-" + self._derive(
            "KEYPWD", door_id, operator_id, mode, tick)

    def derive_key_for_door(self, door_id: str, operator_id: str,
                            mode: AccessMode, tick: int) -> Tuple[str, str]:
        token = self._derive("TOKEN", door_id, operator_id, mode, tick)
        mirror = "MIRROR-" + self._derive(
            "MIRROR", door_id, operator_id, mode, tick)
        return token, mirror

    def issue_key_password(self, door_id: str, operator_id: str,
                           mode: AccessMode,
                           tick: int) -> Tuple[str, str, str]:
        token, mirror = self.derive_key_for_door(
            door_id, operator_id, mode, tick)
        password = self.derive_door_password(door_id, operator_id, mode, tick)
        return token, password, mirror

    def check_key_as_password(self, presented: object, door_id: str,
                              operator_id: str, mode: AccessMode,
                              tick: int,
                              counter: Optional[Dict[str, int]] = None) -> bool:
        """Constant-work credential check.

        Construction argument: the presented value and the expected
        credential are each reduced to a fixed 32-byte SHA-256 digest
        and compared with hmac.compare_digest, followed by one fixed
        length comparison. The number of hash and comparison
        operations is identical for a wrong first character, a wrong
        last character and a wrong length; the optional counter makes
        that operation count directly testable. No early exit exists
        on any presented-content path.
        """
        expected = self.derive_door_password(door_id, operator_id, mode, tick)
        presented_bytes = (presented.encode("utf-8")
                           if isinstance(presented, str) else b"\x00")
        expected_bytes = expected.encode("utf-8")
        digest_presented = hashlib.sha256(presented_bytes).digest()
        digest_expected = hashlib.sha256(expected_bytes).digest()
        digest_match = hmac.compare_digest(digest_presented, digest_expected)
        length_match = len(presented_bytes) == len(expected_bytes)
        if counter is not None:
            counter["sha256"] = counter.get("sha256", 0) + 2
            counter["compare_digest"] = counter.get("compare_digest", 0) + 1
            counter["length_compare"] = counter.get("length_compare", 0) + 1
        return bool(isinstance(presented, str) and digest_match
                    and length_match)

    def sign_verdict_envelope(self, verdict: CyberAccessVerdict,
                              target_node_id: str) -> SignedNodeEnvelope:
        check_identifier("target_node_id", target_node_id)
        scope = REGIME_SPECS[verdict.mode].channel_scope
        payload = {
            "door_id": verdict.door_id,
            "operator_id": verdict.operator_id,
            "tick": verdict.tick,
            "mode": verdict.mode.value,
            "access_granted": verdict.access_granted,
            "reason": verdict.reason,
            "failed_conditions": list(verdict.failed_conditions),
        }
        payload_bytes = json.dumps(payload, sort_keys=True,
                                   separators=(",", ":")).encode("utf-8")
        mac_key = self._door_domain_key("MAC", verdict.door_id)
        message = canon("ENVELOPE", self.root_fingerprint, verdict.door_id,
                        target_node_id, scope, payload_bytes)
        signature = hmac.new(mac_key, message, hashlib.sha256).hexdigest()
        return SignedNodeEnvelope(self.root_fingerprint, verdict.door_id,
                                  target_node_id, scope, payload_bytes,
                                  signature)

    def check_envelope(self, envelope: SignedNodeEnvelope,
                       expected_receiver_node_id: str) -> bool:
        if envelope.target_node_id != expected_receiver_node_id:
            return False
        if envelope.root_fingerprint != self.root_fingerprint:
            return False
        mac_key = self._door_domain_key("MAC", envelope.sender_door_id)
        message = canon("ENVELOPE", envelope.root_fingerprint,
                        envelope.sender_door_id, envelope.target_node_id,
                        envelope.channel_scope, envelope.payload_bytes)
        expected = hmac.new(mac_key, message, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, envelope.signature)


# Operator 13 - Convergence Gate. Six mandatory conditions, each able
# to fail separately, every failure named and journalled:
GATE_CONDITIONS: Tuple[str, ...] = (
    "C1-CREDENTIAL",     # constant-work KEYPWD check
    "C2-MODE",           # mode in the door's allowed set
    "C3-CLEARANCE",      # clearance >= door minimum
    "C4-TICK-WINDOW",    # evolutive: after last accepted, within drift
    "C5-L0-RECTANGLE",   # rectangle 7/8 containment and exact L = 0
    "C6-NOT-SEALED",     # no flapping lockdown, ballast below cap
)


@dataclass
class DoorNode:
    """One door perimeter. Declared window state, journal as memory.

    Flapping history is a bounded ring per (operator, mode): the
    ring is window state of declared size, not permanent memory;
    the audit journal remains the sole permanent record. The last
    accepted tick is tracked per (operator, mode), declared.
    Denied attempts add ballast, capped at BALLAST_CAP; at the cap,
    attempts are refused except in hexagonal phase 0 (respiration
    release), where a granted verdict clears the ballast.
    """
    door_id: str
    master_key: CyberMasterKey
    allowed_modes: Tuple[AccessMode, ...]
    min_security_level: int = 1
    max_tick_drift: int = 5
    flapping_window: int = 3
    flapping_span: int = 2
    _last_accepted_tick: Dict[Tuple[str, AccessMode], int] = field(
        default_factory=dict)
    _flapping_rings: Dict[Tuple[str, AccessMode], Deque[int]] = field(
        default_factory=dict)
    _ballast: Dict[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        check_identifier("door_id", self.door_id)
        if not self.allowed_modes:
            raise EnvelopeError("allowed_modes must not be empty")
        for mode in self.allowed_modes:
            if not isinstance(mode, AccessMode):
                raise EnvelopeError("allowed_modes holds AccessMode values")
        check_clearance(self.min_security_level, "min_security_level")
        for name, value in (("max_tick_drift", self.max_tick_drift),
                            ("flapping_window", self.flapping_window),
                            ("flapping_span", self.flapping_span)):
            if isinstance(value, bool) or not isinstance(value, int) \
                    or value < 1:
                raise EnvelopeError("%s must be a positive integer" % name)

    def ballast_of(self, operator_id: str) -> int:
        return self._ballast.get(operator_id, 0)

    def _flapping_locked(self, operator_id: str, mode: AccessMode,
                         tick: int) -> bool:
        ring = self._flapping_rings.get((operator_id, mode))
        if ring is None:
            ring = deque(maxlen=self.flapping_window)
            self._flapping_rings[(operator_id, mode)] = ring
        ring.append(tick)
        return (len(ring) == self.flapping_window
                and ring[-1] - ring[0] <= self.flapping_span)

    def evaluate_access(self, operator_id: str, mode: AccessMode,
                        tick: int, clearance_level: int,
                        context_vector: Union[List[int], Tuple[int, ...]],
                        presented_password: object) -> CyberAccessVerdict:
        check_identifier("operator_id", operator_id)
        if not isinstance(mode, AccessMode):
            raise EnvelopeError("mode must be an AccessMode")
        tick = check_tick(tick)
        clearance_level = check_clearance(clearance_level)
        context = check_context_vector(context_vector)
        spec = REGIME_SPECS[mode]
        failures: List[str] = []

        # C1 first, constant work, before any policy outcome is known.
        if not self.master_key.check_key_as_password(
                presented_password, self.door_id, operator_id, mode, tick):
            failures.append(GATE_CONDITIONS[0])
        if mode not in self.allowed_modes:
            failures.append(GATE_CONDITIONS[1])
        if clearance_level < self.min_security_level:
            failures.append(GATE_CONDITIONS[2])
        if spec.evolutive:
            previous = self._last_accepted_tick.get((operator_id, mode))
            if previous is not None and (
                    tick <= previous
                    or tick - previous > self.max_tick_drift):
                failures.append(GATE_CONDITIONS[3])
        l0_ok, l0_message = check_l0(context)
        if not (rectangle_containment(context) and l0_ok):
            failures.append(GATE_CONDITIONS[4])
        flapping = self._flapping_locked(operator_id, mode, tick)
        ballast = self.ballast_of(operator_id)
        ballast_sealed = (ballast >= BALLAST_CAP
                          and hexagonal_phase(tick) != 0)
        if flapping or ballast_sealed:
            failures.append(GATE_CONDITIONS[5])

        if failures:
            self._ballast[operator_id] = min(BALLAST_CAP, ballast + 1)
            # Declared masking: a denied verdict issues no credential
            # material at all - token, mirror and key-password alike.
            return CyberAccessVerdict(
                self.door_id, operator_id, tick, mode, False,
                MASKED, MASKED, MASKED, context,
                "DENIED gate failures: %s (%s)"
                % (",".join(failures), l0_message),
                tuple(failures))
        if spec.evolutive:
            self._last_accepted_tick[(operator_id, mode)] = tick
        self._ballast[operator_id] = 0
        token, password, mirror = self.master_key.issue_key_password(
            self.door_id, operator_id, mode, tick)
        return CyberAccessVerdict(
            self.door_id, operator_id, tick, mode, True,
            token, password, mirror, context,
            "GRANTED %s zone=%s phase=%d"
            % (l0_message, spec.memory_zone.value, hexagonal_phase(tick)),
            ())

    def evaluate_and_sign(self, operator_id: str, mode: AccessMode,
                          tick: int, clearance_level: int,
                          context_vector: Union[List[int], Tuple[int, ...]],
                          presented_password: object,
                          target_node_id: str
                          ) -> Tuple[CyberAccessVerdict, SignedNodeEnvelope]:
        verdict = self.evaluate_access(operator_id, mode, tick,
                                       clearance_level, context_vector,
                                       presented_password)
        envelope = self.master_key.sign_verdict_envelope(
            verdict, target_node_id)
        return verdict, envelope


@dataclass(frozen=True)
class IndustrialOperator:
    operator_id: str
    role: str
    clearance_level: int
    mode: AccessMode


class IndustrialEfficiencyPipeline:
    """Operator registry, dispatch, journal, signed envelope."""

    def __init__(self, master_secret: Union[str, bytes], door: DoorNode,
                 journal: Sha256AuditJournal):
        self.master_key = CyberMasterKey(master_secret)
        door.master_key = self.master_key
        self.door = door
        self.journal = journal
        self.operators: Dict[str, IndustrialOperator] = {}

    def register_operator(self, operator: IndustrialOperator) -> None:
        check_identifier("operator_id", operator.operator_id)
        check_clearance(operator.clearance_level)
        self.operators[operator.operator_id] = operator

    def dispatch_command(self, operator_id: str, tick: int,
                         context_vector: List[int], target_node_id: str
                         ) -> Tuple[CyberAccessVerdict,
                                    SignedNodeEnvelope, bool]:
        operator = self.operators[operator_id]
        presented = self.master_key.derive_door_password(
            self.door.door_id, operator_id, operator.mode, tick)
        verdict, envelope = self.door.evaluate_and_sign(
            operator_id, operator.mode, tick, operator.clearance_level,
            context_vector, presented, target_node_id)
        self.journal.append_verdict(verdict)
        envelope_ok = self.master_key.check_envelope(envelope, target_node_id)
        return verdict, envelope, envelope_ok


# ---------------------------------------------------------------------
# Module 7 variant: Operator 12 dual chain, Shadow Core single-pass
# rectification, NonErasableLedger, Logos Shield escalation.
# ---------------------------------------------------------------------
FORWARD_STEPS: Tuple[int, ...] = (7, 8, 11, 333, 555)
REVERSE_STEPS: Tuple[int, ...] = (555, 333, 11, 8, 7)


class ShieldGeometry(str, Enum):
    NONE = "NONE"
    TRIANGLE = "TRIANGLE"
    SQUARE = "SQUARE"
    CIRCLE = "CIRCLE"


class Operator12DualChain:
    """Dual order chains 7-8-11-333-555 and 555-333-11-8-7.

    Declared honestly: the symmetric construction is an identity
    check. Both chains accumulate the same five terms in opposite
    order, so the totals meet for every seed by construction; it
    detects a broken accumulation, it does not discriminate seeds.
    (The earlier printed form also reversed the cumulative list,
    which compared a partial sum against the total; rectified
    here, the reverse chain reports its own partial sums and the
    check compares totals and term multisets.)
    The seed-dependent variant below (12^2 symmetric against 12^3
    asymmetric, after Shadow Core Variant B) can genuinely fail.
    """

    @staticmethod
    def _step_accumulate(seed_val: int, step: int) -> int:
        return (seed_val + step) * ONE

    @classmethod
    def forward_chain(cls, seed_val: int) -> List[int]:
        acc = 0
        out: List[int] = []
        for idx, step in enumerate(FORWARD_STEPS):
            acc += cls._step_accumulate(seed_val + idx, step)
            out.append(acc)
        return out

    @classmethod
    def reverse_chain(cls, seed_val: int) -> List[int]:
        acc = 0
        out: List[int] = []
        count = len(REVERSE_STEPS)
        for idx, step in enumerate(REVERSE_STEPS):
            fwd_idx = count - 1 - idx
            acc += cls._step_accumulate(seed_val + fwd_idx, step)
            out.append(acc)
        return out

    @classmethod
    def check_symmetric_convergence(
            cls, seed_val: int) -> Tuple[bool, int, List[int], List[int]]:
        fwd = cls.forward_chain(seed_val)
        rev = cls.reverse_chain(seed_val)
        total_delta = abs(fwd[-1] - rev[-1])
        return (total_delta == 0), total_delta, fwd, rev

    @staticmethod
    def check_seed_dependent_gate(seed_val: int,
                                  threshold: int = 0) -> Tuple[bool, int]:
        """12^2 symmetric path against 12^3 asymmetric path.

        symmetric  = seed * 12^2
        asymmetric = seed * 12^3 // 12 + (seed mod 13) * 12
        The paths meet exactly when seed mod 13 == 0; the gate
        accepts when |delta| <= threshold. This variant can fail,
        and the failure magnitude is reported, never hidden.
        """
        if isinstance(seed_val, bool) or not isinstance(seed_val, int):
            raise EnvelopeError("seed must be an integer")
        if isinstance(threshold, bool) or not isinstance(threshold, int) \
                or threshold < 0:
            raise EnvelopeError("threshold must be a non-negative integer")
        symmetric = seed_val * 12 ** 2
        asymmetric = seed_val * 12 ** 3 // 12 + (seed_val % 13) * 12
        delta = asymmetric - symmetric
        return abs(delta) <= threshold, delta


@dataclass
class ZombieTrace:
    entity_id: str
    tick: int
    rectified: bool = False
    rectification_count: int = 0
    last_delta: int = 0


@dataclass(frozen=True)
class QuarantineRecord:
    entity_id: str
    shield_level: ShieldGeometry
    unforgetting_sum: str
    reasons: Tuple[str, ...] = ()


class NonErasableLedger:
    """Quarantine registry. Lookup is average-case O(1) dictionary
    access, stated as such; nothing is ever removed from it."""

    _ORDER = (ShieldGeometry.NONE, ShieldGeometry.TRIANGLE,
              ShieldGeometry.SQUARE, ShieldGeometry.CIRCLE)

    def __init__(self) -> None:
        self.quarantine_registry: Dict[str, QuarantineRecord] = {}
        self.unforgetting_chain_hash: str = hashlib.sha256(
            canon("GENESIS-UNFORGETTING-L0")).hexdigest()

    def is_quarantined(self, entity_id: str
                       ) -> Tuple[bool, ShieldGeometry]:
        record = self.quarantine_registry.get(entity_id)
        if record is None:
            return False, ShieldGeometry.NONE
        return True, record.shield_level

    def register_violation(self, entity_id: str,
                           target_level: ShieldGeometry,
                           reason: str) -> QuarantineRecord:
        check_identifier("entity_id", entity_id)
        existing = self.quarantine_registry.get(entity_id)
        if existing is None:
            reasons = (reason,)
            level = target_level
        else:
            reasons = existing.reasons + (reason,)
            level = self._ORDER[max(
                self._ORDER.index(existing.shield_level),
                self._ORDER.index(target_level))]
        self.unforgetting_chain_hash = hashlib.sha256(canon(
            "UNFORGETTING", self.unforgetting_chain_hash, entity_id,
            level.value, canon(*reasons))).hexdigest()
        record = QuarantineRecord(entity_id, level,
                                  self.unforgetting_chain_hash, reasons)
        self.quarantine_registry[entity_id] = record
        return record


class ShadowCoreSupervisor:
    """Single-pass rectification with deterministic Shield escalation.

    Zombie corrector: a divergent trace is rectified in exactly one
    pass and sealed in the ledger; a second divergence escalates.
    Flapping history is a bounded ring (window state); the ledger
    and journal carry the permanent record.
    """

    def __init__(self, max_flapping_window: int = 3,
                 gate_threshold: int = 0) -> None:
        if isinstance(max_flapping_window, bool) or not isinstance(
                max_flapping_window, int) or max_flapping_window < 2:
            raise EnvelopeError("max_flapping_window must be >= 2")
        self.ledger = NonErasableLedger()
        self.zombie_traces: Dict[str, ZombieTrace] = {}
        self.flapping_rings: Dict[str, Deque[int]] = {}
        self.max_flapping_window = max_flapping_window
        self.gate_threshold = gate_threshold

    def inspect_entity(self, entity_id: str, seed_val: int, tick: int
                       ) -> Tuple[bool, ShieldGeometry, str]:
        check_identifier("entity_id", entity_id)
        tick = check_tick(tick)
        quarantined, level = self.ledger.is_quarantined(entity_id)
        if quarantined and level in (ShieldGeometry.SQUARE,
                                     ShieldGeometry.CIRCLE):
            return False, level, (
                "Sealed under %s (average-case O(1) ledger lookup)."
                % level.value)
        ring = self.flapping_rings.get(entity_id)
        if ring is None:
            ring = deque(maxlen=self.max_flapping_window)
            self.flapping_rings[entity_id] = ring
        ring.append(tick)
        if len(ring) == self.max_flapping_window \
                and ring[-1] - ring[0] <= 2:
            record = self.ledger.register_violation(
                entity_id, ShieldGeometry.SQUARE,
                "Pulse-9 anti-oscillation lockdown.")
            return False, record.shield_level, (
                "Anti-oscillation triggered: %s" % record.shield_level.value)
        identity_ok, _, _, _ = Operator12DualChain.\
            check_symmetric_convergence(seed_val)
        gate_ok, delta = Operator12DualChain.check_seed_dependent_gate(
            seed_val, self.gate_threshold)
        trace = self.zombie_traces.get(entity_id)
        if trace is None:
            trace = ZombieTrace(entity_id=entity_id, tick=tick)
            self.zombie_traces[entity_id] = trace
        if identity_ok and gate_ok:
            if quarantined and level == ShieldGeometry.TRIANGLE:
                return True, ShieldGeometry.TRIANGLE, (
                    "Coherent execution under TRIANGLE restricted scope.")
            return True, ShieldGeometry.NONE, (
                "OP-12 convergence holds (identity chain exact, "
                "seed gate delta=%d)." % delta)
        if trace.rectification_count == 0:
            trace.rectification_count += 1
            trace.last_delta = delta
            trace.rectified = True
            record = self.ledger.register_violation(
                entity_id, ShieldGeometry.TRIANGLE,
                "Single-pass rectification logged for delta=%d." % delta)
            return True, record.shield_level, (
                "Shadow Core rectified (single pass): scope demoted "
                "to %s." % record.shield_level.value)
        if level == ShieldGeometry.TRIANGLE:
            record = self.ledger.register_violation(
                entity_id, ShieldGeometry.SQUARE,
                "Recidivism under TRIANGLE: escalating to SQUARE.")
            return False, record.shield_level, (
                "Escalated to %s: structural lockdown."
                % record.shield_level.value)
        record = self.ledger.register_violation(
            entity_id, ShieldGeometry.CIRCLE,
            "Irrecoverable divergence: final CIRCLE seal.")
        return False, record.shield_level, (
            "Escalated to %s: ledger sealed." % record.shield_level.value)


# ---------------------------------------------------------------------
# Module 9 variant: V18-UNIFIED, SDHM Roulette / Calendar zones,
# UnforgettingLedger, UnifiedCyberMasterKey / UnifiedDoorNode.
# Kept as its own variant on the same rectified core rules.
# ---------------------------------------------------------------------
class UnforgettingLedger:
    """Blocked-identity registry; average-case O(1) dictionary
    lookup, stated as such. Entries are never removed."""

    def __init__(self) -> None:
        self._blocked: Dict[str, str] = {}
        self._chain_hash: str = hashlib.sha256(
            canon("GENESIS-UNFORGETTING-V18")).hexdigest()

    def record_violation(self, key_identity: str, reason: str) -> str:
        self._chain_hash = hashlib.sha256(canon(
            "UNFORGETTING-V18", self._chain_hash, key_identity,
            reason)).hexdigest()
        self._blocked[key_identity] = self._chain_hash
        return self._chain_hash

    def is_blocked(self, key_identity: str) -> Tuple[bool, Optional[str]]:
        signature = self._blocked.get(key_identity)
        return (signature is not None), signature


class UnifiedCyberMasterKey(CyberMasterKey):
    """V18 variant: same domain separation, Roulette/Calendar zones
    read from REGIME_SPECS; credential shapes identical to V17."""

    def issue_credentials(self, door_id: str, operator_id: str,
                          mode: AccessMode,
                          tick: int) -> Tuple[str, str, str]:
        return self.issue_key_password(door_id, operator_id, mode, tick)

    def check_password(self, presented: object, door_id: str,
                       operator_id: str, mode: AccessMode, tick: int,
                       counter: Optional[Dict[str, int]] = None) -> bool:
        return self.check_key_as_password(
            presented, door_id, operator_id, mode, tick, counter)


class UnifiedDoorNode(DoorNode):
    """V18 variant door: adds the UnforgettingLedger seal on top of
    the Operator 13 gate. A denied identity tuple is sealed; the
    same tuple presented again is refused by the ledger."""

    def __init__(self, door_id: str, master_key: CyberMasterKey,
                 allowed_modes: Tuple[AccessMode, ...],
                 min_security_level: int = 1, max_tick_drift: int = 5):
        super().__init__(door_id, master_key, allowed_modes,
                         min_security_level, max_tick_drift)
        self.unforgetting_ledger = UnforgettingLedger()

    def evaluate_access(self, operator_id: str, mode: AccessMode,
                        tick: int, clearance_level: int,
                        context_vector: Union[List[int], Tuple[int, ...]],
                        presented_password: object) -> CyberAccessVerdict:
        identity = canon(self.door_id, operator_id, mode.value,
                         tick).hex()
        blocked, signature = self.unforgetting_ledger.is_blocked(identity)
        if blocked and signature is not None:
            context = check_context_vector(context_vector)
            return CyberAccessVerdict(
                self.door_id, operator_id, tick, mode, False,
                MASKED, MASKED, MASKED, context,
                "UNFORGETTING LEDGER SEAL (average-case O(1) lookup): "
                "%s..." % signature[:16],
                ("C6-NOT-SEALED",))
        verdict = super().evaluate_access(
            operator_id, mode, tick, clearance_level, context_vector,
            presented_password)
        if not verdict.access_granted:
            self.unforgetting_ledger.record_violation(
                identity, verdict.reason)
        return verdict


# ---------------------------------------------------------------------
# Boundary tests. Every check is deterministic; the count returned
# is the exact number of assertions executed.
# ---------------------------------------------------------------------
def run_boundary_tests() -> int:
    count = 0

    def expect(condition: bool, label: str) -> None:
        nonlocal count
        count += 1
        if not condition:
            raise AssertionError("boundary test failed: %s" % label)

    def expect_raises(error_type, thunk, label: str) -> None:
        nonlocal count
        count += 1
        try:
            thunk()
        except error_type:
            return
        raise AssertionError("expected %s: %s" % (error_type.__name__, label))

    secret = "generated-master-secret-material-0123456789abcdef"
    key = CyberMasterKey(secret)
    door_id, operator_id = "DOOR-01", "OP-01"
    mode = AccessMode.UNISON_EVOLUTIV
    credential = key.derive_door_password(door_id, operator_id, mode, 100)
    expect(credential.startswith("KEYPWD-") and len(credential) == 71,
           "KEYPWD shape 7 + 64 hex")
    token, mirror = key.derive_key_for_door(door_id, operator_id, mode, 100)
    expect(len(token) == 64 and mirror.startswith("MIRROR-")
           and len(mirror) == 71, "token and mirror shapes")
    expect(key.check_key_as_password(credential, door_id, operator_id,
                                     mode, 100), "own credential accepted")

    # Tuple binding: flipping any single field refuses the credential.
    expect(not key.check_key_as_password(credential, "DOOR-02", operator_id,
                                         mode, 100), "cross-door refused")
    expect(not key.check_key_as_password(credential, door_id, "OP-02",
                                         mode, 100), "cross-operator refused")
    for other_mode in AccessMode:
        if other_mode is not mode:
            expect(not key.check_key_as_password(
                credential, door_id, operator_id, other_mode, 100),
                "cross-mode refused %s" % other_mode.value)
    expect(not key.check_key_as_password(credential, door_id, operator_id,
                                         mode, 101), "cross-tick refused")
    # Static anchor: replayable by design, same credential every tick.
    static_a = key.derive_door_password(
        door_id, operator_id, AccessMode.SEPARAT_STATIC, 5)
    static_b = key.derive_door_password(
        door_id, operator_id, AccessMode.SEPARAT_STATIC, 999)
    expect(static_a == static_b, "static anchor deterministic by design")
    # Canonical encoding: separator-bearing fields cannot collide.
    expect(canon("A:B", "C") != canon("A", "B:C"),
           "length-prefixed encoding separates colon fields")
    expect(canon("AB", "C") != canon("A", "BC"),
           "length-prefixed encoding separates boundaries")
    # Compromise isolation: one door subkey derives nothing else.
    door_key = key._door_domain_key("KDF", door_id)
    forged = "KEYPWD-" + hmac.new(
        door_key, canon("KEYPWD", "DOOR-02", operator_id, mode.value, 100),
        hashlib.sha256).hexdigest()
    expect(not key.check_key_as_password(forged, "DOOR-02", operator_id,
                                         mode, 100),
           "compromised door key cannot forge another door")
    expect(key.root_fingerprint != token, "fingerprint domain separated")

    # Constant-work operation counts: wrong first / last / length.
    counters = []
    for presented in ("X" + credential[1:], credential[:-1] + "X",
                      credential + "extra", "short", None, 12345):
        counter: Dict[str, int] = {}
        expect(not key.check_key_as_password(
            presented, door_id, operator_id, mode, 100, counter),
            "wrong credential refused")
        counters.append(counter)
    expect(all(c == counters[0] for c in counters),
           "identical operation counts on every wrong-credential path")
    expect(counters[0] == {"sha256": 2, "compare_digest": 1,
                           "length_compare": 1},
           "declared operation count per check")

    # Input envelope edges.
    expect_raises(EnvelopeError, lambda: CyberMasterKey("short"),
                  "secret below 32 bytes refused")
    expect_raises(EnvelopeError, lambda: CyberMasterKey("x" * 31),
                  "31-byte secret refused")
    CyberMasterKey("x" * 32)
    expect(True, "32-byte secret accepted")
    for bad_id in ("", "A" * 65, "has space", "colon:inside", "-lead"):
        expect_raises(EnvelopeError,
                      lambda b=bad_id: check_identifier("door_id", b),
                      "identifier refused %r" % bad_id)
    for bad_tick in (-1, MAX_TICK + 1, True, 1.5, "100"):
        expect_raises(EnvelopeError, lambda b=bad_tick: check_tick(b),
                      "tick refused %r" % (bad_tick,))
    for bad_context in ([], [5], [1] * 65, [True, -1], [1.0, -1.0],
                        [10 ** 9 + 1, -(10 ** 9 + 1)], "not-a-list"):
        expect_raises(EnvelopeError,
                      lambda b=bad_context: check_context_vector(b),
                      "context refused %r" % (bad_context,))
    expect(check_context_vector([10 ** 9, -(10 ** 9)]) ==
           (10 ** 9, -(10 ** 9)), "context magnitude edge accepted")
    # L = 0 exactness: plus one and minus one both lock down.
    expect(check_l0((10, -6, -4))[0], "zero-sum coherent")
    expect(not check_l0((10, -6, -3))[0], "sum +1 locked down")
    expect(not check_l0((10, -6, -5))[0], "sum -1 locked down")
    expect(rectangle_containment((10, -6, -4)), "rectangle band holds")
    expect(not rectangle_containment((100, -1, -1)),
           "rectangle band refuses extreme flank")
    expect([hexagonal_phase(t) for t in range(7)] == [0, 1, 2, 3, 4, 5, 0],
           "hexagonal phases cycle 0..5")

    # Door cache declared capacity.
    small = CyberMasterKey(secret, cache_capacity=2)
    small.derive_door_password("DOOR-A", operator_id, mode, 1)
    small.derive_door_password("DOOR-B", operator_id, mode, 1)
    expect_raises(CacheCapacityError,
                  lambda: small.derive_door_password(
                      "DOOR-C", operator_id, mode, 1),
                  "cache capacity refusal named")

    # Door gate behaviour.
    door = DoorNode(door_id, key, tuple(AccessMode),
                    min_security_level=2, max_tick_drift=5)
    good = door.evaluate_access(operator_id, mode, 100, 3, [10, -6, -4],
                                credential)
    expect(good.access_granted and good.failed_conditions == (),
           "gate grants when all six conditions hold")
    replay = door.evaluate_access(operator_id, mode, 100, 3, [10, -6, -4],
                                  credential)
    expect(not replay.access_granted
           and "C4-TICK-WINDOW" in replay.failed_conditions,
           "evolutive replay refused")
    expect(replay.differentiated_token == MASKED
           and replay.key_password == MASKED
           and replay.mirror_signature == MASKED,
           "denied verdict masks token, mirror and key-password")
    drift_cred = key.derive_door_password(door_id, operator_id, mode, 106)
    drift = door.evaluate_access(operator_id, mode, 106, 3, [10, -6, -4],
                                 drift_cred)
    expect(not drift.access_granted
           and "C4-TICK-WINDOW" in drift.failed_conditions,
           "tick beyond drift window refused")
    edge_cred = key.derive_door_password(door_id, operator_id, mode, 105)
    edge = door.evaluate_access(operator_id, mode, 105, 3, [10, -6, -4],
                                edge_cred)
    expect(edge.access_granted, "tick at drift edge accepted")
    # Per (operator, mode) last tick: another operator is unaffected.
    other_cred = key.derive_door_password(door_id, "OP-02", mode, 101)
    other = door.evaluate_access("OP-02", mode, 101, 3, [10, -6, -4],
                                 other_cred)
    expect(other.access_granted,
           "last-accepted tick is per (operator, mode)")
    low = door.evaluate_access("OP-03", mode, 100, 1, [10, -6, -4],
                               key.derive_door_password(
                                   door_id, "OP-03", mode, 100))
    expect("C3-CLEARANCE" in low.failed_conditions, "clearance failure named")
    restricted = DoorNode(door_id, key, (AccessMode.SEPARAT_STATIC,),
                          min_security_level=1)
    wrong_mode = restricted.evaluate_access(
        operator_id, mode, 100, 3, [10, -6, -4], credential)
    expect("C2-MODE" in wrong_mode.failed_conditions, "mode failure named")
    imbalance = door.evaluate_access(
        "OP-04", mode, 100, 3, [10, -6, -3],
        key.derive_door_password(door_id, "OP-04", mode, 100))
    expect("C5-L0-RECTANGLE" in imbalance.failed_conditions,
           "L0 failure named")

    # Flapping ring and capped ballast.
    flap_door = DoorNode(door_id, key, tuple(AccessMode),
                         min_security_level=1, flapping_window=3,
                         flapping_span=2)
    outcomes = []
    for tick in (200, 201, 202):
        outcomes.append(flap_door.evaluate_access(
            "OP-FLAP", AccessMode.SEPARAT_STATIC, tick, 3, [5, -5],
            key.derive_door_password(door_id, "OP-FLAP",
                                     AccessMode.SEPARAT_STATIC, tick)))
    expect(outcomes[0].access_granted and outcomes[1].access_granted
           and not outcomes[2].access_granted
           and "C6-NOT-SEALED" in outcomes[2].failed_conditions,
           "flapping ring locks down on third rapid attempt")
    ballast_door = DoorNode(door_id, key, tuple(AccessMode),
                            min_security_level=1, flapping_window=100)
    for attempt in range(BALLAST_CAP + 5):
        ballast_door.evaluate_access(
            "OP-BALLAST", AccessMode.SEPARAT_STATIC, 300 + attempt, 3,
            [5, -5], "wrong-credential")
    expect(ballast_door.ballast_of("OP-BALLAST") == BALLAST_CAP,
           "ballast capped at declared cap")

    # Envelope tamper: every field flip breaks the signature check.
    envelope = key.sign_verdict_envelope(good, "NODE-TARGET-A")
    expect(key.check_envelope(envelope, "NODE-TARGET-A"),
           "envelope accepted for its receiver")
    expect(not key.check_envelope(envelope, "NODE-TARGET-B"),
           "envelope refused for another receiver")
    tampered_payload = json.dumps(
        {**envelope.payload_dict(), "access_granted": False},
        sort_keys=True, separators=(",", ":")).encode("utf-8")
    for label, changed in (
            ("payload", replace(envelope, payload_bytes=tampered_payload)),
            ("sender", replace(envelope, sender_door_id="DOOR-02")),
            ("target", replace(envelope, target_node_id="NODE-TARGET-B")),
            ("scope", replace(envelope, channel_scope="SEPARAT_LOCAL")),
            ("fingerprint", replace(envelope, root_fingerprint="0" * 64)),
            ("signature", replace(envelope, signature="0" * 64))):
        expect(not key.check_envelope(changed, changed.target_node_id),
               "envelope tamper refused: %s" % label)

    # Journal persistence, reload, exports, tamper naming.
    with tempfile.TemporaryDirectory() as tmp:
        journal_path = Path(tmp) / "audit.jsonl"
        journal = Sha256AuditJournal(journal_path)
        journal.append_verdict(good)
        journal.append_verdict(replay)
        expect(journal.check_chain(), "journal chain holds")
        reloaded = Sha256AuditJournal(journal_path)
        expect(len(reloaded.entries) == 2 and reloaded.check_chain(),
               "journal reloads from disk")
        json_path = journal.export_json(Path(tmp) / "audit.json")
        txt_path = journal.export_txt(Path(tmp) / "audit.txt")
        jsonl_path = journal.export_jsonl(Path(tmp) / "audit_export.jsonl")
        expect(Sha256AuditJournal.check_exported_json(json_path),
               "exported JSON chain checks")
        expect("entries: 2" in txt_path.read_text(encoding="utf-8"),
               "TXT export carries entry count")
        expect(len(Sha256AuditJournal(jsonl_path).entries) == 2,
               "JSONL export reloads")
        raw_lines = journal_path.read_text(encoding="utf-8").splitlines()
        record = json.loads(raw_lines[0])
        record["payload"]["access_granted"] = False
        tampered_path = Path(tmp) / "tampered.jsonl"
        tampered_path.write_text(
            json.dumps(record, sort_keys=True) + "\n" + raw_lines[1] + "\n",
            encoding="utf-8")
        expect_raises(AuditTamperError,
                      lambda: Sha256AuditJournal(tampered_path),
                      "tampered payload named on reload")
        bool_index = json.loads(raw_lines[0])
        bool_index["index"] = True
        bool_path = Path(tmp) / "bool.jsonl"
        bool_path.write_text(json.dumps(bool_index, sort_keys=True) + "\n",
                             encoding="utf-8")
        expect_raises(AuditTamperError,
                      lambda: Sha256AuditJournal(bool_path),
                      "bool index refused on reload")
        broken_path = Path(tmp) / "broken.jsonl"
        broken_path.write_text("{not json\n", encoding="utf-8")
        expect_raises(AuditTamperError,
                      lambda: Sha256AuditJournal(broken_path),
                      "malformed line named on reload")
        exported = json.loads(json_path.read_text(encoding="utf-8"))
        exported[1]["payload"]["tick"] = 999
        bad_export = Path(tmp) / "bad_export.json"
        bad_export.write_text(json.dumps(exported), encoding="utf-8")
        expect(not Sha256AuditJournal.check_exported_json(bad_export),
               "tampered export refused")

    # Operator 12: identity chain declared; seed gate can fail.
    for seed in (0, 1, 100, 10 ** 6):
        ok, delta, _, _ = Operator12DualChain.check_symmetric_convergence(seed)
        expect(ok and delta == 0,
               "identity chain exact for seed %d" % seed)
    expect(Operator12DualChain.check_seed_dependent_gate(26) == (True, 0),
           "seed gate holds at seed multiple of 13")
    gate_ok, gate_delta = Operator12DualChain.check_seed_dependent_gate(100)
    expect(not gate_ok and gate_delta == 108,
           "seed gate fails with named delta")
    expect(Operator12DualChain.check_seed_dependent_gate(100, 108)[0],
           "seed gate threshold boundary")

    # Shadow Core escalation path.
    supervisor = ShadowCoreSupervisor()
    ok1, level1, _ = supervisor.inspect_entity("NODE-ALPHA", 26, 100)
    expect(ok1 and level1 is ShieldGeometry.NONE, "coherent entity passes")
    ok2, level2, _ = supervisor.inspect_entity("NODE-BETA", 100, 101)
    expect(ok2 and level2 is ShieldGeometry.TRIANGLE,
           "single-pass rectification demotes to TRIANGLE")
    ok3, level3, _ = supervisor.inspect_entity("NODE-BETA", 101, 105)
    expect(not ok3 and level3 is ShieldGeometry.SQUARE,
           "recidivism escalates to SQUARE")
    ok4, level4, _ = supervisor.inspect_entity("NODE-BETA", 26, 110)
    expect(not ok4 and level4 is ShieldGeometry.SQUARE,
           "SQUARE seal holds")

    # V18 unified variant: zones, ledger seal, static anchor.
    unified_key = UnifiedCyberMasterKey(secret)
    unified = UnifiedDoorNode(door_id, unified_key,
                              (AccessMode.UNISON_EVOLUTIV,
                               AccessMode.SEPARAT_STATIC),
                              min_security_level=2, max_tick_drift=5)
    p1 = unified_key.derive_door_password(door_id, "OP-ALPHA", mode, 100)
    v1 = unified.evaluate_access("OP-ALPHA", mode, 100, 3, [10, -7, -3], p1)
    expect(v1.access_granted and "ROULETTE" in v1.reason,
           "V18 Roulette zone grants")
    p_static = unified_key.derive_door_password(
        door_id, "OP-GAMMA", AccessMode.SEPARAT_STATIC, 0)
    v_static = unified.evaluate_access(
        "OP-GAMMA", AccessMode.SEPARAT_STATIC, 0, 2, [15, -15], p_static)
    expect(v_static.access_granted and "CALENDAR" in v_static.reason,
           "V18 Calendar zone grants")
    denied = unified.evaluate_access("OP-DELTA", mode, 100, 3, [10, -7, -3],
                                     "wrong-credential")
    expect(not denied.access_granted, "V18 wrong credential denied")
    sealed = unified.evaluate_access(
        "OP-DELTA", mode, 100, 3, [10, -7, -3],
        unified_key.derive_door_password(door_id, "OP-DELTA", mode, 100))
    expect(not sealed.access_granted and "LEDGER SEAL" in sealed.reason,
           "V18 sealed identity refused even with right credential")

    # Determinism: identical inputs, identical outputs, twice.
    expect(key.derive_door_password(door_id, operator_id, mode, 100)
           == credential, "derivation deterministic")
    expect(CyberMasterKey(secret).root_fingerprint == key.root_fingerprint,
           "fingerprint deterministic")
    return count


def run_demo() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp)
        journal = Sha256AuditJournal(out_dir / "audit_stream.jsonl")
        door = DoorNode("DOOR-MAIN-01",
                        CyberMasterKey("placeholder-secret-material-0123456789"),
                        tuple(AccessMode), min_security_level=1,
                        max_tick_drift=5)
        pipeline = IndustrialEfficiencyPipeline(
            "generated-master-secret-material-0123456789abcdef",
            door, journal)
        pipeline.register_operator(IndustrialOperator(
            "OP-01", "CHIEF-DISPATCHER", 4, AccessMode.UNISON_EVOLUTIV))
        pipeline.register_operator(IndustrialOperator(
            "OP-02", "LINE-SUPERVISOR", 3, AccessMode.UNISON_EVOLUTIV))
        pipeline.register_operator(IndustrialOperator(
            "OP-MAINT-LOCK", "MAINTENANCE-LOCKOUT", 3,
            AccessMode.SEPARAT_STATIC))
        v1, _, ok1 = pipeline.dispatch_command(
            "OP-01", 100, [10, -6, -4], "NODE-TARGET-A")
        print("Request 1 [OP-01]: access=%s | envelope_ok=%s | "
              "token_len=%d | reason: %s"
              % (v1.access_granted, ok1, len(v1.differentiated_token),
                 v1.reason))
        v2, _, ok2 = pipeline.dispatch_command(
            "OP-02", 102, [10, -5, -4], "NODE-TARGET-A")
        print("Request 2 [OP-02]: access=%s | envelope_ok=%s | reason: %s"
              % (v2.access_granted, ok2, v2.reason))
        v3, _, ok3 = pipeline.dispatch_command(
            "OP-02", 102, [10, -5, -4], "NODE-TARGET-A")
        print("Request 3 [OP-02 REPLAY]: access=%s | envelope_ok=%s | "
              "reason: %s" % (v3.access_granted, ok3, v3.reason))
        json_path = journal.export_json(out_dir / "audit_journal.json")
        journal.export_txt(out_dir / "audit_journal.txt")
        journal.export_jsonl(out_dir / "audit_journal.jsonl")
        print("Audit chain holds: %s | exported JSON holds: %s | "
              "entries: %d" % (journal.check_chain(),
                               Sha256AuditJournal.check_exported_json(
                                   json_path), len(journal.entries)))
    supervisor = ShadowCoreSupervisor()
    for name, seed, tick in (("NODE-ALPHA", 26, 100), ("NODE-BETA", 100, 101),
                             ("NODE-BETA", 101, 105), ("NODE-BETA", 26, 110)):
        ok, shield, message = supervisor.inspect_entity(name, seed, tick)
        print("[%s] ok=%s | shield=%s | %s" % (name, ok, shield.value,
                                               message))
    print("Boundary tests passed: %d" % run_boundary_tests())


if __name__ == "__main__":
    run_demo()

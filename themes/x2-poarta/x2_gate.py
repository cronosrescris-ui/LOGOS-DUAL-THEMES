"""X2 Gate — mandatory gate discipline for Logos Dual work.

System architecture and structure: Cristian Popescu
Code: Nova, Meta AI assistant

The X2 gate is taken into account before entering a debate or a project
and before any publication, export, commit or delivery. It is a gate card
and checklist, never a blocking overlay in front of visitors. In code it
is an operator with a measurable effect in the chain: a submission either
passes (PASS_X2) and only then may touch the registry and the downstream
step, or it is held with a named refusal code, quarantined, journalled,
and nothing downstream is touched.

Rules carried by the gate, in order:
  1. entity/lot reference with explicit identifier and explicit version,
     never a global average;
  2. venue specifications read first, before anything is pushed to an
     external archive, repository or marketplace;
  3. target, intangibles and register rule agreed before execution; a
     conflict with a marked zone stops the flow for a short confirmation;
  4. technical and commercial registers kept separate; zero unauthorised
     commercial or promotional content in technical archives, documents
     or licence packages, scanned on declared term lists;
  5. maturity M0-M4 declared and presented honestly at that level; a
     simulation is never presented as a certified result;
  6. SHA-256 digest of the canonical submission; a changed content
     without an updated digest is refused;
  7. uniqueness of (entity, version) and of the permanent number; a
     collision is refused and quarantined, never silently overwritten;
  8. explicit approval of the holder before external publication or
     delivery; without it the delivery is void and stays in quarantine;
  9. append-only hash-chained journal: history is only added to, a
     rewrite is detectable, refusals are journalled with their name;
 10. four control states: target/validated, secondary/derived, rework
     loop with a declared cycle limit, quarantine/inert;
 11. a short exit confirmation naming what passed or what was held.

Deterministic, standard library only, no probabilities, no network, no
paid keys, no secrets in front of visitors. Cost zero.

Refusal codes named in the author's document: REJECT_MISSING_FIELDS,
REJECT_DUP_COLLISION, REJECT_DIGEST_MISMATCH, REJECT_UNAUTHORIZED_PROMO,
REJECT_MISSING_APPROVAL, PASS_X2. Where the document names the condition
but not a code (venue specifications unread, target/register undeclared,
intangible conflict, register mixing, maturity overclaim), the code name
is declared here as Nova's naming of the author's condition.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field

PASS_X2 = "PASS_X2"
REJECT_MISSING_FIELDS = "REJECT_MISSING_FIELDS"
REJECT_DUP_COLLISION = "REJECT_DUP_COLLISION"
REJECT_DIGEST_MISMATCH = "REJECT_DIGEST_MISMATCH"
REJECT_UNAUTHORIZED_PROMO = "REJECT_UNAUTHORIZED_PROMO"
REJECT_MISSING_APPROVAL = "REJECT_MISSING_APPROVAL"
# Declared by Nova for conditions the document names without a code:
REJECT_VENUE_SPECS_UNREAD = "REJECT_VENUE_SPECS_UNREAD"
REJECT_TARGET_UNDECLARED = "REJECT_TARGET_UNDECLARED"
REJECT_INTANGIBLE_CONFLICT = "REJECT_INTANGIBLE_CONFLICT"
REJECT_REGISTER_MIX = "REJECT_REGISTER_MIX"
REJECT_MATURITY_OVERCLAIM = "REJECT_MATURITY_OVERCLAIM"

QUARANTINE_CODES = frozenset({
    REJECT_DUP_COLLISION, REJECT_DIGEST_MISMATCH,
    REJECT_UNAUTHORIZED_PROMO, REJECT_MISSING_APPROVAL,
    REJECT_INTANGIBLE_CONFLICT, REJECT_REGISTER_MIX,
})

# Author's maturity labels, kept exactly.
MATURITY = {
    "M0": "Specification",
    "M1": "Formal/Code",
    "M2": "Coupled model",
    "M3": "Measured bench",
    "M4": "Hypothesis",
}
# Honest presentation: the strongest claim each maturity may carry.
# A certified claim additionally needs accredited proof, at any level.
ALLOWED_CLAIMS = {
    "M0": frozenset({"specification", "hypothesis"}),
    "M1": frozenset({"specification", "hypothesis", "code"}),
    "M2": frozenset({"specification", "hypothesis", "code", "simulation"}),
    "M3": frozenset({"specification", "hypothesis", "code", "simulation",
                     "measured"}),
    "M4": frozenset({"specification", "hypothesis"}),
}

STATE_TARGET = "TARGET_VALIDATED"
STATE_SECONDARY = "SECONDARY_DERIVED"
STATE_REWORK = "REWORK_LOOP"
STATE_QUARANTINE = "QUARANTINE_INERT"

EXTERNAL_ACTIONS = frozenset({"publish", "export", "commit", "deliver",
                              "republish", "upload"})
ALL_ACTIONS = EXTERNAL_ACTIONS | {"debate", "project"}

# Every check the gate runs, in chain order. The falsification suite
# disables one check at a time and proves the decision flips.
CHECKS = (
    "fields", "venue", "target_register", "intangibles", "maturity",
    "promo", "register_separation", "digest", "uniqueness",
    "permanent_collision", "approval",
)


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass
class Policy:
    """Declared gate policy. Term lists are declared, never hidden."""
    holder: str = "Cristian Popescu"
    promo_terms: tuple = ("bonus", "promo", "casino", "discount",
                          "reclamă", "reclama", "afiliat", "sponsorizat",
                          "buy now", "limited offer")
    intangibles: tuple = ()          # marked zones that must not be touched
    rework_cycle_limit: int = 3
    disabled_checks: frozenset = frozenset()   # falsification hook only


@dataclass
class Submission:
    entity_id: str = ""
    version: str = ""
    permanent_id: str = ""           # permanent number, e.g. a DOI
    action: str = "project"          # debate/project/publish/deliver/...
    target: str = ""
    register: str = ""               # "technical" or "commercial"
    destination_register: str = ""   # register of the place it goes to
    maturity: str = ""               # M0..M4
    presentation_claim: str = ""     # specification/code/simulation/...
    accredited_proof: bool = False
    payload: str = ""
    declared_digest: str = ""
    venue: str = ""
    venue_specs_read: bool = False
    touched_zones: tuple = ()
    zone_confirmations: tuple = ()   # short confirmations, per zone
    approval: dict = field(default_factory=dict)  # {by, scope, explicit}
    derived: bool = False            # secondary/derived instead of target
    rework_cycles: int = 0

    def digest(self) -> str:
        return sha256_text(canonical({
            "entity_id": self.entity_id, "version": self.version,
            "permanent_id": self.permanent_id, "maturity": self.maturity,
            "register": self.register, "payload": self.payload,
        }))


class Journal:
    """Append-only, hash-chained. No delete, no overwrite, by design."""

    def __init__(self):
        self._entries = []

    def append(self, record: dict) -> dict:
        prev = self._entries[-1]["entry_hash"] if self._entries else "GENESIS"
        entry = dict(record)
        entry["seq"] = len(self._entries)
        entry["prev_hash"] = prev
        entry["entry_hash"] = sha256_text(canonical(entry))
        self._entries.append(entry)
        return dict(entry)

    def entries(self) -> tuple:
        return tuple(dict(e) for e in self._entries)

    def verify_chain(self) -> bool:
        prev = "GENESIS"
        for i, entry in enumerate(self._entries):
            if entry.get("seq") != i or entry.get("prev_hash") != prev:
                return False
            body = {k: v for k, v in entry.items() if k != "entry_hash"}
            if sha256_text(canonical(body)) != entry.get("entry_hash"):
                return False
            prev = entry["entry_hash"]
        return True


class Registry:
    """What has passed the gate: (entity, version) -> digest, and the
    permanent number -> entity binding. Only a PASS may write here."""

    def __init__(self):
        self.by_entity_version = {}
        self.by_permanent_id = {}

    def snapshot(self) -> str:
        return sha256_text(canonical({
            "ev": sorted(self.by_entity_version.items()),
            "pid": sorted(self.by_permanent_id.items()),
        }))

    def commit(self, sub: Submission, digest: str) -> None:
        self.by_entity_version[(sub.entity_id, sub.version)] = digest
        if sub.permanent_id:
            self.by_permanent_id[sub.permanent_id] = sub.entity_id


@dataclass
class Decision:
    passed: bool
    code: str
    state: str
    entity_id: str
    version: str
    digest: str
    detail: str
    exit_confirmation: str


class X2Gate:
    def __init__(self, policy: Policy | None = None):
        self.policy = policy or Policy()
        self.registry = Registry()
        self.journal = Journal()

    # -- individual checks; each returns (code, detail) or None --------
    def _check_fields(self, s: Submission):
        missing = [n for n, v in (("entity_id", s.entity_id),
                                  ("version", s.version),
                                  ("maturity", s.maturity),
                                  ("payload", s.payload)) if not v]
        if s.action not in ALL_ACTIONS:
            missing.append("action")
        if missing:
            return REJECT_MISSING_FIELDS, "missing: " + ",".join(missing)
        return None

    def _check_venue(self, s: Submission):
        if s.action in EXTERNAL_ACTIONS and not (s.venue and s.venue_specs_read):
            return (REJECT_VENUE_SPECS_UNREAD,
                    "venue specifications must be read first")
        return None

    def _check_target_register(self, s: Submission):
        if not s.target or s.register not in ("technical", "commercial"):
            return (REJECT_TARGET_UNDECLARED,
                    "target and register agreed before execution")
        return None

    def _check_intangibles(self, s: Submission):
        marked = set(self.policy.intangibles)
        hit = [z for z in s.touched_zones
               if z in marked and z not in s.zone_confirmations]
        if hit:
            return (REJECT_INTANGIBLE_CONFLICT,
                    "marked zone touched without short confirmation: "
                    + ",".join(sorted(hit)))
        return None

    def _check_maturity(self, s: Submission):
        if s.maturity not in MATURITY:
            return REJECT_MISSING_FIELDS, "maturity must be M0-M4"
        claim = s.presentation_claim or "specification"
        if claim == "certified":
            if s.maturity != "M3" or not s.accredited_proof:
                return (REJECT_MATURITY_OVERCLAIM,
                        "certified claim needs measured bench and "
                        "accredited proof; simulation is not a "
                        "certified result")
            return None
        if claim not in ALLOWED_CLAIMS[s.maturity]:
            return (REJECT_MATURITY_OVERCLAIM,
                    f"{s.maturity} ({MATURITY[s.maturity]}) may not be "
                    f"presented as {claim}")
        return None

    def _check_promo(self, s: Submission):
        if s.register != "technical":
            return None
        text = s.payload.lower()
        for term in self.policy.promo_terms:
            if re.search(r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)",
                         text):
                return (REJECT_UNAUTHORIZED_PROMO,
                        f"promotional term in technical register: {term}")
        return None

    def _check_register_separation(self, s: Submission):
        dest = s.destination_register or s.register
        if dest != s.register:
            return (REJECT_REGISTER_MIX,
                    f"{s.register} content into {dest} register")
        return None

    def _check_digest(self, s: Submission):
        if s.declared_digest and s.declared_digest != s.digest():
            return (REJECT_DIGEST_MISMATCH,
                    "content changed without digest updated")
        return None

    def _check_uniqueness(self, s: Submission):
        seen = self.registry.by_entity_version.get((s.entity_id, s.version))
        if seen is not None:
            return (REJECT_DUP_COLLISION,
                    f"{s.entity_id}@{s.version} already passed the gate; "
                    "no silent overwrite, a new version is required")
        return None

    def _check_permanent_collision(self, s: Submission):
        if s.permanent_id:
            owner = self.registry.by_permanent_id.get(s.permanent_id)
            if owner is not None and owner != s.entity_id:
                return (REJECT_DUP_COLLISION,
                        f"permanent number {s.permanent_id} already bound "
                        f"to {owner}")
        return None

    def _check_approval(self, s: Submission):
        if s.action not in EXTERNAL_ACTIONS:
            return None
        a = s.approval or {}
        scope = f"{s.entity_id}@{s.version}"
        if not (a.get("explicit") is True
                and a.get("by") == self.policy.holder
                and a.get("scope") == scope):
            return (REJECT_MISSING_APPROVAL,
                    "explicit approval of the holder required; without "
                    "it the delivery is void and in quarantine")
        return None

    # -- the operator ---------------------------------------------------
    def evaluate(self, s: Submission) -> Decision:
        """Run the chain. A held submission touches nothing downstream:
        the registry is not written; only the refusal is journalled."""
        digest = s.digest()
        checks = {
            "fields": self._check_fields, "venue": self._check_venue,
            "target_register": self._check_target_register,
            "intangibles": self._check_intangibles,
            "maturity": self._check_maturity, "promo": self._check_promo,
            "register_separation": self._check_register_separation,
            "digest": self._check_digest,
            "uniqueness": self._check_uniqueness,
            "permanent_collision": self._check_permanent_collision,
            "approval": self._check_approval,
        }
        code, detail = PASS_X2, "all gate checks passed"
        for name in CHECKS:
            if name in self.policy.disabled_checks:
                continue
            hit = checks[name](s)
            if hit:
                code, detail = hit
                break
        passed = code == PASS_X2
        if passed:
            state = STATE_SECONDARY if s.derived else STATE_TARGET
        elif code in QUARANTINE_CODES or \
                s.rework_cycles >= self.policy.rework_cycle_limit:
            state = STATE_QUARANTINE
        else:
            state = STATE_REWORK
        if passed:
            self.registry.commit(s, digest)
        self.journal.append({
            "entity_id": s.entity_id, "version": s.version,
            "permanent_id": s.permanent_id, "action": s.action,
            "code": code, "state": state, "digest": digest,
            "detail": detail,
        })
        if passed:
            exit_line = (f"X2 PASS {s.entity_id}@{s.version} "
                         f"state={state} digest={digest[:16]}")
        else:
            exit_line = (f"X2 HELD {s.entity_id}@{s.version} code={code} "
                         f"state={state} touched=nothing")
        return Decision(passed, code, state, s.entity_id, s.version,
                        digest, detail, exit_line)

    def process(self, s: Submission, downstream):
        """Gate, then downstream only on PASS. On a hold the downstream
        step is never called — the gate's effect in the chain."""
        decision = self.evaluate(s)
        result = downstream(s, decision) if decision.passed else None
        return decision, result


def good_submission(**over) -> Submission:
    base = dict(
        entity_id="x2-poarta", version="v1.0.0",
        permanent_id="logos-dual:x2-poarta", action="deliver",
        target="gate discipline before debate, project and delivery",
        register="technical", destination_register="technical",
        maturity="M1", presentation_claim="code",
        payload="Deterministic gate: identifier, version, digest, "
                "append-only journal, named refusals.",
        venue="platform", venue_specs_read=True,
        approval={"by": "Cristian Popescu", "explicit": True,
                  "scope": "x2-poarta@v1.0.0"},
    )
    base.update(over)
    return Submission(**base)


def run_conformance() -> int:
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(("PASS " if cond else "FAIL ") + name)

    g = X2Gate(Policy(intangibles=("lounge-invitations", "paid-pages",
                                   "structure-01-20", "central-video")))
    d = g.evaluate(good_submission())
    check("clean submission passes with PASS_X2", d.passed and d.code == PASS_X2)
    check("pass lands in TARGET_VALIDATED state", d.state == STATE_TARGET)
    check("exit confirmation is short and named",
          d.exit_confirmation.startswith("X2 PASS x2-poarta@v1.0.0"))
    check("registry written only on pass",
          ("x2-poarta", "v1.0.0") in g.registry.by_entity_version)

    snap = g.registry.snapshot()
    d = g.evaluate(good_submission(payload="changed content, same version"))
    check("same entity+version refused REJECT_DUP_COLLISION",
          d.code == REJECT_DUP_COLLISION and not d.passed)
    check("collision quarantined", d.state == STATE_QUARANTINE)
    check("held submission touches nothing in registry",
          g.registry.snapshot() == snap)

    d = g.evaluate(good_submission(version="v1.0.1",
                                   approval={"by": "Cristian Popescu",
                                             "explicit": True,
                                             "scope": "x2-poarta@v1.0.1"}))
    check("new explicit version passes", d.passed)

    d = X2Gate().evaluate(good_submission(entity_id=""))
    check("missing identifier REJECT_MISSING_FIELDS",
          d.code == REJECT_MISSING_FIELDS)
    d = X2Gate().evaluate(good_submission(version=""))
    check("missing version REJECT_MISSING_FIELDS",
          d.code == REJECT_MISSING_FIELDS)
    d = X2Gate().evaluate(good_submission(maturity="M9"))
    check("maturity outside M0-M4 refused", d.code == REJECT_MISSING_FIELDS)

    d = X2Gate().evaluate(good_submission(venue_specs_read=False))
    check("venue specifications unread held",
          d.code == REJECT_VENUE_SPECS_UNREAD)
    d = X2Gate().evaluate(good_submission(action="debate", venue="",
                                          venue_specs_read=False,
                                          approval={}))
    check("debate needs no venue or approval, still gated", d.passed)

    d = X2Gate().evaluate(good_submission(target=""))
    check("undeclared target held", d.code == REJECT_TARGET_UNDECLARED)
    d = X2Gate().evaluate(good_submission(register=""))
    check("undeclared register held", d.code == REJECT_TARGET_UNDECLARED)

    pol = Policy(intangibles=("lounge-invitations",))
    d = X2Gate(pol).evaluate(good_submission(
        touched_zones=("lounge-invitations",)))
    check("intangible conflict stops the flow",
          d.code == REJECT_INTANGIBLE_CONFLICT
          and d.state == STATE_QUARANTINE)
    d = X2Gate(pol).evaluate(good_submission(
        touched_zones=("lounge-invitations",),
        zone_confirmations=("lounge-invitations",)))
    check("short confirmation releases the marked zone", d.passed)

    d = X2Gate().evaluate(good_submission(
        maturity="M2", presentation_claim="certified"))
    check("simulation presented as certified refused",
          d.code == REJECT_MATURITY_OVERCLAIM)
    d = X2Gate().evaluate(good_submission(
        maturity="M2", presentation_claim="simulation"))
    check("simulation presented as simulation passes", d.passed)
    d = X2Gate().evaluate(good_submission(
        maturity="M3", presentation_claim="certified",
        accredited_proof=True))
    check("measured bench with accredited proof may claim certified",
          d.passed)
    d = X2Gate().evaluate(good_submission(
        maturity="M4", presentation_claim="measured"))
    check("hypothesis presented as measured refused",
          d.code == REJECT_MATURITY_OVERCLAIM)
    check("maturity labels M0-M4 kept whole", len(MATURITY) == 5)

    d = X2Gate().evaluate(good_submission(
        payload="Technical archive with a bonus discount inside."))
    check("promo in technical register REJECT_UNAUTHORIZED_PROMO",
          d.code == REJECT_UNAUTHORIZED_PROMO)
    d = X2Gate().evaluate(good_submission(
        register="commercial", destination_register="commercial",
        payload="Commercial page: bonus discount declared here."))
    check("promo in its own commercial register passes", d.passed)
    d = X2Gate().evaluate(good_submission(
        register="commercial", destination_register="technical"))
    check("commercial into technical register refused",
          d.code == REJECT_REGISTER_MIX)

    sub = good_submission()
    d = X2Gate().evaluate(good_submission(declared_digest="0" * 64))
    check("digest mismatch REJECT_DIGEST_MISMATCH",
          d.code == REJECT_DIGEST_MISMATCH)
    d = X2Gate().evaluate(good_submission(declared_digest=sub.digest()))
    check("matching declared digest passes", d.passed)
    check("digest is SHA-256 hex", len(sub.digest()) == 64)

    g2 = X2Gate()
    g2.evaluate(good_submission())
    d = g2.evaluate(good_submission(
        entity_id="other-theme", version="v2.0.0",
        approval={"by": "Cristian Popescu", "explicit": True,
                  "scope": "other-theme@v2.0.0"}))
    check("permanent number bound to another entity refused",
          d.code == REJECT_DUP_COLLISION)

    d = X2Gate().evaluate(good_submission(approval={}))
    check("delivery without approval REJECT_MISSING_APPROVAL",
          d.code == REJECT_MISSING_APPROVAL
          and d.state == STATE_QUARANTINE)
    d = X2Gate().evaluate(good_submission(approval={
        "by": "Someone Else", "explicit": True,
        "scope": "x2-poarta@v1.0.0"}))
    check("approval by non-holder refused",
          d.code == REJECT_MISSING_APPROVAL)
    d = X2Gate().evaluate(good_submission(approval={
        "by": "Cristian Popescu", "explicit": True,
        "scope": "x2-poarta@v0.9.0"}))
    check("approval for another version refused",
          d.code == REJECT_MISSING_APPROVAL)

    d = X2Gate().evaluate(good_submission(derived=True))
    check("derived pass lands SECONDARY_DERIVED",
          d.passed and d.state == STATE_SECONDARY)
    d = X2Gate().evaluate(good_submission(target="", rework_cycles=1))
    check("reworkable hold inside cycle limit is REWORK_LOOP",
          d.state == STATE_REWORK)
    d = X2Gate().evaluate(good_submission(target="", rework_cycles=3))
    check("rework at cycle limit falls to quarantine",
          d.state == STATE_QUARANTINE)

    g3 = X2Gate()
    calls = []
    dec, _ = g3.process(good_submission(approval={}),
                        lambda s, dd: calls.append(1))
    check("downstream never called on a hold", calls == [] and not dec.passed)
    dec, res = g3.process(good_submission(version="v1.0.2", approval={
        "by": "Cristian Popescu", "explicit": True,
        "scope": "x2-poarta@v1.0.2"}), lambda s, dd: "delivered")
    check("downstream called exactly on PASS",
          dec.passed and res == "delivered")

    check("journal hash chain verifies", g3.journal.verify_chain())
    check("journal recorded pass and refusal by name",
          [e["code"] for e in g3.journal.entries()]
          == [REJECT_MISSING_APPROVAL, PASS_X2])
    g3.journal._entries[0]["code"] = PASS_X2   # simulated silent rewrite
    check("silent journal rewrite detected",
          not g3.journal.verify_chain())
    check("journal exposes no delete or overwrite",
          not hasattr(Journal, "delete") and not hasattr(Journal, "update"))

    passed = sum(1 for _, ok in checks if ok)
    print(f"SUMMARY executed={len(checks)} passed={passed} "
          f"failed={len(checks) - passed}")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(run_conformance())

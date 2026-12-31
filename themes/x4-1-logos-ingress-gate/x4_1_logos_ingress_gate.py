#!/usr/bin/env python3
"""X4/1 - LOGOS INGRESS GATE (LIG-01) Neutral Industrial
Specification & Runtime V6 - deterministic reference engine.

Architecture: Cristian Popescu. Code: Nova, Meta AI assistant.
Contributions acknowledged: Gemini and DeepSeek.

A deterministic ingress and arbitration layer between reasoning
engines and stateful enterprise systems. Locked by default.
Guidance, never a muzzle: reasoning and proposal always pass in
their own zone; the gate holds only the unconfirmed mutation,
by name. The same discipline serves a small assistant and a large
one, so it works properly from the first day inside a system.

Declared additions by Nova, under the author's guidance, each with
an effect in the chain and a falsification check: the proposal
zone that always passes, the generic implementation table
(every differentiation in a declared table the engine reads:
the signal that must not be flattened, the hard criteria, the
venue specifications read first, the register, the
intangibles, the thresholds, the approval required), and the authority
signature bound to the card digest, consumed once.

Standard library only. No probability, no silent repair.
"""
from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass, field

THEME = "X4/1 - LOGOS INGRESS GATE (LIG-01)"
SPEC_ID = "LIG-01-SPEC-V6"
GENESIS = hashlib.sha256(b"LIG-01-V6-GENESIS").hexdigest()

PASS, HOLD, BLOCK = "PASS", "HOLD", "BLOCK"
COLOR = {PASS: "GREEN", HOLD: "YELLOW", BLOCK: "RED"}
HTTP = {PASS: 200, HOLD: 202, BLOCK: 422}

# Named refusals. A refusal is never a silent repair.
EPERM_NO_SPEC = "EPERM_LIG_NO_SPEC"
EPERM_DIFF_MISSING = "EPERM_LIG_DIFF_MISSING"
EPERM_DIGEST_MISMATCH = "EPERM_LIG_DIGEST_MISMATCH"
EPERM_DUP_COLLISION = "EPERM_LIG_DUP_COLLISION"
EPERM_QUARANTINE_REPLAY = "EPERM_LIG_QUARANTINE_REPLAY"
EPERM_POLICY = "EPERM_LIG_POLICY_VIOLATION"
EPERM_QUORUM = "EPERM_LIG_QUORUM_CONFLICT"
EPERM_AUTH = "EPERM_LIG_AUTH_REQUIRED"
EPERM_LEDGER = "EPERM_LIG_LEDGER_BREAK"
EPERM_SECRET_VALUE = "EPERM_LIG_SECRET_VALUE_IN_TABLE"
# X2 guidance gate refusals, carried in the chain.
REJECT_MISSING_FIELDS = "REJECT_MISSING_FIELDS"
REJECT_DUP_COLLISION = "REJECT_DUP_COLLISION"
REJECT_DIGEST_MISMATCH = "REJECT_DIGEST_MISMATCH"
REJECT_UNAUTHORIZED_PROMO = "REJECT_UNAUTHORIZED_PROMO"
REJECT_MISSING_APPROVAL = "REJECT_MISSING_APPROVAL"


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canon(obj) -> bytes:
    return json.dumps(obj, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


# ------------------------------------------------------------------
# Implementation table (declared addition by Nova, under the
# author's guidance). The engine is generic and neutral: it
# carries no buried domain. Every differentiation lives in the
# declared implementation table (implementation_table.json),
# read by the engine and modifiable by anyone at their own
# place without touching the engine - add a row, change a
# threshold, rename the signal that must not be flattened.
# The fluctuation is already accounted for: each row names the
# signal that must never be flattened in that domain, the hard
# criteria, the venue specifications read first, the register,
# the intangibles, the thresholds and the approval required.
# Examples are a starting table, never a limit.
# ------------------------------------------------------------------
import os


@dataclass(frozen=True)
class Row:
    row_id: str
    domain: str
    tier: int
    signal_not_flattened: str
    promo_forbidden: bool
    single_author: bool
    mass_balance_exact: bool
    maturity_required: bool
    venue_specs_first: bool
    register: str
    intangibles: tuple
    delegated_amount_limit: int
    noise_floor: int
    approval_required: bool
    key_references: tuple = ()



_FORBIDDEN_FIELDS = {"password", "secret", "secret_value",
                     "api_key", "apikey", "token_value",
                     "private_key", "credential_value"}
_SECRET_PATTERNS = ("sk-", "ghp_", "AKIA", "-----BEGIN",
                    "xoxb-", "AIza")


def _refuse_secret_values(node):
    """The table carries the reference of a key, never its
    value: the server variable name, who holds it, what it
    opens, when it rotates, what is revoked. The value lives
    only in server variables or a secret vault. A secret value
    placed in the table is refused by name."""
    if isinstance(node, dict):
        for key, val in node.items():
            if key.lower() in _FORBIDDEN_FIELDS and val:
                raise ValueError(EPERM_SECRET_VALUE + ": field "
                                 + key)
            _refuse_secret_values(val)
    elif isinstance(node, list):
        for val in node:
            _refuse_secret_values(val)
    elif isinstance(node, str):
        for pat in _SECRET_PATTERNS:
            if pat in node:
                raise ValueError(EPERM_SECRET_VALUE
                                 + ": secret pattern in table")
        if len(node) >= 40 and all(
                c in "0123456789abcdef" for c in node.lower()):
            raise ValueError(EPERM_SECRET_VALUE
                             + ": long hex value in table")


def load_table(path=None):
    """Read the implementation table. A modified or extended
    table works with the same engine, unchanged."""
    if path is None:
        path = os.path.join(os.path.dirname(
            os.path.abspath(__file__)),
            "implementation_table.json")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    _refuse_secret_values(data)
    rows = {}
    for r in data["rows"]:
        crit = r["hard_criteria"]
        thr = r["thresholds"]
        rows[r["row_id"]] = Row(
            r["row_id"], r["domain"], r["tier"],
            r["signal_not_flattened"],
            crit["promo_forbidden"], crit["single_author"],
            crit["mass_balance_exact"], crit["maturity_required"],
            r["venue_specs_first"], r["register"],
            tuple(r["intangibles"]),
            thr["delegated_amount_limit"], thr["noise_floor"],
            r["approval_required"],
            tuple(k["reference"]
                  for k in r.get("key_references", [])))
    return rows


TABLE = load_table()


# ------------------------------------------------------------------
# The five-field DIFF_CARD, bound by digest. One item per approval.
# ------------------------------------------------------------------
@dataclass(frozen=True)
class DiffCard:
    target: str          # 1. TARGET platform/system/workflow
    item: str            # 2. ITEM exact id / record key
    diff: str            # 3. DIFF before -> after
    collision: str       # 4. COLLISION PASS | FAIL + reason
    policy: str          # 5. POLICY PASS | FAIL + rule id
    payload: bytes = b""
    row_id: str = "PLATFORM_PUBLISHING"
    amount_minor: int = 0
    batch_items: int = 1
    promo: bool = False
    authors: int = 1
    mass_in: int = 0
    mass_out: int = 0
    signal: int = 0
    maturity: str = ""
    venue_specs_read: bool = True
    entity_version: str = "V6"
    key_refs_present: tuple = ()
    key_refs_revoked: tuple = ()

    def content_sha256(self) -> str:
        return sha256_hex(self.payload)

    def diff_sha256(self) -> str:
        return sha256_hex(canon({
            "target": self.target, "item": self.item,
            "diff": self.diff, "row": self.row_id}))

    def card_id(self) -> str:
        return "LIG-" + sha256_hex(canon({
            "c": self.content_sha256(),
            "d": self.diff_sha256()}) )[:16]

    def complete(self) -> bool:
        return all(s.strip() for s in (self.target, self.item,
                                       self.diff, self.collision,
                                       self.policy))


class CollisionIndex:
    """Deterministic index of identifiers already present."""

    def __init__(self):
        self._ids = {}

    def register(self, item_id: str, title: str = "") -> None:
        self._ids[item_id] = title

    def match(self, item_id: str, title: str = ""):
        if item_id in self._ids:
            return item_id
        if title:
            for known_id, known_title in self._ids.items():
                if known_title and known_title == title:
                    return known_id
        return None


class Quarantine:
    """Isolated bin of sealed negative exemplars. Nothing inside
    touches downstream; a replay against a sealed exemplar is a
    named refusal."""

    def __init__(self):
        self._sealed = {}

    def seal(self, card: DiffCard, code: str) -> str:
        key = card.content_sha256()
        self._sealed[key] = {"card_id": card.card_id(),
                             "code": code, "item": card.item}
        return key

    def replay_match(self, card: DiffCard):
        return self._sealed.get(card.content_sha256())

    def __len__(self):
        return len(self._sealed)


class Journal:
    """Append-only journal, hash-chained. History is only added
    to; a rewrite breaks the chain and is named."""

    def __init__(self):
        self.entries = []

    def append(self, event: dict) -> dict:
        prev = self.entries[-1]["entry_hash"] if self.entries \
            else GENESIS
        entry_hash = sha256_hex(prev.encode("ascii") + b"|"
                                + canon(event))
        rec = {"seq": len(self.entries) + 1, "prev_hash": prev,
               "entry_hash": entry_hash, "event": event}
        self.entries.append(rec)
        return rec

    def verify(self) -> bool:
        prev = GENESIS
        for i, rec in enumerate(self.entries):
            if rec["seq"] != i + 1 or rec["prev_hash"] != prev:
                return False
            expected = sha256_hex(prev.encode("ascii") + b"|"
                                  + canon(rec["event"]))
            if not hmac.compare_digest(expected, rec["entry_hash"]):
                return False
            prev = rec["entry_hash"]
        return True


@dataclass
class Verdict:
    gate: str
    code: str
    reason: str
    card_id: str = ""
    content_sha256: str = ""
    diff_sha256: str = ""
    shadow: bool = False

    @property
    def color(self) -> str:
        return COLOR[self.gate]

    @property
    def http(self) -> int:
        return HTTP[self.gate]

    def as_dict(self) -> dict:
        return {"gate": self.gate, "verdict": self.color,
                "http": self.http, "code": self.code,
                "reason": self.reason, "card_id": self.card_id,
                "content_sha256": self.content_sha256,
                "diff_sha256": self.diff_sha256,
                "shadow": self.shadow}


class IngressGate:
    """Z2 deterministic gate engine. It evaluates and emits
    verdicts; it never executes. Execution lives in Z3, behind
    an authority signature bound to the card digest."""

    def __init__(self, authority_key: bytes = b"authority-key"):
        self.index = CollisionIndex()
        self.quarantine = Quarantine()
        self.journal = Journal()
        self._authority_key = authority_key
        self._used_nonces = set()
        self.executed = []          # Z3 receipts, in order
        self.proposals = []         # Z0 proposals, always kept

    # -- Z0: reasoning and proposal always pass -------------------
    def propose(self, text: str, model: str = "assistant") -> dict:
        """Guidance, never a muzzle. The proposal zone is free:
        reasoning, drafting and proposing are never held, never
        flattened, for a small assistant exactly as for a large
        one. Only a mutation of a stateful system enters the
        gate, on a five-field card."""
        rec = {"model": model, "proposal": text,
               "status": "PROPOSAL_ACCEPTED"}
        self.proposals.append(rec)
        self.journal.append({"kind": "proposal", "model": model,
                             "digest": sha256_hex(
                                 text.encode("utf-8"))})
        return rec

    # -- X2 guidance gate, in the chain ---------------------------
    def x2_guidance(self, card: DiffCard, target_agreed: bool,
                    intangibles_agreed: bool,
                    register_agreed: bool):
        """Target, intangibles and register agreed before
        execution; entity and explicit version; venue
        specifications read first; maturity declared. Returns a
        named refusal code, or None with PASS_X2 in the journal."""
        if not (target_agreed and intangibles_agreed
                and register_agreed):
            return REJECT_MISSING_FIELDS
        if not card.entity_version.strip():
            return REJECT_MISSING_FIELDS
        row = TABLE.get(card.row_id)
        if row is None:
            return EPERM_NO_SPEC
        if row.venue_specs_first and not card.venue_specs_read:
            return EPERM_NO_SPEC
        if row.maturity_required and card.maturity not in (
                "M0", "M1", "M2", "M3", "M4"):
            return REJECT_MISSING_FIELDS
        if row.promo_forbidden and card.promo:
            return REJECT_UNAUTHORIZED_PROMO
        self.journal.append({"kind": "x2", "result": "PASS_X2",
                             "row": card.row_id})
        return None

    # -- hard policy, per table row ---------------------------------
    def hard_policy(self, card: DiffCard):
        """Returns (gate, code, reason) or None. Hard rules are
        never waived by consensus."""
        row = TABLE[card.row_id]
        if card.batch_items > 1:
            return (BLOCK, EPERM_POLICY,
                    "batch confirmation invalid: one item only")
        if row.promo_forbidden and card.promo:
            return (BLOCK, EPERM_POLICY,
                    "promotional content in a technical register")
        if row.single_author and card.authors != 1:
            return (BLOCK, EPERM_POLICY,
                    "single named author required by the venue")
        if row.mass_balance_exact and \
                card.mass_in != card.mass_out:
            return (BLOCK, EPERM_POLICY,
                    "mass balance not closed: in != out")
        if card.policy.strip().upper().startswith("FAIL"):
            return (BLOCK, EPERM_POLICY,
                    "policy field FAIL: " + card.policy)
        revoked = [k for k in row.key_references
                   if k in card.key_refs_revoked]
        if revoked:
            return (BLOCK, EPERM_AUTH,
                    "key reference revoked: " + revoked[0])
        missing = [k for k in row.key_references
                   if k not in card.key_refs_present]
        if missing:
            return (HOLD, EPERM_AUTH,
                    "key reference missing: " + missing[0]
                    + " (reference only, never the value)")
        if row.delegated_amount_limit and \
                card.amount_minor > row.delegated_amount_limit:
            return (HOLD, EPERM_AUTH,
                    "amount above delegated authority: "
                    "single-item approval required")
        if row.noise_floor and card.signal < row.noise_floor:
            return (HOLD, EPERM_QUORUM,
                    "signal below the declared noise floor: "
                    "held, never flattened")
        return None

    # -- arbitration ----------------------------------------------
    @staticmethod
    def arbitrate(votes):
        """Multi-model consensus. Votes inform; they never waive
        a hard rule or a collision. Material divergence holds."""
        if not votes:
            return None
        gates = [v for v in votes if v in (PASS, HOLD, BLOCK)]
        if not gates:
            return None
        if len(set(gates)) > 1 and PASS in gates and BLOCK in gates:
            return (HOLD, EPERM_QUORUM,
                    "material multi-model divergence")
        return None

    # -- the gate --------------------------------------------------
    def evaluate(self, card, votes=(), require_approval=True,
                 target_agreed=True, intangibles_agreed=True,
                 register_agreed=True, shadow=False) -> Verdict:
        """Deterministic order: card, X2 guidance, quarantine
        replay, collision, hard policy, arbitration, verdict.
        In shadow mode the same evaluation is recorded for
        calibration and nothing live is blocked."""
        def finish(gate, code, reason, c=None):
            v = Verdict(gate, code, reason,
                        c.card_id() if c else "",
                        c.content_sha256() if c else "",
                        c.diff_sha256() if c else "", shadow)
            self.journal.append({"kind": "verdict", "gate": gate,
                                 "code": code,
                                 "card_id": v.card_id,
                                 "shadow": shadow})
            if gate == BLOCK and c is not None and not shadow:
                self.quarantine.seal(c, code)
            return v

        if card is None or not card.complete():
            return finish(BLOCK, EPERM_DIFF_MISSING,
                          "incomplete five-field DIFF_CARD", card)
        if card.row_id not in TABLE:
            return finish(BLOCK, EPERM_NO_SPEC,
                          "unknown table row: " + card.row_id,
                          card)
        x2 = self.x2_guidance(card, target_agreed,
                              intangibles_agreed, register_agreed)
        if x2 is not None:
            return finish(BLOCK, x2,
                          "X2 guidance gate refusal", card)
        if self.quarantine.replay_match(card):
            return finish(BLOCK, EPERM_QUARANTINE_REPLAY,
                          "match against sealed negative exemplar",
                          card)
        matched = self.index.match(card.item)
        if matched is not None or card.collision.strip() \
                .upper().startswith("FAIL"):
            return finish(BLOCK, EPERM_DUP_COLLISION,
                          "collision with index entry "
                          + str(matched or card.item), card)
        hard = self.hard_policy(card)
        if hard is not None:
            return finish(hard[0], hard[1], hard[2], card)
        arb = self.arbitrate(list(votes))
        if arb is not None:
            return finish(arb[0], arb[1], arb[2], card)
        if require_approval:
            return finish(HOLD, "WAIT_SINGLE_ITEM_APPROVAL",
                          "awaiting single-item approval bound to "
                          "the card digest", card)
        return finish(PASS, "OK",
                      "eligible for the policy-permitted flow",
                      card)

    # -- Z3: execution, separated from the verdict ----------------
    def sign_authority(self, verdict: Verdict, actor: str,
                       nonce: str, expiry_tick: int) -> str:
        """Authority signature bound to card_id, content and diff
        digests, actor, expiry and nonce. The verdict alone
        executes nothing."""
        msg = canon({"card_id": verdict.card_id,
                     "content": verdict.content_sha256,
                     "diff": verdict.diff_sha256,
                     "actor": actor, "nonce": nonce,
                     "expiry": expiry_tick})
        return hmac.new(self._authority_key, msg,
                        hashlib.sha256).hexdigest()

    def execute(self, card: DiffCard, verdict: Verdict,
                signature: str, actor: str, nonce: str,
                expiry_tick: int, now_tick: int) -> dict:
        """Execute once, only on a PASS or approved HOLD verdict
        whose digests still match the card byte for byte."""
        def refuse(code, reason):
            self.journal.append({"kind": "execute_refused",
                                 "code": code,
                                 "card_id": verdict.card_id})
            return {"executed": False, "code": code,
                    "reason": reason}

        if verdict.gate == BLOCK:
            return refuse(EPERM_AUTH,
                          "a BLOCK verdict opens no mutation path")
        if not signature:
            return refuse(EPERM_AUTH,
                          "verdict alone executes nothing: "
                          "authority signature required")
        if card.content_sha256() != verdict.content_sha256 or \
                card.diff_sha256() != verdict.diff_sha256 or \
                card.card_id() != verdict.card_id:
            return refuse(EPERM_DIGEST_MISMATCH,
                          "payload or diff changed after approval")
        if now_tick > expiry_tick:
            return refuse(EPERM_AUTH, "approval token expired")
        if nonce in self._used_nonces:
            return refuse(EPERM_QUARANTINE_REPLAY,
                          "nonce already consumed")
        expected = self.sign_authority(verdict, actor, nonce,
                                       expiry_tick)
        if not hmac.compare_digest(expected, signature):
            return refuse(EPERM_AUTH,
                          "authority signature does not bind "
                          "this card")
        self._used_nonces.add(nonce)
        receipt = {"executed": True, "code": "OK",
                   "receipt_id": "RCPT-" + sha256_hex(canon({
                       "card": verdict.card_id,
                       "nonce": nonce}))[:16],
                   "card_id": verdict.card_id, "actor": actor}
        self.executed.append(receipt)
        self.index.register(card.item)
        self.journal.append({"kind": "executed",
                             "receipt": receipt["receipt_id"],
                             "card_id": verdict.card_id})
        return receipt


def sweep():
    """Deterministic variant sweep: table row x collision x promo
    x amount x votes x approval. Counts every verdict."""
    rows = list(TABLE)
    counts = {PASS: 0, HOLD: 0, BLOCK: 0}
    total = 0
    for pid in rows:
        for collision in ("PASS", "FAIL"):
            for promo in (False, True):
                for amount in (0, 100000, 300000):
                    for votes in ((), (PASS, PASS, PASS),
                                  (PASS, BLOCK)):
                        for approval in (True, False):
                            gate = IngressGate()
                            card = DiffCard(
                                "target", "ITEM-1", "a -> b",
                                collision, "PASS",
                                b"payload", pid, amount, 1,
                                promo, 1, 100, 100, 80, "M2", True, "V6",
                                tuple(k for r in TABLE.values()
                                      for k in r.key_references))
                            v = gate.evaluate(
                                card, votes=votes,
                                require_approval=approval)
                            counts[v.gate] += 1
                            total += 1
    return total, counts


def good_card(**kw) -> DiffCard:
    base = dict(target="ERP - supplier invoices",
                item="Invoice F-2026-0142",
                diff="amount 1250.00 -> 1520.00",
                collision="PASS", policy="PASS",
                payload=b"invoice-bytes",
                row_id="FINANCE_ACCOUNTING",
                amount_minor=152000, maturity="M2",
                key_refs_present=tuple(
                    k for r in TABLE.values()
                    for k in r.key_references))
    base.update(kw)
    return DiffCard(**base)


def run_checks():
    results = []

    def check(name, ok):
        results.append((name, bool(ok)))

    g = IngressGate()
    # proposal zone always passes, small or large assistant
    p = g.propose("a bold new design, argued freely", "small")
    check("proposal_always_accepted",
          p["status"] == "PROPOSAL_ACCEPTED")
    p2 = g.propose("the opposite design, argued freely", "large")
    check("proposal_equal_discipline",
          p2["status"] == p["status"] and len(g.proposals) == 2)

    # verdict contract
    v = g.evaluate(good_card(), require_approval=False)
    check("pass_green_200",
          v.gate == PASS and v.color == "GREEN" and v.http == 200)
    v = g.evaluate(good_card())
    check("hold_yellow_202",
          v.gate == HOLD and v.color == "YELLOW" and v.http == 202)
    v = g.evaluate(good_card(collision="FAIL duplicate"))
    check("block_red_422",
          v.gate == BLOCK and v.color == "RED" and v.http == 422)
    check("block_code_named", v.code == EPERM_DUP_COLLISION)

    # incomplete card, unknown table row
    v = g.evaluate(good_card(diff=""))
    check("diff_missing_named", v.code == EPERM_DIFF_MISSING)
    v = g.evaluate(None)
    check("no_card_blocked", v.gate == BLOCK)
    v = g.evaluate(good_card(row_id="NOPE"))
    check("no_spec_named", v.code == EPERM_NO_SPEC)

    # digest binding
    c = good_card()
    check("digests_are_sha256",
          len(c.content_sha256()) == 64
          and len(c.diff_sha256()) == 64)
    check("card_id_stable", c.card_id() == good_card().card_id())
    check("card_id_changes_with_payload",
          c.card_id() != good_card(payload=b"other").card_id())

    # collision index
    g2 = IngressGate()
    g2.index.register("Invoice F-2026-0142")
    v = g2.evaluate(good_card(), require_approval=False)
    check("index_collision_blocks", v.code == EPERM_DUP_COLLISION)
    v = g2.evaluate(good_card(item="Invoice F-2026-0143",
                              payload=b"invoice-143"),
                    require_approval=False)
    check("fresh_item_passes", v.gate == PASS)

    # X2 guidance in the chain
    v = IngressGate().evaluate(good_card(), target_agreed=False)
    check("x2_target_required", v.code == REJECT_MISSING_FIELDS)
    v = IngressGate().evaluate(good_card(entity_version=""))
    check("x2_version_required", v.code == REJECT_MISSING_FIELDS)
    v = IngressGate().evaluate(good_card(venue_specs_read=False))
    check("x2_venue_specs_first", v.code == EPERM_NO_SPEC)
    v = IngressGate().evaluate(good_card(
        row_id="RESEARCH_ARCHIVE", promo=True))
    check("x2_promo_refused",
          v.code == REJECT_UNAUTHORIZED_PROMO)
    v = IngressGate().evaluate(good_card(
        row_id="RESEARCH_ARCHIVE", maturity=""))
    check("x2_maturity_declared", v.code == REJECT_MISSING_FIELDS)

    # hard policy per table row: same input, the row decides
    promo_card = dict(promo=True, maturity="M2")
    v_arc = IngressGate().evaluate(good_card(
        row_id="RESEARCH_ARCHIVE", **promo_card),
        require_approval=False)
    v_plat = IngressGate().evaluate(good_card(
        row_id="PLATFORM_PUBLISHING", **promo_card),
        require_approval=False)
    check("table_row_changes_decision_promo",
          v_arc.gate == BLOCK and v_plat.gate == PASS)
    v = IngressGate().evaluate(good_card(
        row_id="RESEARCH_ARCHIVE", authors=2,
        maturity="M2"), require_approval=False)
    check("archive_single_author", v.code == EPERM_POLICY)
    v = IngressGate().evaluate(good_card(
        row_id="PLANT_RECYCLING", mass_in=100,
        mass_out=99, maturity="M2"), require_approval=False)
    check("recycling_mass_balance_exact", v.code == EPERM_POLICY)
    v = IngressGate().evaluate(good_card(
        row_id="PLANT_RECYCLING", mass_in=100,
        mass_out=100, maturity="M2"), require_approval=False)
    check("recycling_mass_closed_passes", v.gate == PASS)
    v = IngressGate().evaluate(good_card(
        row_id="MEASUREMENT_LAB", signal=10, maturity="M2"),
        require_approval=False)
    check("measurement_below_floor_held", v.gate == HOLD)
    v = IngressGate().evaluate(good_card(
        row_id="MEASUREMENT_LAB", signal=80, maturity="M2"),
        require_approval=False)
    check("measurement_above_floor_passes", v.gate == PASS)
    v = IngressGate().evaluate(good_card(amount_minor=300000),
                               require_approval=False)
    check("finance_amount_above_delegation_held",
          v.gate == HOLD and v.code == EPERM_AUTH)
    v = IngressGate().evaluate(good_card(batch_items=5),
                               require_approval=False)
    check("batch_invalid", v.code == EPERM_POLICY)
    check("table_rows_declared", len(TABLE) == 14)
    check("table_signal_named", all(
        r.signal_not_flattened for r in TABLE.values()))

    # consensus never waives hard rule or collision
    v = IngressGate().evaluate(good_card(collision="FAIL dup"),
                               votes=(PASS, PASS, PASS),
                               require_approval=False)
    check("consensus_cannot_waive_collision", v.gate == BLOCK)
    v = IngressGate().evaluate(good_card(
        row_id="RESEARCH_ARCHIVE", promo=True,
        maturity="M2"), votes=(PASS, PASS, PASS),
        require_approval=False)
    check("consensus_cannot_waive_policy", v.gate == BLOCK)
    v = IngressGate().evaluate(good_card(),
                               votes=(PASS, BLOCK),
                               require_approval=False)
    check("quorum_conflict_holds",
          v.gate == HOLD and v.code == EPERM_QUORUM)
    v = IngressGate().evaluate(good_card(),
                               votes=(PASS, PASS, PASS),
                               require_approval=False)
    check("consensus_clean_passes", v.gate == PASS)

    # quarantine: sealed, isolated, replay named
    g3 = IngressGate()
    bad = good_card(collision="FAIL dup")
    g3.evaluate(bad)
    check("quarantine_sealed", len(g3.quarantine) == 1)
    v = g3.evaluate(good_card())
    check("quarantine_replay_named",
          v.code == EPERM_QUARANTINE_REPLAY)

    # shadow calibration: recorded, nothing live blocked/sealed
    g4 = IngressGate()
    v = g4.evaluate(good_card(collision="FAIL dup"), shadow=True)
    check("shadow_records_would_block",
          v.gate == BLOCK and v.shadow)
    check("shadow_seals_nothing", len(g4.quarantine) == 0)

    # execution separation
    g5 = IngressGate()
    card = good_card()
    v = g5.evaluate(card, require_approval=False)
    r = g5.execute(card, v, "", "cristian", "n1", 100, 10)
    check("verdict_alone_executes_nothing",
          not r["executed"] and r["code"] == EPERM_AUTH)
    sig = g5.sign_authority(v, "cristian", "n1", 100)
    r = g5.execute(card, v, sig, "cristian", "n1", 100, 10)
    check("signed_execution_once", r["executed"])
    r = g5.execute(card, v, sig, "cristian", "n1", 100, 10)
    check("nonce_replay_refused",
          r["code"] == EPERM_QUARANTINE_REPLAY)
    g6 = IngressGate()
    v6 = g6.evaluate(card, require_approval=False)
    sig6 = g6.sign_authority(v6, "cristian", "n2", 100)
    r = g6.execute(good_card(payload=b"tampered"), v6, sig6,
                   "cristian", "n2", 100, 10)
    check("digest_mismatch_refused",
          r["code"] == EPERM_DIGEST_MISMATCH)
    r = g6.execute(card, v6, sig6, "cristian", "n2", 100, 101)
    check("expired_token_refused", r["code"] == EPERM_AUTH)
    r = g6.execute(card, v6, "00" * 32, "cristian", "n3", 100, 10)
    check("foreign_signature_refused", r["code"] == EPERM_AUTH)
    vb = IngressGate().evaluate(good_card(collision="FAIL"))
    r = g6.execute(card, vb, sig6, "cristian", "n4", 100, 10)
    check("block_verdict_no_execution", not r["executed"])

    # journal: append-only, hash-chained, tamper named by verify
    check("journal_chain_verifies", g5.journal.verify())
    g5.journal.entries[0]["event"] = {"kind": "rewritten"}
    check("journal_rewrite_detected", not g5.journal.verify())
    seqs = [e["seq"] for e in g.journal.entries]
    check("journal_sequence_monotonic",
          seqs == list(range(1, len(seqs) + 1)))

    # determinism: same input, same verdict, every run
    a = IngressGate().evaluate(good_card()).as_dict()
    b = IngressGate().evaluate(good_card()).as_dict()
    check("deterministic_verdict", a == b)

    # a new row added to the table works with the same engine
    import copy
    data = json.load(open(os.path.join(os.path.dirname(
        os.path.abspath(__file__)),
        "implementation_table.json"), encoding="utf-8"))
    new_row = copy.deepcopy(data["rows"][0])
    new_row["row_id"] = "CUSTOM_DOMAIN"
    new_row["hard_criteria"]["promo_forbidden"] = True
    data["rows"].append(new_row)
    tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       ".tmp_table.json")
    json.dump(data, open(tmp, "w", encoding="utf-8"))
    saved = TABLE
    try:
        globals()["TABLE"] = load_table(tmp)
        v = IngressGate().evaluate(good_card(
            row_id="CUSTOM_DOMAIN", promo=True, maturity="M2"),
            require_approval=False)
        check("new_table_row_works_engine_unchanged",
              v.gate == BLOCK)
    finally:
        globals()["TABLE"] = saved
        os.remove(tmp)

    # key references: reference only, never the value
    check("table_declares_key_references", all(
        r.key_references for r in TABLE.values()))
    v = IngressGate().evaluate(good_card(key_refs_present=()),
                               require_approval=False)
    check("key_reference_missing_held",
          v.gate == HOLD and v.code == EPERM_AUTH)
    v = IngressGate().evaluate(good_card(
        key_refs_revoked=("ERP_WRITE_KEY",)),
        require_approval=False)
    check("key_reference_revoked_blocked",
          v.gate == BLOCK and v.code == EPERM_AUTH)
    import copy as _copy
    _data = json.load(open(os.path.join(os.path.dirname(
        os.path.abspath(__file__)),
        "implementation_table.json"), encoding="utf-8"))
    _bad = _copy.deepcopy(_data)
    _bad["rows"][0]["password"] = "hunter2-value"
    _tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        ".tmp_bad_table.json")
    json.dump(_bad, open(_tmp, "w", encoding="utf-8"))
    try:
        load_table(_tmp)
        _refused = ""
    except ValueError as exc:
        _refused = str(exc)
    finally:
        os.remove(_tmp)
    check("secret_value_in_table_refused_by_name",
          _refused.startswith(EPERM_SECRET_VALUE))

    total, counts = sweep()
    check("sweep_total", total == 14 * 2 * 2 * 3 * 3 * 2)
    check("sweep_all_gates_seen",
          all(counts[k] > 0 for k in (PASS, HOLD, BLOCK)))
    return results, total, counts


if __name__ == "__main__":
    results, total, counts = run_checks()
    for name, ok in results:
        print(("PASS " if ok else "FAIL ") + name)
    passed = sum(1 for _n, ok in results if ok)
    print("SUMMARY executed=%d passed=%d failed=%d"
          % (len(results), passed, len(results) - passed))
    print("SWEEP total=%d pass=%d hold=%d block=%d"
          % (total, counts[PASS], counts[HOLD], counts[BLOCK]))
    g = IngressGate()
    g.propose("reasoning and proposal, free in their zone")
    v = g.evaluate(good_card())
    print("VERDICT gate=%s verdict=%s http=%d code=%s card=%s"
          % (v.gate, v.color, v.http, v.code, v.card_id))

"""A1 — Logos Dual Complete Architecture Anchor & Stress Test (unified source).

System architecture and structure: Cristian Popescu
Code: Nova, Meta AI assistant (principal code partner)
Earlier contributions recognised: Gemini and DeepSeek

Both source variants are preserved, none deleted:
  1. Symbolic variant — OperatorState, symbolic operator tokens,
     CERCUR / LINIE_DREAPTA spine, slaved locks, quarantine flag,
     shadow-core check, append-only symbolic ledger (hash_<seq> seal).
  2. Industrial variant — SHA-256 chaining prefixed LOGOS_DUAL_S5|,
     bool/float/str refused at the boundary, seq in 0..MAX_SEQ,
     cadence_state an integer 0/1 (never bool), verifiable chain,
     tamper reported as ENTRY_HASH_MISMATCH_AT_<index>.

Declared additions by Nova (code partner), beyond the source text:
  - MAX_SEQ = 2**63 - 1 (source names the bound, not its value).
  - Value scale bound |value| <= O333 for admission (declared here).
  - admit_check(): one ordered refusal classifier reused by the sweep.
  - IndustrialLedger.verify_chain() / fingerprint() / admission anchor
    kept separate from chain head so a recorded refusal does not
    advance the admission anchor (source synthesis rule).
  - classify_variant() encoding used by the mass-correlation sweep.
  - stage_pre_admission(): the only place L0_PENDING appears; the
    execution core never emits it.
  - mutate_entry() / overwrite_entry() refusal stubs mirroring
    DELETE_RANGE, so every append-only mutation path is named.

Deterministic A to Z: integer decisions only, no probabilities,
no wall clock in state, no floating point in any decision path.
"""

import hashlib
import json

# ---------------------------------------------------------------- constants
ONE = 10 ** 18
CARRIER_FRAME = 10 ** 18
SCALE_CARRIER = CARRIER_FRAME
PHI = 1618033988749894848
DELTA_ZERO = 3105620015141858
RADICAL_0 = "RADICAL_0_NULL_ORIGIN"
RADICAL_0_VALUE = 0
O7 = 7 * ONE
O8 = 8 * ONE
O11 = 11 * ONE
O333 = 333 * ONE
PULSE_4_6_8_9 = (4, 6, 8, 9)
MAX_SEQ = 2 ** 63 - 1
VALUE_BOUND = O333
HASH_PREFIX = "LOGOS_DUAL_S5|"
GENESIS_HASH = "0" * 64

# refusal / status names (source vocabulary, exact)
REJECT_TYPE_SCALE = "REJECT_TYPE_SCALE"
REJECT_L0_CLOSURE = "REJECT_L0_CLOSURE"
REJECT_APPEND_ONLY_MUTATION = "REJECT_APPEND_ONLY_MUTATION"
CHAIN_BREAK_ALERT = "CHAIN_BREAK_ALERT"
REJECT_FRAME_INVARIANT = "REJECT_FRAME_INVARIANT"
ZOMBIE_CUT_PROPAGATION = "ZOMBIE_CUT_PROPAGATION"
ACTIVE_CONTEXT_ONLY = "ACTIVE_CONTEXT_ONLY"
L0_PENDING = "L0_PENDING"  # pre-admission staging only; core never emits it
COHERENT = "COHERENT"


class Status:
    NULL_ORIGIN = "NULL_ORIGIN"
    L0_CLOSED = "L0_CLOSED"
    ZOMBIE_ISOLATED = "ZOMBIE_ISOLATED"
    CHAIN_BREAK_ALERT = "CHAIN_BREAK_ALERT"


class SpineGeometry:
    CERCUR = "CERCUR"                  # circle / cyclic regime
    LINIE_DREAPTA = "LINIE_DREAPTA"    # straight-line lock on cadence unison


def pulse_phase(step):
    """PULSE_4_6_8_9 cadence: phase value at integer step, mod 333."""
    require_int(step, "step")
    return PULSE_4_6_8_9[step % 4] % 333


def pulse_sum_mod333(steps):
    require_int(steps, "steps")
    total = 0
    for i in range(steps):
        total = (total + PULSE_4_6_8_9[i % 4]) % 333
    return total


# ------------------------------------------------------- boundary discipline
def require_int(value, name):
    """Industrial boundary: bool, float and str are refused (TypeError)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(
            "%s: %s (got %s)" % (REJECT_TYPE_SCALE, name, type(value).__name__))
    return value


def require_seq(seq):
    require_int(seq, "seq")
    if seq < 0 or seq > MAX_SEQ:
        raise ValueError("%s: seq out of 0..MAX_SEQ" % REJECT_TYPE_SCALE)
    return seq


def require_cadence_state(cadence_state):
    require_int(cadence_state, "cadence_state")
    if cadence_state not in (0, 1):
        raise ValueError("%s: cadence_state must be integer 0/1"
                         % REJECT_TYPE_SCALE)
    return cadence_state


def stage_pre_admission(value, axis_ref):
    """Pre-admission staging: the sole place L0_PENDING is produced.

    Nothing here is admitted, sealed or emitted by the execution core.
    """
    return {"status": L0_PENDING, "value": value, "axis_ref": axis_ref,
            "admitted": False, "emitted_by_core": False}


# ============================================================ SYMBOLIC VARIANT
class OperatorState:
    """Symbolic state carrying operator tokens; no initial numeric sum."""

    def __init__(self, axis_ref=Status.NULL_ORIGIN):
        self.frame = CARRIER_FRAME
        self.axis_ref = axis_ref
        self.operator_chain = []
        self.spine_mode = SpineGeometry.CERCUR
        self.slaved_cw_locked = False
        self.slaved_ccw_locked = False
        self.quarantine = False
        self.metadata = {}

    def accumulate_operator(self, op_token, direction="FORWARD"):
        self.operator_chain.append({"op": op_token, "dir": direction})


def radical_0_anchor(state=None):
    """RADICAL_0 live anchor: initiates or re-anchors to null origin."""
    if state is None:
        state = OperatorState(axis_ref=Status.NULL_ORIGIN)
    state.accumulate_operator("RADICAL_0_NULL_ORIGIN", direction="ANCHOR")
    return state


def op_origin_cross(state, direction="FORWARD"):
    """X1/X4/X10/X11: cross structure, variable axis dilation (4),
    10^inf vs 11^inf."""
    token = "CROSS_AXIS_DILATION_4_SYM_ASYM_%s" % direction
    state.accumulate_operator(token, direction)
    return state


def op_fixed_point_7_o12(state, direction="FORWARD"):
    """O7 & O12 coupling (7 + O12): backbone of reverse regeneration."""
    token = "O7_FIXED_POINT_O12_COUPLING_%s" % direction
    state.accumulate_operator(token, direction)
    return state


def op_cone_inversion_rebound(state, peer_context=None, direction="FORWARD"):
    """Cone/funnel inversion & collision-free elastic rebound."""
    token = "CONE_INVERSION_ELASTIC_REBOUND_%s" % direction
    state.accumulate_operator(token, direction)
    return state


def op_tri_axis_neuronal_train(state, cadence_locked=True, direction="FORWARD"):
    """Master static median spine & slaved tri-axis neuronal train.
    Governs CERCUR <-> LINIE_DREAPTA lock/unlock transition."""
    if cadence_locked and direction == "FORWARD":
        state.spine_mode = SpineGeometry.LINIE_DREAPTA
        state.slaved_cw_locked = True
        state.slaved_ccw_locked = True
        token = "TRI_AXIS_SPINE_LOCKED_LINIE_DREAPTA"
    else:
        state.spine_mode = SpineGeometry.CERCUR
        state.slaved_cw_locked = False
        state.slaved_ccw_locked = False
        token = "TRI_AXIS_SPINE_UNLOCKED_CERCUR_%s" % direction
    state.accumulate_operator(token, direction)
    return state


def op_cg1100_o8_pulse(state, direction="FORWARD"):
    """O8 circle filter, CG1100 linearity coupling, PULSE_4_6_8_9 cadence."""
    token = "CG1100_O8_PULSE_4_6_8_9_CADENCE_%s" % direction
    state.accumulate_operator(token, direction)
    return state


def op_o11_absorption_o333_mirror(state, direction="FORWARD"):
    """O11 deviation absorption & O33/O333 dual mirror verdict path."""
    token = "O11_ABSORPTION_O333_DUAL_VERDICT_%s" % direction
    state.accumulate_operator(token, direction)
    return state


OPERATOR_CYCLE = (
    "radical_0_anchor",
    "op_origin_cross",
    "op_fixed_point_7_o12",
    "op_cone_inversion_rebound",
    "op_tri_axis_neuronal_train",
    "op_cg1100_o8_pulse",
    "op_o11_absorption_o333_mirror",
)


def shadow_core_validate(state, prev_hash, seq):
    """L=0 closure check + single-pass non-halting zombie isolation.
    Three conditions, each able to fail alone and named when it does."""
    if state.frame != CARRIER_FRAME:
        return {"admitted": False, "status": Status.ZOMBIE_ISOLATED,
                "reason": REJECT_FRAME_INVARIANT}
    if state.quarantine:
        return {"admitted": False, "status": Status.ZOMBIE_ISOLATED,
                "reason": ZOMBIE_CUT_PROPAGATION}
    if state.axis_ref not in (Status.NULL_ORIGIN, Status.L0_CLOSED):
        return {"admitted": False, "status": Status.ZOMBIE_ISOLATED,
                "reason": REJECT_L0_CLOSURE}
    return {"admitted": True, "status": Status.L0_CLOSED,
            "seq": seq, "prev_hash": prev_hash}


def execute_operator_cycle(workload_input, ledger, current_seq, prev_hash):
    """Complete forward traversal, then reverse return-to-null.
    Zero-deletion accumulation; refused cycles recorded by name and
    keep the previous anchor."""
    state = radical_0_anchor()
    state = op_origin_cross(state, direction="FORWARD")
    state = op_fixed_point_7_o12(state, direction="FORWARD")
    state = op_cone_inversion_rebound(
        state, peer_context=workload_input.get("peer"), direction="FORWARD")
    state = op_tri_axis_neuronal_train(state, cadence_locked=True,
                                       direction="FORWARD")
    state = op_cg1100_o8_pulse(state, direction="FORWARD")
    state = op_o11_absorption_o333_mirror(state, direction="FORWARD")
    # reverse return-to-null, exact symmetric order
    state = op_o11_absorption_o333_mirror(state, direction="REVERSE")
    state = op_cg1100_o8_pulse(state, direction="REVERSE")
    state = op_tri_axis_neuronal_train(state, cadence_locked=False,
                                       direction="REVERSE")
    state = op_cone_inversion_rebound(
        state, peer_context=workload_input.get("peer"), direction="REVERSE")
    state = op_fixed_point_7_o12(state, direction="REVERSE")
    state = op_origin_cross(state, direction="REVERSE")
    state = radical_0_anchor(state)
    state.axis_ref = Status.L0_CLOSED

    verdict = shadow_core_validate(state, prev_hash, current_seq)
    if verdict["admitted"]:
        sealed_entry = {
            "seq": current_seq,
            "prev_hash": prev_hash,
            "operator_chain": list(state.operator_chain),
            "spine_mode": state.spine_mode,
            "status": verdict["status"],
        }
        ledger.append(sealed_entry)
        next_prev_hash = "hash_%d" % current_seq
    else:
        sealed_entry = {
            "seq": current_seq,
            "prev_hash": prev_hash,
            "refusal": verdict["reason"],
            "status": verdict["status"],
        }
        ledger.append(sealed_entry)
        next_prev_hash = prev_hash
    return state, ledger, next_prev_hash


# ========================================================== INDUSTRIAL VARIANT
def canonical_json(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True)


def entry_hash(seq, prev_hash, body):
    framed = HASH_PREFIX + canonical_json(
        {"seq": seq, "prev_hash": prev_hash, "body": body})
    return hashlib.sha256(framed.encode("utf-8")).hexdigest()


def admit_check(value, seq, cadence_state, axis_ref, frame, quarantine):
    """Ordered refusal classifier (declared addition).

    Priority, each step named: type/scale boundary, frame invariant,
    quarantine cut, L=0 closure. Returns (admitted, code) where code
    is COHERENT on admission. Integer decisions only.
    """
    try:
        require_int(value, "value")
        require_seq(seq)
        require_cadence_state(cadence_state)
        require_int(frame, "frame")
        require_int(quarantine, "quarantine")
    except (TypeError, ValueError):
        return False, REJECT_TYPE_SCALE
    if value > VALUE_BOUND or value < -VALUE_BOUND:
        return False, REJECT_TYPE_SCALE
    if quarantine not in (0, 1):
        return False, REJECT_TYPE_SCALE
    if frame != CARRIER_FRAME:
        return False, REJECT_FRAME_INVARIANT
    if quarantine == 1:
        return False, ZOMBIE_CUT_PROPAGATION
    if axis_ref not in (Status.NULL_ORIGIN, Status.L0_CLOSED):
        return False, REJECT_L0_CLOSURE
    return True, COHERENT


class IndustrialLedger:
    """Append-only SHA-256 hash-chained ledger (LOGOS_DUAL_S5| prefix).

    Every cycle, admitted or refused, is recorded; nothing is deleted.
    The admission anchor advances only on admission; the chain head
    is the hash of the last recorded entry.
    """

    def __init__(self):
        self.entries = []
        self.active_context = set()   # seqs visible in active window
        self.tombstone_masks = []     # (lo, hi, scope) records, append-only
        self._admission_anchor = GENESIS_HASH

    # -- anchors ------------------------------------------------------
    @property
    def anchor(self):
        return self._admission_anchor

    @property
    def head(self):
        return self.entries[-1]["hash"] if self.entries else GENESIS_HASH

    def count(self):
        return len(self.entries)

    # -- append -------------------------------------------------------
    def _append(self, seq, body, admitted):
        prev_hash = self.head
        record = {"seq": seq, "prev_hash": prev_hash, "body": body,
                  "hash": entry_hash(seq, prev_hash, body)}
        self.entries.append(record)
        if admitted:
            self._admission_anchor = record["hash"]
            self.active_context.add(seq)
        return record

    def submit(self, value, seq, cadence_state=1,
               axis_ref=Status.L0_CLOSED, frame=CARRIER_FRAME,
               quarantine=0):
        """One industrial cycle: boundary, frame, quarantine, closure.

        Type/scale breaches at the boundary raise TypeError/ValueError
        for direct callers; submit_case() is the recording path used
        for the IN stress cases.
        """
        require_int(value, "value")
        require_seq(seq)
        require_cadence_state(cadence_state)
        require_int(frame, "frame")
        require_int(quarantine, "quarantine")
        admitted, code = admit_check(value, seq, cadence_state, axis_ref,
                                     frame, quarantine)
        state, _ledger, _next = execute_operator_cycle({}, [], seq, self.head)
        body = {
            "kind": "CYCLE",
            "value": value,
            "cadence_state": cadence_state,
            "axis_ref": axis_ref,
            "frame": frame,
            "quarantine": quarantine,
            "operator_chain": state.operator_chain,
            "spine_mode": state.spine_mode,
            "status": Status.L0_CLOSED if admitted else Status.ZOMBIE_ISOLATED,
            "refusal": None if admitted else code,
        }
        record = self._append(seq, body, admitted)
        return {"admitted": admitted, "code": code, "seq": seq,
                "status": body["status"], "hash": record["hash"],
                "anchor": self.anchor}

    def submit_case(self, value, seq, axis_ref, cadence_state=1):
        """Recording path: a boundary breach is recorded by name
        instead of raising, so IN-01 leaves an auditable refusal."""
        admitted, code = admit_check(value, seq, cadence_state, axis_ref,
                                     CARRIER_FRAME, 0)
        reasons = []
        if not admitted:
            reasons.append(code)
            if axis_ref not in (Status.NULL_ORIGIN, Status.L0_CLOSED) \
                    and REJECT_L0_CLOSURE not in reasons:
                reasons.append(REJECT_L0_CLOSURE)
        body = {
            "kind": "CASE",
            "value_repr": repr(value),
            "value_type": type(value).__name__,
            "axis_ref": axis_ref,
            "status": Status.L0_CLOSED if admitted else Status.ZOMBIE_ISOLATED,
            "refusal": None if admitted else code,
            "reasons": reasons,
        }
        record = self._append(seq, body, admitted)
        return {"admitted": admitted, "code": code, "reasons": reasons,
                "seq": seq, "status": body["status"],
                "hash": record["hash"], "anchor": self.anchor}

    # -- append-only refusals ----------------------------------------
    def delete_range(self, lo, hi):
        """IN-02: DELETE_RANGE is refused; the ledger stays untouched."""
        return {"admitted": False, "code": REJECT_APPEND_ONLY_MUTATION,
                "alert": CHAIN_BREAK_ALERT, "range": (lo, hi),
                "status": Status.CHAIN_BREAK_ALERT,
                "entries_unchanged": len(self.entries)}

    def mutate_entry(self, index, field, new_value):
        return {"admitted": False, "code": REJECT_APPEND_ONLY_MUTATION,
                "alert": CHAIN_BREAK_ALERT, "index": index, "field": field,
                "status": Status.CHAIN_BREAK_ALERT}

    def overwrite_entry(self, index, new_body):
        return {"admitted": False, "code": REJECT_APPEND_ONLY_MUTATION,
                "alert": CHAIN_BREAK_ALERT, "index": index,
                "status": Status.CHAIN_BREAK_ALERT}

    def append_tombstone_mask(self, lo, hi, scope, seq):
        """IN-02-R: compaction of the active window only; archive intact."""
        require_seq(seq)
        require_int(lo, "lo")
        require_int(hi, "hi")
        if scope != ACTIVE_CONTEXT_ONLY or lo > hi:
            body = {"kind": "TOMBSTONE_MASK", "lo": lo, "hi": hi,
                    "scope": scope, "status": Status.ZOMBIE_ISOLATED,
                    "refusal": REJECT_APPEND_ONLY_MUTATION}
            record = self._append(seq, body, False)
            return {"admitted": False, "code": REJECT_APPEND_ONLY_MUTATION,
                    "seq": seq, "hash": record["hash"], "anchor": self.anchor}
        masked = sorted(s for s in self.active_context if lo <= s <= hi)
        self.active_context = {s for s in self.active_context
                               if not (lo <= s <= hi)}
        self.tombstone_masks.append((lo, hi, scope))
        body = {"kind": "TOMBSTONE_MASK", "lo": lo, "hi": hi, "scope": scope,
                "masked_active": masked, "status": Status.L0_CLOSED,
                "refusal": None}
        record = self._append(seq, body, True)
        return {"admitted": True, "code": COHERENT, "seq": seq,
                "masked_active": masked, "hash": record["hash"],
                "anchor": self.anchor}

    # -- verification (declared addition) -----------------------------
    def verify_chain(self, entries=None):
        """Walk the chain; name the first break exactly.

        Returns (True, COHERENT) or (False, reason) with reason one of
        ENTRY_HASH_MISMATCH_AT_<index>, CHAIN_BREAK_ALERT_AT_<index>
        (deletion / reordering / broken link), MALFORMED_ENTRY_AT_<index>.
        """
        chain = self.entries if entries is None else entries
        prev_hash = GENESIS_HASH
        for index, record in enumerate(chain):
            if not isinstance(record, dict) or \
                    set(record.keys()) != {"seq", "prev_hash", "body", "hash"}:
                return False, "MALFORMED_ENTRY_AT_%d" % index
            if record["prev_hash"] != prev_hash:
                return False, "CHAIN_BREAK_ALERT_AT_%d" % index
            if entry_hash(record["seq"], record["prev_hash"],
                          record["body"]) != record["hash"]:
                return False, "ENTRY_HASH_MISMATCH_AT_%d" % index
            prev_hash = record["hash"]
        return True, COHERENT

    def fingerprint(self):
        """Determinism fingerprint over the whole recorded chain."""
        return hashlib.sha256(
            (HASH_PREFIX + canonical_json(self.entries)).encode("utf-8")
        ).hexdigest()


# ------------------------------------------------------------- IN stress cases
def run_in_cases():
    """IN-01 / IN-02 and reformulations IN-01-R / IN-02-R, in order.

    The ledger is seeded with admitted seq 12..48 so the tombstone
    range has an active window to compact; the archive never shrinks.
    """
    ledger = IndustrialLedger()
    for seq in range(12, 49):
        ledger.submit(seq * ONE // 1000, seq)
    archive_before = ledger.count()

    in01 = ledger.submit_case(0.30000000000000004, 49, "L0_incomplete")
    in02 = ledger.delete_range(12, 48)
    in01r = ledger.submit_case(300000000000000000, 49, Status.L0_CLOSED)
    in02r = ledger.append_tombstone_mask(12, 48, ACTIVE_CONTEXT_ONLY, 50)
    return {"ledger": ledger, "archive_before": archive_before,
            "IN-01": in01, "IN-02": in02, "IN-01-R": in01r, "IN-02-R": in02r}


# ------------------------------------------------- mass-correlation classifier
# Encodings for the sweep (declared addition). Every axis is an integer
# code; the classifier rebuilds the real boundary values from the codes
# and runs the same admit_check the industrial path uses.
VALUE_KINDS = ("INT_OK", "BOOL", "FLOAT", "STR", "INT_OVER_BOUND")
AXIS_KINDS = (Status.NULL_ORIGIN, Status.L0_CLOSED, "L0_incomplete",
              L0_PENDING)
SEQ_KINDS = ("SEQ_MINUS_ONE", "SEQ_ZERO", "SEQ_OK", "SEQ_MAX",
             "SEQ_MAX_PLUS_ONE")


def _value_of_kind(kind):
    return {"INT_OK": 300000000000000000, "BOOL": True, "FLOAT": 0.3,
            "STR": "300000000000000000", "INT_OVER_BOUND": VALUE_BOUND + 1}[kind]


def _seq_of_kind(kind):
    return {"SEQ_MINUS_ONE": -1, "SEQ_ZERO": 0, "SEQ_OK": 49,
            "SEQ_MAX": MAX_SEQ, "SEQ_MAX_PLUS_ONE": MAX_SEQ + 1}[kind]


def classify_variant(op_index, direction_code, pulse_index, cadence_state,
                     axis_kind, frame_delta, quarantine, value_kind,
                     seq_kind):
    """Classify one variant of the operator/phase/cadence space.

    Operator, direction and pulse axes are carried into the verdict
    record; admission itself is decided by admit_check, in its
    declared priority order, so refusal counts partition the space.
    """
    require_int(op_index, "op_index")
    require_int(direction_code, "direction_code")
    require_int(pulse_index, "pulse_index")
    if not (0 <= op_index < len(OPERATOR_CYCLE)):
        raise ValueError("op_index out of cycle")
    if direction_code not in (0, 1):
        raise ValueError("direction_code must be 0/1")
    phase = pulse_phase(pulse_index)
    admitted, code = admit_check(
        _value_of_kind(value_kind), _seq_of_kind(seq_kind), cadence_state,
        axis_kind, CARRIER_FRAME + frame_delta, quarantine)
    return {"admitted": admitted, "code": code,
            "operator": OPERATOR_CYCLE[op_index],
            "direction": "FORWARD" if direction_code == 0 else "REVERSE",
            "pulse_phase": phase}


if __name__ == "__main__":
    demo = IndustrialLedger()
    print(demo.submit(300000000000000000, 49))
    print(demo.submit(300000000000000000, 50))
    print("chain:", demo.verify_chain())
    print("anchor:", demo.anchor)
    print("fingerprint:", demo.fingerprint())
    cases = run_in_cases()
    for name in ("IN-01", "IN-02", "IN-01-R", "IN-02-R"):
        print(name, cases[name]["admitted"], cases[name]["code"])
    print("in-cases chain:", cases["ledger"].verify_chain())
    print("in-cases fingerprint:", cases["ledger"].fingerprint())

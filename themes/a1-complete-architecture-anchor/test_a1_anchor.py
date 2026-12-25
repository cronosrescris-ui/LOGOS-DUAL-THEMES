"""Tests for A1 anchor engine — margins +-1 and falsification attempts.

System architecture and structure: Cristian Popescu
Code: Nova, Meta AI assistant (principal code partner)
Earlier contributions recognised: Gemini and DeepSeek

Only executed assertions are counted; the counter prints at the end.
"""

import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import a1_anchor_engine as e

COUNT = 0


def check(cond, label):
    global COUNT
    COUNT += 1
    assert cond, label


def raises(fn, exc, label):
    global COUNT
    COUNT += 1
    try:
        fn()
    except exc:
        return
    raise AssertionError(label)


# ------------------------------------------------------------------ constants
check(e.ONE == 10 ** 18, "ONE")
check(e.CARRIER_FRAME == 10 ** 18, "CARRIER_FRAME")
check(e.PHI == 1618033988749894848, "PHI")
check(e.DELTA_ZERO == 3105620015141858, "DELTA_ZERO")
check(e.O7 == 7 * e.ONE and e.O8 == 8 * e.ONE, "O7/O8")
check(e.O11 == 11 * e.ONE and e.O333 == 333 * e.ONE, "O11/O333")
check(e.PULSE_4_6_8_9 == (4, 6, 8, 9), "pulse tuple")
check([e.pulse_phase(i) for i in range(8)] == [4, 6, 8, 9, 4, 6, 8, 9],
      "pulse phases")
check(e.pulse_sum_mod333(4) == 27, "pulse sum 4")
check(e.pulse_sum_mod333(333 * 4) == (27 * 333) % 333, "pulse sum mod333")
check(e.RADICAL_0_VALUE == 0, "radical 0 value")

# ------------------------------------------------------------- symbolic cycle
state, ledger, nxt = e.execute_operator_cycle({}, [], 49, e.GENESIS_HASH)
tokens = [c["op"] for c in state.operator_chain]
check(len(tokens) == 14, "14 tokens: anchor+6 fwd+6 rev+anchor")
check(tokens[0] == "RADICAL_0_NULL_ORIGIN", "departure anchor")
check(tokens[-1] == "RADICAL_0_NULL_ORIGIN", "return anchor")
check(tokens[1] == "CROSS_AXIS_DILATION_4_SYM_ASYM_FORWARD", "cross fwd")
check(tokens[2] == "O7_FIXED_POINT_O12_COUPLING_FORWARD", "o7 fwd")
check(tokens[3] == "CONE_INVERSION_ELASTIC_REBOUND_FORWARD", "cone fwd")
check(tokens[4] == "TRI_AXIS_SPINE_LOCKED_LINIE_DREAPTA", "spine lock")
check(tokens[5] == "CG1100_O8_PULSE_4_6_8_9_CADENCE_FORWARD", "cg1100 fwd")
check(tokens[6] == "O11_ABSORPTION_O333_DUAL_VERDICT_FORWARD", "o11 fwd")
check(tokens[7] == "O11_ABSORPTION_O333_DUAL_VERDICT_REVERSE", "o11 rev")
check(tokens[12] == "CROSS_AXIS_DILATION_4_SYM_ASYM_REVERSE", "cross rev")
check(state.spine_mode == e.SpineGeometry.CERCUR, "spine unlocked at return")
check(state.slaved_cw_locked is False and state.slaved_ccw_locked is False,
      "slaved locks released")
check(state.axis_ref == e.Status.L0_CLOSED, "closed at return")
check(ledger[0]["status"] == "L0_CLOSED" and nxt == "hash_49", "symbolic seal")
check(len(e.OPERATOR_CYCLE) == 7, "seven operators")

# spine lock in isolation, both cadence positions
s = e.radical_0_anchor()
check(s.spine_mode == "CERCUR" and s.axis_ref == "NULL_ORIGIN", "origin state")
e.op_tri_axis_neuronal_train(s, cadence_locked=True, direction="FORWARD")
check(s.spine_mode == "LINIE_DREAPTA", "locked straight line")
check(s.slaved_cw_locked and s.slaved_ccw_locked, "slaved locked")
e.op_tri_axis_neuronal_train(s, cadence_locked=False, direction="REVERSE")
check(s.spine_mode == "CERCUR" and not s.slaved_cw_locked, "unlocked circle")
check(len(s.operator_chain) == 3, "no token deleted on unlock")

# shadow-core refusals, each failing alone
bad = e.OperatorState(axis_ref=e.Status.L0_CLOSED)
bad.frame = e.CARRIER_FRAME - 1
check(e.shadow_core_validate(bad, "h", 1)["reason"]
      == e.REJECT_FRAME_INVARIANT, "frame -1 refused")
bad.frame = e.CARRIER_FRAME + 1
check(e.shadow_core_validate(bad, "h", 1)["reason"]
      == e.REJECT_FRAME_INVARIANT, "frame +1 refused")
bad.frame = e.CARRIER_FRAME
bad.quarantine = True
check(e.shadow_core_validate(bad, "h", 1)["reason"]
      == e.ZOMBIE_CUT_PROPAGATION, "quarantine cut")
bad.quarantine = False
bad.axis_ref = "L0_incomplete"
check(e.shadow_core_validate(bad, "h", 1)["reason"]
      == e.REJECT_L0_CLOSURE, "open axis refused")
bad.axis_ref = e.L0_PENDING
check(e.shadow_core_validate(bad, "h", 1)["reason"]
      == e.REJECT_L0_CLOSURE, "pending axis not admitted by core")

# L0_PENDING: pre-admission only, never emitted by the core
staged = e.stage_pre_admission(5, "L0_incomplete")
check(staged["status"] == e.L0_PENDING and staged["emitted_by_core"] is False,
      "pending is staging only")
emitted = {ledger[0]["status"], state.axis_ref}
check(e.L0_PENDING not in emitted, "core emits no pending")

# ---------------------------------------------------------- boundary: types
for bad_value in (True, False, 0.3, 300000000000000000.0, "300", None, [1]):
    raises(lambda v=bad_value: e.require_int(v, "value"), TypeError,
           "type refused %r" % (bad_value,))
check(e.require_int(0, "value") == 0, "zero int admitted")
check(e.require_int(-1, "value") == -1, "minus one int admitted")

led = e.IndustrialLedger()
for bad_value in (True, 0.30000000000000004, "300000000000000000"):
    raises(lambda v=bad_value: led.submit(v, 49), TypeError,
           "submit type refused %r" % (bad_value,))
raises(lambda: led.submit(1, True), TypeError, "bool seq refused")
raises(lambda: led.submit(1, 49.0), TypeError, "float seq refused")
raises(lambda: led.submit(1, "49"), TypeError, "str seq refused")
raises(lambda: led.submit(1, 49, cadence_state=True), TypeError,
       "bool cadence refused")
raises(lambda: led.submit(1, 49, cadence_state=0.0), TypeError,
       "float cadence refused")
check(led.count() == 0, "boundary refusals record nothing via submit")

# ---------------------------------------------------------- margins +-1: seq
check(e.require_seq(0) == 0, "seq 0")
check(e.require_seq(e.MAX_SEQ) == e.MAX_SEQ, "seq MAX")
raises(lambda: e.require_seq(-1), ValueError, "seq -1")
raises(lambda: e.require_seq(e.MAX_SEQ + 1), ValueError, "seq MAX+1")
# margins +-1: cadence
check(e.require_cadence_state(0) == 0, "cadence 0")
check(e.require_cadence_state(1) == 1, "cadence 1")
raises(lambda: e.require_cadence_state(-1), ValueError, "cadence -1")
raises(lambda: e.require_cadence_state(2), ValueError, "cadence 2")
# margins +-1: value bound
check(e.admit_check(e.VALUE_BOUND, 49, 1, "L0_CLOSED",
                    e.CARRIER_FRAME, 0)[0], "value at bound")
check(e.admit_check(-e.VALUE_BOUND, 49, 1, "L0_CLOSED",
                    e.CARRIER_FRAME, 0)[0], "value at -bound")
check(e.admit_check(e.VALUE_BOUND + 1, 49, 1, "L0_CLOSED",
                    e.CARRIER_FRAME, 0) == (False, e.REJECT_TYPE_SCALE),
      "value bound+1 refused")
check(e.admit_check(-e.VALUE_BOUND - 1, 49, 1, "L0_CLOSED",
                    e.CARRIER_FRAME, 0) == (False, e.REJECT_TYPE_SCALE),
      "value -bound-1 refused")
# margins +-1: frame / quarantine / axis through admit_check
check(e.admit_check(1, 49, 1, "L0_CLOSED", e.CARRIER_FRAME - 1, 0)
      == (False, e.REJECT_FRAME_INVARIANT), "frame -1")
check(e.admit_check(1, 49, 1, "L0_CLOSED", e.CARRIER_FRAME + 1, 0)
      == (False, e.REJECT_FRAME_INVARIANT), "frame +1")
check(e.admit_check(1, 49, 1, "L0_CLOSED", e.CARRIER_FRAME, 1)
      == (False, e.ZOMBIE_CUT_PROPAGATION), "quarantine 1")
check(e.admit_check(1, 49, 1, "L0_CLOSED", e.CARRIER_FRAME, 2)
      == (False, e.REJECT_TYPE_SCALE), "quarantine 2")
check(e.admit_check(1, 49, 0, "NULL_ORIGIN", e.CARRIER_FRAME, 0)[0],
      "null origin admitted")
check(e.admit_check(1, 49, 1, e.L0_PENDING, e.CARRIER_FRAME, 0)
      == (False, e.REJECT_L0_CLOSURE), "pending axis refused by core")

# ------------------------------------------------------------ industrial chain
a = e.IndustrialLedger()
r1 = a.submit(300000000000000000, 49)
r2 = a.submit(300000000000000000, 50)
check(r1["admitted"] and r2["admitted"], "two cycles admitted")
check(a.verify_chain() == (True, e.COHERENT), "chain verifies")
check(a.entries[1]["prev_hash"] == a.entries[0]["hash"], "link prev=hash")
check(a.anchor == a.head == r2["hash"], "anchor at head")
check(len(r1["hash"]) == 64, "sha256 hex length")

# zombie: recorded by name, admission anchor does not advance
anchor_before = a.anchor
rz = a.submit(1, 51, quarantine=1)
check(not rz["admitted"] and rz["code"] == e.ZOMBIE_CUT_PROPAGATION,
      "zombie refused by name")
check(a.anchor == anchor_before, "zombie keeps admission anchor")
check(a.count() == 3 and a.verify_chain()[0], "refusal recorded, chain intact")
check(a.entries[-1]["body"]["status"] == "ZOMBIE_ISOLATED", "zombie status")
check(e.L0_PENDING not in {en["body"]["status"] for en in a.entries},
      "no pending status in ledger")

# frame refusal through submit
rf = a.submit(1, 52, frame=e.CARRIER_FRAME + 1)
check(rf["code"] == e.REJECT_FRAME_INVARIANT and a.anchor == anchor_before,
      "frame refusal keeps anchor")

# ------------------------------------------------------------- falsification
base = e.IndustrialLedger()
for seq in (12, 13, 14, 15):
    base.submit(seq, seq)
check(base.verify_chain()[0], "base chain intact")

tampered = copy.deepcopy(base.entries)
tampered[2]["body"]["value"] = 999
check(base.verify_chain(tampered)
      == (False, "ENTRY_HASH_MISMATCH_AT_2"), "tampered body caught at index")

tampered = copy.deepcopy(base.entries)
tampered[1]["hash"] = "f" * 64
check(base.verify_chain(tampered)[0] is False, "tampered hash caught")

tampered = copy.deepcopy(base.entries)
tampered[3]["seq"] = 99
check(base.verify_chain(tampered)
      == (False, "ENTRY_HASH_MISMATCH_AT_3"), "tampered seq caught")

deleted = copy.deepcopy(base.entries)
del deleted[1]
check(base.verify_chain(deleted)
      == (False, "CHAIN_BREAK_ALERT_AT_1"), "deletion caught")

reordered = copy.deepcopy(base.entries)
reordered[1], reordered[2] = reordered[2], reordered[1]
check(base.verify_chain(reordered)[0] is False, "reordering caught")
check(base.verify_chain(reordered)[1].startswith("CHAIN_BREAK_ALERT_AT_"),
      "reordering named as chain break")

malformed = copy.deepcopy(base.entries)
del malformed[0]["hash"]
check(base.verify_chain(malformed)
      == (False, "MALFORMED_ENTRY_AT_0"), "malformed entry caught")
check(base.verify_chain([]) == (True, e.COHERENT), "empty chain coherent")
check(base.verify_chain()[0], "original untouched by falsification copies")

# append-only mutation paths all refused, ledger untouched
n0, fp0 = base.count(), base.fingerprint()
d = base.delete_range(12, 48)
check(d["code"] == e.REJECT_APPEND_ONLY_MUTATION
      and d["alert"] == e.CHAIN_BREAK_ALERT, "delete range refused")
check(base.mutate_entry(0, "value", 1)["code"]
      == e.REJECT_APPEND_ONLY_MUTATION, "mutate refused")
check(base.overwrite_entry(0, {})["code"]
      == e.REJECT_APPEND_ONLY_MUTATION, "overwrite refused")
check(base.count() == n0 and base.fingerprint() == fp0,
      "ledger untouched by mutation attempts")

# ------------------------------------------------------------------ IN cases
cases = e.run_in_cases()
led2 = cases["ledger"]
check(cases["archive_before"] == 37, "seeded seq 12..48 = 37 entries")
check(cases["IN-01"]["admitted"] is False, "IN-01 refused")
check(cases["IN-01"]["code"] == e.REJECT_TYPE_SCALE, "IN-01 type/scale")
check(e.REJECT_L0_CLOSURE in cases["IN-01"]["reasons"], "IN-01 closure too")
check(cases["IN-02"]["admitted"] is False
      and cases["IN-02"]["code"] == e.REJECT_APPEND_ONLY_MUTATION
      and cases["IN-02"]["alert"] == e.CHAIN_BREAK_ALERT, "IN-02 refused")
check(cases["IN-01-R"]["admitted"] is True
      and cases["IN-01-R"]["seq"] == 49, "IN-01-R admitted seq 49")
check(cases["IN-02-R"]["admitted"] is True
      and cases["IN-02-R"]["seq"] == 50, "IN-02-R admitted seq 50")
check(cases["IN-02-R"]["masked_active"] == list(range(12, 49)),
      "tombstone masks exactly 12..48 active")
check(49 in led2.active_context and 50 in led2.active_context,
      "seq 49/50 stay active")
check(all(s not in led2.active_context for s in range(12, 49)),
      "masked seqs leave active window")
check(led2.count() == 37 + 3, "archive only grew: IN-01, IN-01-R, IN-02-R")
check(led2.verify_chain() == (True, e.COHERENT), "IN ledger chain intact")
check(led2.tombstone_masks == [(12, 48, e.ACTIVE_CONTEXT_ONLY)],
      "mask scope recorded")

# tombstone margins: wrong scope / inverted range refused and recorded
w = e.IndustrialLedger()
w.submit(1, 12)
rw = w.append_tombstone_mask(12, 48, "ARCHIVE", 50)
check(not rw["admitted"]
      and rw["code"] == e.REJECT_APPEND_ONLY_MUTATION, "archive scope refused")
check(12 in w.active_context, "active window untouched on wrong scope")
rw2 = w.append_tombstone_mask(48, 12, e.ACTIVE_CONTEXT_ONLY, 51)
check(not rw2["admitted"], "inverted range refused")

# --------------------------------------------------------------- determinism
def build():
    x = e.IndustrialLedger()
    x.submit(300000000000000000, 49)
    x.submit(1, 50, quarantine=1)
    x.append_tombstone_mask(49, 49, e.ACTIVE_CONTEXT_ONLY, 51)
    return x


fps = [build().fingerprint() for _ in range(3)]
check(fps[0] == fps[1] == fps[2], "same fingerprint across 3 builds")
anchors = [build().anchor for _ in range(3)]
check(anchors[0] == anchors[1] == anchors[2], "same anchor across 3 builds")
check(e.run_in_cases()["ledger"].fingerprint()
      == e.run_in_cases()["ledger"].fingerprint(), "IN cases deterministic")
s1, _, _ = e.execute_operator_cycle({}, [], 49, e.GENESIS_HASH)
s2, _, _ = e.execute_operator_cycle({}, [], 49, e.GENESIS_HASH)
check(s1.operator_chain == s2.operator_chain, "symbolic cycle deterministic")

# vocabulary guard: the two forbidden words appear nowhere in the engine
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "a1_anchor_engine.py"), encoding="utf-8").read().lower()
for word in ("valid" + "ated", "invalid" + "ated"):
    check(word not in src, "forbidden vocabulary absent: %s" % word)

print("assertions executed:", COUNT)
print("all tests passed")
print("determinism fingerprint:", fps[0])
print("in-cases fingerprint:", led2.fingerprint())

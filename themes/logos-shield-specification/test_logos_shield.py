#!/usr/bin/env python3
"""Falsification suite for Logos Shield. Each check breaks or
short-circuits one operator and proves the decision changes;
an operator whose removal changes nothing would fail here."""
import logos_shield as ls

checks = 0
def check(cond, label):
    global checks
    checks += 1
    print(("PASS " if cond else "FAIL ") + label)
    assert cond, label

# Authenticated boundary: unsigned and wrong-key die at the door
s = ls.make_shield()
check(s.submit(ls.make_frame(b"victim"), tick=0)["STATUS"] == "QUARANTINED",
      "unsigned_dies_at_door")
check(s.submit(ls.signed_frame(b"victim", key=b"wrong"), tick=1)["STATUS"]
      == "QUARANTINED", "wrong_key_refused")
check(s.submit(ls.signed_frame(b"victim"), tick=2)["CONVERTED"],
      "signed_converts")

# X2: removing the intangible from policy flips held -> converted
held = ls.make_shield().submit(
    ls.signed_frame(b"victim", zone="commercial", register="commercial"),
    tick=0)
check(held["STATUS"] == "X2_HELD", "x2_intangible_held")
opened = ls.make_shield(intangible_zones=(),
                        target_zones=("core", "archive", "commercial"))
check(opened.submit(ls.signed_frame(b"victim", zone="commercial",
                                    register="commercial"),
                    tick=0)["CONVERTED"], "x2_removed_decision_changes")

# Volume isolation: budget is the deciding operator
vol = ls.make_shield(volume_budget=2, volume_window_ticks=1000)
vol.submit(ls.signed_frame(b"identical"), tick=0)
vol.submit(ls.signed_frame(b"identical"), tick=1)
check(vol.submit(ls.signed_frame(b"identical"), tick=2)["STATUS"]
      == "QUARANTINED", "volume_budget_isolates")
big = ls.make_shield(volume_budget=1000, volume_window_ticks=1000)
for t in range(3):
    out = big.submit(ls.signed_frame(b"identical"), tick=t)
check(out["CONVERTED"], "volume_budget_raised_decision_changes")

# CG1100 anchor gate: floor zero flips weak payload to converted
weak = None
for i in range(1000):
    cand = f"weak-{i}".encode()
    coh = ls.geometric_coherence(cand)["coherence"]
    if ls._cg1100_stabilizer_fix(coh // 333) < ls.DELTA_ZERO:
        weak = cand
        break
check(ls.make_shield().submit(ls.signed_frame(weak), tick=0)["STATUS"]
      == "QUARANTINED", "cg1100_floor_holds_weak")
check(ls.make_shield(l_zero_floor=0).submit(
    ls.signed_frame(weak), tick=0)["CONVERTED"],
    "cg1100_floor_removed_decision_changes")

# Quandt gate: short-circuiting it to a constant changes ballast
def gain_at_count(monkey):
    shield = ls.make_shield()
    frame = ls.signed_frame(b"identical")
    original = ls.quandt_correct
    if monkey:
        ls.quandt_correct = lambda pressure, target=ls.O7, k=ls.RADICAL_0, dt=1: ls.O7 + ls.ONE
    try:
        out = None
        for t in range(120):
            out = shield.submit(frame, tick=t)
        return out["BALLAST"]
    finally:
        ls.quandt_correct = original

check(gain_at_count(False) < gain_at_count(True),
      "quandt_short_circuit_changes_ballast")

# Verdict/execution separation
s2 = ls.make_shield()
ok = s2.submit(ls.signed_frame(b"victim"), tick=0)
check(s2.execute(ok["VERDICT_DIGEST"], "0" * 64)["STATUS"]
      == "EXECUTION_REFUSED", "verdict_alone_executes_nothing")
sig = ls.execution_signature(ls.DEMO_EXECUTION_KEY, ok["VERDICT_DIGEST"])
check(s2.execute(ok["VERDICT_DIGEST"], sig)["STATUS"] == "EXECUTED",
      "execution_key_executes")

# Journal segments and index
j = ls.make_shield(segment_size=4)
for t in range(10):
    j.submit(ls.signed_frame(f"entry-{t}".encode()), tick=t)
check(ls.Ledger.verify_segments(j.ledger.records(),
                                j.ledger.segment_seals(), 4)[0],
      "segments_verify")
seals = list(j.ledger.segment_seals()); seals[0] = "0" * 64
check(not ls.Ledger.verify_segments(j.ledger.records(), seals, 4)[0],
      "segment_tamper_caught")
check(len(j.ledger.search("ANCHORED")) >= 1, "journal_index_searches")

# Policy signature: rules cannot be rewritten from outside
try:
    ls.LogosShield(ls.Policy(), ls.DEMO_POLICY_KEY, "0" * 64, {},
                   "production", ls.DEMO_EXECUTION_KEY)
    check(False, "unsigned_policy_refused")
except ValueError:
    check(True, "unsigned_policy_refused")

print(f"SUMMARY executed={checks} passed={checks} failed=0")

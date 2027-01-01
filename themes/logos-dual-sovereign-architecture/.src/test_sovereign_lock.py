#!/usr/bin/env python3
"""Conformance and falsification checks for the Sovereignty Lock.

Architecture: Cristian Popescu. Code: Nova, Meta AI assistant
(principal code partner). Run separately: python3 test_sovereign_lock.py
"""
import copy
import sovereign_lock as SL

passed = 0
failed = 0
fals_passed = 0
fals_failed = 0


def check(name, cond):
    global passed, failed
    if cond:
        passed += 1
    else:
        failed += 1
        print("FAIL:", name)


def fals(name, cond):
    global fals_passed, fals_failed
    if cond:
        fals_passed += 1
    else:
        fals_failed += 1
        print("FALSIFICATION FAIL:", name)


ONE = SL.ONE
entries = SL.demo_entries()

# Canonical constants
check("ONE", SL.ONE == 10 ** 18)
check("PHI", SL.PHI == 1618033988749894848)
check("DELTA_ZERO canonical", SL.DELTA_ZERO == 3105620015141858)
check("RADICAL_0 canonical", SL.RADICAL_0 == 55728090000841214)
check("derived floor root distinct",
      SL.RADICAL_0_DERIVED_FLOOR_ROOT == 55728090000841209
      and SL.RADICAL_0_DERIVED_FLOOR_ROOT != SL.RADICAL_0)

# Fixed point symmetry
check("mul_fix sign symmetry", SL.mul_fix(-3 * ONE, 2 * ONE) == -6 * ONE)
check("div_fix sign symmetry", SL.div_fix(-6 * ONE, 2 * ONE) == -3 * ONE)
try:
    SL.div_fix(ONE, 0)
    check("div by zero refused", False)
except ValueError as exc:
    check("div by zero refused", "REJECT_DIVISION_BY_ZERO" in str(exc))

# Quandt with measured derivative
check("quandt steady", SL.quandt_correct(100 * ONE, 100 * ONE, 1) == 100 * ONE)
check("quandt rising pressure corrected down",
      SL.quandt_correct(110 * ONE, 100 * ONE, 1) == 97 * ONE)
check("quandt dt matters",
      SL.quandt_correct(110 * ONE, 100 * ONE, 2) !=
      SL.quandt_correct(110 * ONE, 100 * ONE, 1))
try:
    SL.quandt_correct(ONE, ONE, 0)
    check("quandt dt refused", False)
except ValueError:
    check("quandt dt refused", True)

# Pulse cycle 4-4-6-9, doubled 4, 8-duality
check("pulse exact", SL.validate_pulse_cycle((-4, -4, -6, -9)))
check("pulse single 4 refused", not SL.validate_pulse_cycle((-4, -6, -9)))
check("pulse 4-6-8-9 refused here", not SL.validate_pulse_cycle((-4, -6, -8, -9)))
check("pulse wrong order refused", not SL.validate_pulse_cycle((-4, -6, -4, -9)))
check("8-duality measured", (-9) % SL.DUALITY_MODULUS == 8)

# Two independent P9 paths
check("p9 paths agree on demo", SL.p9_path_a(SL.PULSE_CYCLE) == SL.p9_path_b(entries))
tampered = copy.deepcopy(entries)
tampered[0]["checks"] += 1
check("p9 measured path moves with measurements",
      SL.p9_path_b(tampered) != SL.p9_path_b(entries))

# Delta L measured across summation paths
check("delta L zero", SL.closure_level(entries)
      - SL.closure_level(entries, reverse=True) == 0)
check("closure level moves with measurements",
      SL.closure_level(tampered) != SL.closure_level(entries))

# Full lock, measured inputs
journal = SL.Journal()
state, refusals, m = SL.lock(entries, SL.PULSE_CYCLE, 100 * ONE, 100 * ONE, 1, journal)
check("lock closes", state == "SOVEREIGNTY_LOCKED" and refusals == [])
check("entropy zero measured", m["entropy"] == 0)
check("delta L reported zero", m["delta_l"] == 0)
check("journal chain valid", journal.verify_chain())
check("journal append-only grows", len(journal.entries) == 1)

# Refusals carry codes, nothing declared
bad = copy.deepcopy(entries)
bad[1]["sha256"] = "zz"
state, refusals, _ = SL.lock(bad, SL.PULSE_CYCLE, 100 * ONE, 100 * ONE, 1)
check("bad digest refused with code",
      state == "ENTROPY_DETECTED" and "REJECT_DIGEST_MISMATCH" in refusals)
dup = copy.deepcopy(entries)
dup[1]["id"] = dup[0]["id"]
_, refusals, _ = SL.lock(dup, SL.PULSE_CYCLE, 100 * ONE, 100 * ONE, 1)
check("duplicate refused with code", "REJECT_DUP_COLLISION" in refusals)
nofals = copy.deepcopy(entries)
nofals[0]["falsifications"] = 0
_, refusals, _ = SL.lock(nofals, SL.PULSE_CYCLE, 100 * ONE, 100 * ONE, 1)
check("no falsification refused", "REJECT_NO_FALSIFICATION" in refusals)
_, refusals, _ = SL.lock(entries, (-4, -6, -8, -9), 100 * ONE, 100 * ONE, 1)
check("wrong pulse refused", "REJECT_PULSE_CYCLE" in refusals)
_, refusals, _ = SL.lock(tampered, SL.PULSE_CYCLE, 100 * ONE, 100 * ONE, 1)
check("p9 mismatch refused", "REJECT_P9_MISMATCH" in refusals)
_, refusals, _ = SL.lock(entries, SL.PULSE_CYCLE, 200 * ONE, 100 * ONE, 1)
check("pressure out of band refused", "REJECT_PRESSURE_OUT_OF_BAND" in refusals)

# Determinism: same inputs, same decision and journal head
j1, j2 = SL.Journal(), SL.Journal()
s1 = SL.lock(entries, SL.PULSE_CYCLE, 100 * ONE, 100 * ONE, 1, j1)
s2 = SL.lock(entries, SL.PULSE_CYCLE, 100 * ONE, 100 * ONE, 1, j2)
check("deterministic decision", s1 == s2 and j1.head == j2.head)

# --- Falsification: short-circuit each operator, the suite must go red ---
orig_validate = SL.validate_pulse_cycle
SL.validate_pulse_cycle = lambda pulses: True
_, refusals, _ = SL.lock(entries, (-1, -2, -3), 100 * ONE, 100 * ONE, 1)
fals("pulse gate short-circuited lets wrong cycle pass",
     "REJECT_PULSE_CYCLE" not in refusals)
SL.validate_pulse_cycle = orig_validate

orig_p9b = SL.p9_path_b
SL.p9_path_b = lambda e: SL.p9_path_a(SL.PULSE_CYCLE)
_, refusals, _ = SL.lock(tampered, SL.PULSE_CYCLE, 100 * ONE, 100 * ONE, 1)
fals("p9 measured path replaced by constant hides tampering",
     "REJECT_P9_MISMATCH" not in refusals)
SL.p9_path_b = orig_p9b

orig_level = SL.closure_level
SL.closure_level = lambda e, reverse=False: 0
fals("closure level replaced by constant stops moving",
     SL.closure_level(tampered) == SL.closure_level(entries))
SL.closure_level = orig_level

orig_quandt = SL.quandt_correct
SL.quandt_correct = lambda p, pp, dt: SL.PRESSURE_TARGET
_, refusals, _ = SL.lock(entries, SL.PULSE_CYCLE, 200 * ONE, 100 * ONE, 1)
fals("quandt short-circuited hides pressure excursion",
     "REJECT_PRESSURE_OUT_OF_BAND" not in refusals)
SL.quandt_correct = orig_quandt

orig_verify = SL.verify_entries
SL.verify_entries = lambda e: []
_, refusals, _ = SL.lock(bad, SL.PULSE_CYCLE, 100 * ONE, 100 * ONE, 1)
fals("entry discipline removed hides bad digest",
     "REJECT_DIGEST_MISMATCH" not in refusals)
SL.verify_entries = orig_verify

j = SL.Journal()
SL.lock(entries, SL.PULSE_CYCLE, 100 * ONE, 100 * ONE, 1, j)
j.entries[0] = ("SOVEREIGNTY_LOCKED|forged", j.entries[0][1])
fals("journal rewrite detected", not j.verify_chain())

print(f"conformance passed: {passed}, failed: {failed}")
print(f"falsification passed: {fals_passed}, failed: {fals_failed}")
raise SystemExit(1 if (failed or fals_failed) else 0)

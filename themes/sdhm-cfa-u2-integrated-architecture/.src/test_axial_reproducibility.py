"""Conformance and falsification checks for the axial reproducibility
proof. Run separately: python3 test_axial_reproducibility.py"""
import axial_reproducibility as ax

passed = failed = 0

def check(name, cond):
    global passed, failed
    if cond:
        passed += 1; print("PASS", name)
    else:
        failed += 1; print("FAIL", name)

# Canonical constants
check("ONE canonical", ax.ONE == 10 ** 18)
check("PHI canonical", ax.PHI == 1618033988749894848)
check("DELTA_ZERO canonical", ax.DELTA_ZERO == 3105620015141858)
check("RADICAL_0 canonical", ax.RADICAL_0 == 55728090000841214)
check("floor root distinct, 5 below",
      ax.RADICAL_0 - ax.RADICAL_0_FLOOR_ROOT == 5)

# Every path agrees on elementary operations, signs included
pairs = [(ax.PHI, ax.RADICAL_0), (-ax.PHI, ax.DELTA_ZERO),
         (ax.RADICAL_0, -ax.RADICAL_0), (123456789012345678, 987654321),
         (-1, ax.PHI), (0, ax.PHI), (ax.ONE, ax.ONE)]
for a, b in pairs:
    ref_m, ref_d = ax.mul_fix_a(a, b), ax.div_fix_a(a, b + 1)
    for name, (mul, div) in ax.PATHS.items():
        check(f"mul agrees {name} {a},{b}", mul(a, b) == ref_m)
        check(f"div agrees {name} {a},{b}", div(a, b + 1) == ref_d)

# The whole pipeline, bit for bit, on every path and several lengths
for steps in (1, 4, 64, 512, 2048):
    proof = ax.prove(steps)
    check(f"identical state steps={steps}", proof["identical_state"])
    check(f"identical seal steps={steps}", proof["identical_seal"])

# Determinism: same input, same output, run twice
check("rerun identical", ax.prove(512)["seal"] == ax.prove(512)["seal"])

# Floats refused in decisions
try:
    ax.mul_fix_a(1.5, ax.ONE); check("float refused", False)
except TypeError:
    check("float refused", True)

# --- Falsifications: break an operator, the proof must fall -------------
mul, div = ax.PATHS["unbounded"]
base = ax.axial_pipeline(mul, div, 512)
check("F1 pulse removed changes seal",
      ax.axial_pipeline(mul, div, 512, pulse=False)[2] != base[2])
check("F2 triangle replaced by constant changes seal",
      ax.axial_pipeline(mul, div, 512, triangle=100)[2] != base[2])
check("F3 floor instead of trunc-toward-zero diverges on negatives",
      (-ax.PHI * ax.DELTA_ZERO) // ax.ONE != ax.mul_fix_a(-ax.PHI, ax.DELTA_ZERO))
float_state = int((ax.RADICAL_0 / ax.ONE) * (ax.PHI / ax.ONE) * ax.ONE)
check("F4 float path loses bits against exact path",
      float_state != ax.mul_fix_a(ax.RADICAL_0, ax.PHI))
_calls = {"n": 0}
def _perturbed(a, b):
    _calls["n"] += 1
    return mul(a, b) + (ax.ONE if _calls["n"] == 1 else 0)
check("F5 one whole unit perturbed once changes seal",
      ax.axial_pipeline(_perturbed, div, 512)[2] != base[2])
check("F6 seal binds step count",
      ax.axial_pipeline(mul, div, 513)[2] != base[2])

print(f"TOTAL {passed} passed, {failed} failed")
raise SystemExit(1 if failed else 0)

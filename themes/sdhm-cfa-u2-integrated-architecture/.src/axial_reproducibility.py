"""AXIAL-LOGOS OMEGA - exact reproducibility proof.

System architecture & structure: Cristian Popescu
Code: Nova, Meta AI assistant, principal code partner

The same axial calculation is executed on independent arithmetic paths
that imitate different machines: unbounded integers, 32-bit limbs and
64-bit limbs. Every path must land on the identical integer, bit for
bit, and on the identical seal. Integer arithmetic from end to end.
No floating point in any decision. No probabilities. No wall clock.
"""
from __future__ import annotations

import hashlib

ONE = 10 ** 18
PHI = 1618033988749894848            # floor(phi * 10^18)
DELTA_ZERO = 3105620015141858        # floor(phi^-12 * 10^18)
RADICAL_0 = 55728090000841214        # canonical: floor(phi^-6 * 10^18)
RADICAL_0_FLOOR_ROOT = 55728090000841209  # derived isqrt(DELTA_ZERO*ONE)
TRIANGLE = 121                       # 11^2 asymmetric flux operator
SQUARE = 100                         # 10^2 symmetric anchor operator
PULSE_CYCLE = (4, 6, 8, 9)           # alignment, correction, anchor, seal


def require_int(name, value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " must be an integer")
    return value


# --- Path A: unbounded integers (the reference machine) -------------------
def mul_fix_a(a, b):
    """Fixed-point multiply at 10^18, truncating toward zero."""
    require_int("a", a); require_int("b", b)
    q = (abs(a) * abs(b)) // ONE
    return q if (a < 0) == (b < 0) else -q


def div_fix_a(a, b):
    require_int("a", a); require_int("b", b)
    if b == 0:
        raise ZeroDivisionError("division by zero")
    q = (abs(a) * ONE) // abs(b)
    return q if (a < 0) == (b < 0) else -q


# --- Paths B/C: limb arithmetic (narrow machines) -------------------------
def _to_limbs(n, bits):
    mask = (1 << bits) - 1
    limbs = []
    while n:
        limbs.append(n & mask)
        n >>= bits
    return limbs or [0]


def _from_limbs(limbs, bits):
    n = 0
    for limb in reversed(limbs):
        n = (n << bits) | limb
    return n


def _mul_limbs(x, y, bits):
    """Schoolbook limb multiplication with explicit carry propagation,
    the way a narrow-word machine must do it."""
    mask = (1 << bits) - 1
    out = [0] * (len(x) + len(y))
    for i, xi in enumerate(x):
        carry = 0
        for j, yj in enumerate(y):
            t = out[i + j] + xi * yj + carry
            out[i + j] = t & mask
            carry = t >> bits
        k = i + len(y)
        while carry:
            t = out[k] + carry
            out[k] = t & mask
            carry = t >> bits
            k += 1
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def _divmod_limbs(num, den, bits):
    """Long division limb by limb; quotient and remainder exact."""
    if den == 0:
        raise ZeroDivisionError("division by zero")
    q, r = 0, 0
    for limb in reversed(_to_limbs(num, bits)):
        r = (r << bits) | limb
        digit, r = divmod(r, den)
        q = (q << bits) | digit
    return q, r


def mul_fix_limb(a, b, bits):
    require_int("a", a); require_int("b", b)
    prod = _from_limbs(_mul_limbs(_to_limbs(abs(a), bits),
                                  _to_limbs(abs(b), bits), bits), bits)
    q, _ = _divmod_limbs(prod, ONE, bits)
    return q if (a < 0) == (b < 0) else -q


def div_fix_limb(a, b, bits):
    require_int("a", a); require_int("b", b)
    if b == 0:
        raise ZeroDivisionError("division by zero")
    num = _from_limbs(_mul_limbs(_to_limbs(abs(a), bits),
                                 _to_limbs(ONE, bits), bits), bits)
    q, _ = _divmod_limbs(num, abs(b), bits)
    return q if (a < 0) == (b < 0) else -q


PATHS = {
    "unbounded": (mul_fix_a, div_fix_a),
    "limb32": (lambda a, b: mul_fix_limb(a, b, 32),
               lambda a, b: div_fix_limb(a, b, 32)),
    "limb64": (lambda a, b: mul_fix_limb(a, b, 64),
               lambda a, b: div_fix_limb(a, b, 64)),
    "limb16": (lambda a, b: mul_fix_limb(a, b, 16),
               lambda a, b: div_fix_limb(a, b, 16)),
}


def axial_pipeline(mul, div, steps=512, pulse=True, triangle=TRIANGLE):
    """One axial calculation: flux through the triangle operator, anchor
    on the square, pulse 4-6-8-9 gating each step, Unit Zero subtracted
    on the seal beat. Returns (state, seal)."""
    x = RADICAL_0
    acc = 0
    for i in range(steps):
        beat = PULSE_CYCLE[i % 4] if pulse else 1
        x = mul(x, PHI) // beat + triangle * (i + 1)
        x = div(x, SQUARE * ONE // 100) if i % 4 == 2 else x
        if i % 4 == 3:
            x -= DELTA_ZERO // beat
        acc += x
    seal = hashlib.sha256(
        ("|".join((str(steps), str(x), str(acc)))).encode("utf-8")
    ).hexdigest()
    return x, acc, seal


def prove(steps=512):
    results = {name: axial_pipeline(mul, div, steps)
               for name, (mul, div) in PATHS.items()}
    states = {r[0] for r in results.values()}
    seals = {r[2] for r in results.values()}
    return {
        "paths": sorted(results),
        "identical_state": len(states) == 1,
        "identical_seal": len(seals) == 1,
        "state": results["unbounded"][0],
        "seal": results["unbounded"][2],
        "results": results,
    }


if __name__ == "__main__":
    proof = prove()
    for name in proof["paths"]:
        print(name, proof["results"][name][0], proof["results"][name][2][:16])
    print("identical_state", proof["identical_state"])
    print("identical_seal", proof["identical_seal"])

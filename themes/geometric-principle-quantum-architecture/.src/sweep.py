#!/usr/bin/env python3
"""Massive deterministic correlation sweep, declared reduced model.

Reduced phenomenological model with declared coefficients, stated as
specification. Margin is an integer quadratic form over eight axes:
curvature class, asymmetric offset class, scaling dilation class,
crossed-cone angle, funnel coupling class, plasma confinement class,
radial depth, polar dilation class. Coherent where margin > 0.
No axis carries an imposed cutoff; every boundary is the zero set
of the margin form. Vectorised with numpy, declared. Integer form.
"""
import itertools
import json
import numpy as np

AXES = {
    "curvature": list(range(24)),
    "asym_offset": list(range(20)),
    "dilation": list(range(10)),
    "cone_deg": list(range(6, 30)),
    "funnel": list(range(20)),
    "plasma": list(range(20)),
    "radial_depth": list(range(1, 9)),
    "polar_class": list(range(10)),
}
CENTRES = {"curvature": 11, "asym_offset": 10, "dilation": 5,
           "cone_deg": 14, "funnel": 10, "plasma": 10,
           "radial_depth": 5, "polar_class": 5}
BASE = 13500
# Declared coefficients of the margin form.
COEF = {"curvature": 70, "asym_offset": 60, "dilation": 200,
        "cone_deg": 90, "funnel": 55, "plasma": 55,
        "radial_depth": 260, "polar_class": 180,
        "curv_asym": 22, "dilation_curv": 40, "funnel_plasma": 18,
        "cone_plasma": 10, "radial_polar": 30, "curv_cone": 14,
        "asym_polar": 26, "dilation_funnel": 18}

def run():
    th, f, p, r, t = np.meshgrid(
        AXES["cone_deg"], AXES["funnel"], AXES["plasma"],
        AXES["radial_depth"], AXES["polar_class"], indexing="ij")
    thc, fc, pc, rc, tc = (th - CENTRES["cone_deg"],
                           f - CENTRES["funnel"],
                           p - CENTRES["plasma"],
                           r - CENTRES["radial_depth"],
                           t - CENTRES["polar_class"])
    inner = (COEF["cone_deg"] * thc ** 2 + COEF["funnel"] * fc ** 2
             + COEF["plasma"] * pc ** 2
             + COEF["radial_depth"] * rc ** 2
             + COEF["polar_class"] * tc ** 2
             + COEF["funnel_plasma"] * fc * pc
             + COEF["cone_plasma"] * thc * pc
             + COEF["radial_polar"] * rc * tc).astype(np.int64)
    thc = thc.astype(np.int64); fc = fc.astype(np.int64)
    tc = tc.astype(np.int64)
    total = 1
    for values in AXES.values():
        total *= len(values)
    coherent = 0
    best_margin = None
    best_config = None
    by_cone = np.zeros(len(AXES["cone_deg"]), dtype=np.int64)
    by_curvature = {}
    for k, a, d in itertools.product(AXES["curvature"],
                                     AXES["asym_offset"],
                                     AXES["dilation"]):
        kc = k - CENTRES["curvature"]
        ac = a - CENTRES["asym_offset"]
        dc = d - CENTRES["dilation"]
        outer = (COEF["curvature"] * kc ** 2
                 + COEF["asym_offset"] * ac ** 2
                 + COEF["dilation"] * dc ** 2
                 + COEF["curv_asym"] * kc * ac
                 + COEF["dilation_curv"] * dc * kc)
        margin = (BASE - outer - inner
                  - COEF["curv_cone"] * kc * thc
                  - COEF["asym_polar"] * ac * tc
                  - COEF["dilation_funnel"] * dc * fc)
        mask = margin > 0
        count = int(mask.sum())
        coherent += count
        by_curvature[k] = by_curvature.get(k, 0) + count
        by_cone += mask.reshape(len(AXES["cone_deg"]), -1).sum(axis=1)
        idx = int(np.argmax(margin))
        value = int(margin.flat[idx])
        if best_margin is None or value > best_margin:
            best_margin = value
            pos = np.unravel_index(idx, margin.shape)
            best_config = {
                "curvature": k, "asym_offset": a, "dilation": d,
                "cone_deg": AXES["cone_deg"][pos[0]],
                "funnel": AXES["funnel"][pos[1]],
                "plasma": AXES["plasma"][pos[2]],
                "radial_depth": AXES["radial_depth"][pos[3]],
                "polar_class": AXES["polar_class"][pos[4]]}
    per_cone_total = total // len(AXES["cone_deg"])
    return {"total": total, "coherent": coherent,
            "coherent_percent_x100": coherent * 10000 // total,
            "best_margin": best_margin, "best_config": best_config,
            "by_cone": {str(deg): int(by_cone[i])
                        for i, deg in enumerate(AXES["cone_deg"])},
            "per_cone_total": per_cone_total,
            "by_curvature": {str(k): v for k, v
                             in sorted(by_curvature.items())}}

if __name__ == "__main__":
    print(json.dumps(run(), indent=2))

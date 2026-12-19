"""Inverse Coanda heart section: deterministic integer variant sweep.

Declared proxy model, not CFD and not bench data.  Every input and every
decision quantity is an integer.  Scores are permille (parts per thousand).
The full grid is evaluated with NumPy int32 vectorisation (declared);
a scaled-down pure-Python grid reproduces the same formulas for print.
No randomness, no probabilities, no wall clock in state.
"""
import itertools
import json
import math

# tan(alpha) * 1000 for alpha = 0..30 degrees, integer table.
TAN_PERMILLE = (0, 17, 35, 52, 70, 87, 105, 123, 141, 158, 176, 194,
                213, 231, 249, 268, 287, 306, 325, 344, 364, 384, 404,
                424, 445, 466, 488, 510, 532, 554, 577)

STAGES = (1, 2, 3, 4, 5)
ALPHA_DEG = tuple(range(2, 31))                    # 29 cone half-angles
PATTERNS = (0, 1, 2)                               # equal, ascending, descending
GAP_UM = (20, 30, 40, 50, 65, 80, 100, 125, 150, 175, 200, 225, 250,
          275, 300, 340, 380, 420, 460, 500)      # 20 channel gaps
PRESSURE_BAR = (tuple(range(5, 101, 5)) +
                (125, 150, 175, 200, 225, 250, 300, 350))   # 28 regimes
DENSITY = (700, 800, 850, 900, 1000, 1100)         # kg/m3, declared
VISCOSITY_CST = (5, 10, 15, 20, 30, 40, 55, 70, 90, 115, 145, 180)
HONEYCOMB = (0, 200, 400, 600, 800, 1000)          # permille coefficients
MEMBRANE = (0, 250, 500, 750, 1000)
MICROCHANNEL = (0, 250, 500, 750, 1000)
GRID_SIZES = (len(STAGES), len(ALPHA_DEG), len(PATTERNS), len(GAP_UM),
              len(PRESSURE_BAR), len(DENSITY), len(VISCOSITY_CST),
              len(HONEYCOMB), len(MEMBRANE), len(MICROCHANNEL))
GRID_VARIANTS = math.prod(GRID_SIZES)


def clamp(value, low=0, high=1000):
    return low if value < low else high if value > high else value


def stage_angles(alpha_deg, stages, pattern):
    """Declared stage half-angles in millidegrees around the mean angle."""
    if pattern == 0:
        return tuple(alpha_deg * 1000 for _ in range(stages))
    step = 1500 if pattern == 1 else -1500
    mid = (stages - 1) * step // 2
    return tuple(max(500, alpha_deg * 1000 + i * step - mid)
                 for i in range(stages))


def evaluate(stages, alpha_deg, pattern, gap_um, pressure_bar, density,
             viscosity_cst, honeycomb, membrane, microchannel,
             radius_mm=50, asymmetry_permille=0):
    """One variant.  All integers in, all integers out.

    Declared proxy quantities: signed normal-gradient inversion index
    (positive = repulsion / self-centring, negative = classic Coanda
    adhesion), cushion thickness, wall-shear reduction, dynamic sealing
    versus gap leakage, entrainment, section continuity A(z) > 0,
    axial L=0 residual and transient stability margin.
    """
    turn = stages * TAN_PERMILLE[alpha_deg]
    geom_turn = 1000 * turn // (turn + 420)
    gap_factor = 1000 * gap_um // (gap_um + 140)
    pattern_adj = (0, 45, -35)[pattern]
    radius_adj = (50 - radius_mm) // 2          # tighter radius adheres more
    inversion = (geom_turn * 65 // 100 + gap_factor * 25 // 100
                 + pattern_adj + radius_adj - 430
                 + honeycomb // 10 + membrane // 20 - microchannel // 25
                 + min(80, pressure_bar // 4) - viscosity_cst // 4)
    if inversion <= 0:
        cushion_ratio = max(0, 40 + inversion // 10)
    else:
        cushion_ratio = 180 + 620 * inversion // (inversion + 260)
    cushion_um = gap_um * cushion_ratio // 1000
    viscosity_opt = max(0, 120 - abs(viscosity_cst - 55))
    shear = clamp(cushion_ratio * 78 // 100 + viscosity_opt
                  + honeycomb // 12 - min(90, pressure_bar // 5))
    barrier = (180 + stages * 85 + microchannel * 35 // 100
               + membrane * 25 // 100 + min(180, pressure_bar // 2))
    leak_raw = gap_um ** 3 // (viscosity_cst * 50)
    sealing = 1000 * barrier // (barrier + leak_raw // 10 + 1)
    entrainment = clamp(
        420 + stages * 45 + min(220, pressure_bar * 2 // 3)
        + (density - 700) // 5 + honeycomb // 15 - membrane // 20
        - abs(alpha_deg - 16) * 18 - abs(gap_um - 200) // 2)
    stability = clamp(
        520 + honeycomb * 28 // 100 + membrane * 18 // 100
        + min(150, viscosity_cst) + gap_factor // 5
        - pressure_bar * 55 // 100
        - max(0, alpha_deg - 20) * 12 - stages * 8)
    area_min = (1000 - stages * alpha_deg * 4 - gap_um // 5
                - asymmetry_permille // 2)
    l0_residual = (0, 55, 70)[pattern] + asymmetry_permille
    complexity = (stages * 12 + honeycomb // 18 + membrane // 22
                  + microchannel // 25 + viscosity_cst // 3)
    inversion_score = clamp(500 + inversion)
    score = ((sealing * 300 + shear * 250 + entrainment * 200
              + stability * 200 + inversion_score * 100) // 1050
             - complexity // 4 - l0_residual // 2)
    if area_min <= 0:
        score = -1
    return {
        "stages": stages, "alpha_deg": alpha_deg, "pattern": pattern,
        "stage_angles_mdeg": stage_angles(alpha_deg, stages, pattern),
        "gap_um": gap_um, "pressure_bar": pressure_bar,
        "density_kg_m3": density, "viscosity_cst": viscosity_cst,
        "honeycomb_permille": honeycomb, "membrane_permille": membrane,
        "microchannel_permille": microchannel, "radius_mm": radius_mm,
        "asymmetry_permille": asymmetry_permille,
        "inversion_index_permille": inversion,
        "inverted": inversion > 0,
        "cushion_ratio_permille": cushion_ratio, "cushion_um": cushion_um,
        "shear_reduction_permille": shear, "sealing_permille": sealing,
        "leak_raw_declared": leak_raw,
        "entrainment_permille": entrainment,
        "stability_permille": stability, "area_min_permille": area_min,
        "l0_residual_permille": l0_residual, "complexity_permille": complexity,
        "score_permille": score,
    }


def _geometry_rows():
    rows = []
    for stages, alpha, pattern, gap in itertools.product(
            STAGES, ALPHA_DEG, PATTERNS, GAP_UM):
        turn = stages * TAN_PERMILLE[alpha]
        geom_turn = 1000 * turn // (turn + 420)
        gap_factor = 1000 * gap // (gap + 140)
        rows.append((stages, alpha, pattern, gap,
                     geom_turn * 65 // 100 + gap_factor * 25 // 100
                     + (0, 45, -35)[pattern] - 430,
                     gap_factor))
    return rows


def _fluid_rows():
    return [(p, d, v) for p, d, v in itertools.product(
        PRESSURE_BAR, DENSITY, VISCOSITY_CST)]


def _surface_rows():
    return list(itertools.product(HONEYCOMB, MEMBRANE, MICROCHANNEL))


def sweep_full(workers=4):
    """Evaluate every grid variant exactly once, NumPy int32 chunks.

    Returns global best, best per pressure regime, inversion counts,
    scalarisation candidates for the Pareto frontier, and the exact
    variant count.  Chunking changes nothing in the arithmetic: every
    chunk computes the same integer formulas as evaluate().
    """
    import numpy as np
    from concurrent.futures import ProcessPoolExecutor

    geom = _geometry_rows()
    fluid = _fluid_rows()
    surf = _surface_rows()
    assert len(geom) * len(fluid) * len(surf) == GRID_VARIANTS
    chunks = [(i, min(i + 435, len(geom))) for i in range(0, len(geom), 435)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(_sweep_chunk, chunks))
    best = max((p["best"] for p in parts), key=lambda r: r["score_permille"])
    per_pressure = {}
    for part in parts:
        for pressure, cand in part["per_pressure"].items():
            if (pressure not in per_pressure or cand["score_permille"]
                    > per_pressure[pressure]["score_permille"]):
                per_pressure[pressure] = cand
    candidates = [c for p in parts for c in p["candidates"]]
    return {
        "variants_evaluated": GRID_VARIANTS,
        "grid_sizes": GRID_SIZES,
        "inverted_count": sum(p["inverted"] for p in parts),
        "collapsed_count": GRID_VARIANTS - sum(p["inverted"] for p in parts),
        "best": best,
        "per_pressure": [per_pressure[p] for p in PRESSURE_BAR],
        "candidates": candidates,
    }


def _sweep_chunk(bounds):
    import numpy as np
    start, stop = bounds
    geom = _geometry_rows()[start:stop]
    fluid = _fluid_rows()
    surf = _surface_rows()
    g = np.array(geom, dtype=np.int32)          # stages alpha pattern gap inv0 gapf
    f = np.array(fluid, dtype=np.int32)         # pressure density viscosity
    s = np.array(surf, dtype=np.int32)          # honeycomb membrane micro
    stages, alpha, pattern, gap = g[:, 0], g[:, 1], g[:, 2], g[:, 3]
    pressure, density, visc = f[:, 0], f[:, 1], f[:, 2]
    honey, memb, micro = s[:, 0], s[:, 1], s[:, 2]

    # Pair terms, shape (G, F).  All integer arithmetic.
    inv_pair = (g[:, 4][:, None] + np.minimum(80, pressure // 4)[None, :]
                - (visc // 4)[None, :])
    leak = (gap[:, None] ** 3) // (visc[None, :] * 50)
    barrier_pair = (180 + stages[:, None] * 85
                    + np.minimum(180, pressure // 2)[None, :])
    entrain_pair = (420 + stages[:, None] * 45
                    + np.minimum(220, pressure * 2 // 3)[None, :]
                    + ((density - 700) // 5)[None, :]
                    - (np.abs(alpha - 16) * 18)[:, None]
                    - (np.abs(gap - 200) // 2)[:, None])
    stability_pair = (520 + np.minimum(150, visc)[None, :]
                      + (g[:, 5] // 5)[:, None]
                      - (pressure * 55 // 100)[None, :]
                      - (np.maximum(0, alpha - 20) * 12)[:, None]
                      - (stages * 8)[:, None])
    visc_opt = np.maximum(0, 120 - np.abs(visc - 55))
    pressure_shear = np.minimum(90, pressure // 5)
    complexity_pair = stages[:, None] * 12 + (visc // 3)[None, :]
    l0 = np.choose(pattern, np.array([0, 55, 70], dtype=np.int32))

    # Surface terms, shape (S,).
    inv_surf = honey // 10 + memb // 20 - micro // 25
    barrier_surf = micro * 35 // 100 + memb * 25 // 100
    entrain_surf = honey // 15 - memb // 20
    stability_surf = honey * 28 // 100 + memb * 18 // 100
    shear_surf = honey // 12
    complexity_surf = honey // 18 + memb // 22 + micro // 25

    best = None
    per_pressure = {}
    candidates = []
    inverted = 0
    weights = [(300, 250, 200, 200), (600, 100, 100, 100),
               (100, 600, 100, 100), (100, 100, 600, 100),
               (100, 100, 100, 600), (400, 400, 50, 50),
               (50, 50, 400, 400), (250, 250, 250, 250)]
    cand_best = [None] * len(weights)

    # Iterate geometry rows; each block is (F, S) int32.
    for gi in range(len(geom)):
        inversion = inv_pair[gi][:, None] + inv_surf[None, :]
        inverted += int(np.count_nonzero(inversion > 0))
        cushion = np.where(inversion <= 0,
                           np.maximum(0, 40 + inversion // 10),
                           180 + 620 * np.maximum(inversion, 0)
                           // (np.maximum(inversion, 0) + 260))
        shear = np.clip(cushion * 78 // 100 + visc_opt[:, None]
                        + shear_surf[None, :] - pressure_shear[:, None],
                        0, 1000)
        barrier = barrier_pair[gi][:, None] + barrier_surf[None, :]
        sealing = 1000 * barrier // (barrier + leak[gi][:, None] // 10 + 1)
        entrainment = np.clip(entrain_pair[gi][:, None]
                              + entrain_surf[None, :], 0, 1000)
        stability = np.clip(stability_pair[gi][:, None]
                            + stability_surf[None, :], 0, 1000)
        inv_score = np.clip(500 + inversion, 0, 1000)
        score = ((sealing * 300 + shear * 250 + entrainment * 200
                  + stability * 200 + inv_score * 100) // 1050
                 - (complexity_pair[gi][:, None]
                    + complexity_surf[None, :]) // 4
                 - int(l0[gi]) // 2)
        flat = int(np.argmax(score))
        fi, si = divmod(flat, len(surf))
        cand = _decode(geom[gi], fluid[fi], surf[si])
        if best is None or cand["score_permille"] > best["score_permille"]:
            best = cand
        # Best per pressure: fluid rows are pressure-major, 72 per pressure.
        block = score.reshape(len(PRESSURE_BAR), -1)
        for pi, pressure_value in enumerate(PRESSURE_BAR):
            local = int(np.argmax(block[pi]))
            fi2 = pi * (len(fluid) // len(PRESSURE_BAR)) + local // len(surf)
            si2 = local % len(surf)
            cand2 = _decode(geom[gi], fluid[fi2], surf[si2])
            old = per_pressure.get(pressure_value)
            if old is None or cand2["score_permille"] > old["score_permille"]:
                per_pressure[pressure_value] = cand2
        for wi, (w1, w2, w3, w4) in enumerate(weights):
            scalar = sealing * w1 + shear * w2 + entrainment * w3 \
                + stability * w4
            flat_w = int(np.argmax(scalar))
            fi3, si3 = divmod(flat_w, len(surf))
            cand3 = _decode(geom[gi], fluid[fi3], surf[si3])
            key = (cand3["sealing_permille"] * w1
                   + cand3["shear_reduction_permille"] * w2
                   + cand3["entrainment_permille"] * w3
                   + cand3["stability_permille"] * w4)
            if cand_best[wi] is None or key > cand_best[wi][0]:
                cand_best[wi] = (key, cand3)
    candidates = [c for _, c in cand_best if c is not None]
    return {"best": best, "per_pressure": per_pressure,
            "candidates": candidates, "inverted": inverted}


def _decode(geom_row, fluid_row, surf_row):
    stages, alpha, pattern, gap = geom_row[:4]
    pressure, density, visc = fluid_row
    honey, memb, micro = surf_row
    return evaluate(stages, alpha, pattern, gap, pressure, density, visc,
                    honey, memb, micro)


def pareto_frontier(candidates):
    """Nondominated candidates on sealing, shear, entrainment, stability."""
    unique = {}
    for cand in candidates:
        key = (cand["stages"], cand["alpha_deg"], cand["pattern"],
               cand["gap_um"], cand["pressure_bar"], cand["density_kg_m3"],
               cand["viscosity_cst"], cand["honeycomb_permille"],
               cand["membrane_permille"], cand["microchannel_permille"])
        unique[key] = cand
    rows = list(unique.values())
    front = []
    for cand in rows:
        dominated = False
        for other in rows:
            if other is cand:
                continue
            keys = ("sealing_permille", "shear_reduction_permille",
                    "entrainment_permille", "stability_permille")
            if (all(other[k] >= cand[k] for k in keys)
                    and any(other[k] > cand[k] for k in keys)):
                dominated = True
                break
        if not dominated:
            front.append(cand)
    return sorted(front, key=lambda r: -r["score_permille"])


def sensitivity(best):
    """One-factor score range around the best variant, declared grid."""
    base = [best["stages"], best["alpha_deg"], best["pattern"],
            best["gap_um"], best["pressure_bar"], best["density_kg_m3"],
            best["viscosity_cst"], best["honeycomb_permille"],
            best["membrane_permille"], best["microchannel_permille"]]
    axes = [("stages", STAGES), ("alpha_deg", ALPHA_DEG),
            ("pattern", PATTERNS), ("gap_um", GAP_UM),
            ("pressure_bar", PRESSURE_BAR), ("density_kg_m3", DENSITY),
            ("viscosity_cst", VISCOSITY_CST), ("honeycomb_permille", HONEYCOMB),
            ("membrane_permille", MEMBRANE),
            ("microchannel_permille", MICROCHANNEL)]
    out = []
    for index, (name, values) in enumerate(axes):
        scores = []
        for value in values:
            trial = list(base)
            trial[index] = value
            scores.append(evaluate(*trial)["score_permille"])
        out.append({"parameter": name, "min_score": min(scores),
                    "max_score": max(scores),
                    "range": max(scores) - min(scores)})
    return sorted(out, key=lambda r: -r["range"])


def failure_boundary():
    """Minimum alpha that still inverts, by stages and gap, reference fluid.

    Reference: 100 bar, 850 kg/m3, 55 cSt, honeycomb 600, membrane 500,
    microchannel 500.  None means no alpha in 2..30 degrees inverts:
    classic Coanda adhesion wins across the whole declared angle range.
    """
    rows = []
    for stages in STAGES:
        row = {"stages": stages}
        for gap in (20, 50, 100, 200, 350, 500):
            found = None
            for alpha in ALPHA_DEG:
                if evaluate(stages, alpha, 0, gap, 100, 850, 55,
                            600, 500, 500)["inverted"]:
                    found = alpha
                    break
            row[f"gap_{gap}um_min_alpha_deg"] = found
        rows.append(row)
    return rows


def refinement_sweep(best):
    """Fine deterministic refinement around the best variant.

    Alpha is refined through the nearest declared degree steps plus
    radius and asymmetry, which the main grid holds at declared values.
    Every refined variant is evaluated with the same integer model.
    """
    count = 0
    winner = best
    for alpha in range(max(2, best["alpha_deg"] - 3),
                       min(30, best["alpha_deg"] + 3) + 1):
        for gap in range(max(20, best["gap_um"] - 50),
                         min(500, best["gap_um"] + 50) + 1, 5):
            for radius in range(25, 101, 5):
                for asymmetry in range(0, 201, 10):
                    cand = evaluate(
                        best["stages"], alpha, best["pattern"], gap,
                        best["pressure_bar"], best["density_kg_m3"],
                        best["viscosity_cst"], best["honeycomb_permille"],
                        best["membrane_permille"],
                        best["microchannel_permille"],
                        radius_mm=radius, asymmetry_permille=asymmetry)
                    count += 1
                    if cand["score_permille"] > winner["score_permille"]:
                        winner = cand
    return {"variants_evaluated": count, "best": winner}


def scaled_sweep():
    """Printed reproduction: same formulas, small declared grid."""
    count = 0
    winner = None
    for stages, alpha, gap, pressure in itertools.product(
            STAGES, (4, 8, 12, 16, 20, 24, 28), (50, 100, 200, 350),
            (5, 50, 100, 200, 350)):
        cand = evaluate(stages, alpha, 1, gap, pressure, 850, 55,
                        600, 500, 500)
        count += 1
        if winner is None or cand["score_permille"] > winner["score_permille"]:
            winner = cand
    return count, winner


def all_tests():
    tests = []
    ref = evaluate(3, 16, 1, 200, 100, 850, 55, 600, 500, 500)
    tests.append(("reference variant inverts", ref["inverted"]))
    tests.append(("classic adhesion at 1 stage, 2 deg, 20 um",
                  not evaluate(1, 2, 0, 20, 5, 700, 180,
                               0, 0, 1000)["inverted"]))
    tests.append(("section continuity A(z) > 0 on grid corners",
                  evaluate(5, 30, 1, 500, 350, 1100, 5,
                           1000, 1000, 0)["area_min_permille"] > 0))
    tests.append(("cushion grows with inversion",
                  evaluate(5, 24, 1, 200, 100, 850, 55, 600, 500, 500)
                  ["cushion_um"] > ref["cushion_um"]))
    tests.append(("sealing falls as gap opens",
                  evaluate(3, 16, 1, 500, 100, 850, 55, 600, 500, 500)
                  ["sealing_permille"] < ref["sealing_permille"]))
    tests.append(("sealing rises with microchannels",
                  evaluate(3, 16, 1, 200, 100, 850, 55, 600, 500, 1000)
                  ["sealing_permille"] > evaluate(
                      3, 16, 1, 200, 100, 850, 55, 600, 500, 0)
                  ["sealing_permille"]))
    tests.append(("L=0 residual zero for equal pattern, no asymmetry",
                  evaluate(3, 16, 0, 200, 100, 850, 55, 600, 500, 500)
                  ["l0_residual_permille"] == 0))
    tests.append(("asymmetry breaks L=0",
                  evaluate(3, 16, 0, 200, 100, 850, 55, 600, 500, 500,
                           asymmetry_permille=100)["l0_residual_permille"]
                  == 100))
    tests.append(("stage angles ascending pattern ordered",
                  list(stage_angles(16, 5, 1))
                  == sorted(stage_angles(16, 5, 1))))
    tests.append(("grid variant count arithmetic",
                  GRID_VARIANTS == 5 * 29 * 3 * 20 * 28 * 6 * 12 * 6 * 5 * 5))
    count, winner = scaled_sweep()
    tests.append(("scaled sweep count", count == 5 * 7 * 4 * 5))
    tests.append(("scaled sweep winner inverts", winner["inverted"]))
    tests.append(("determinism identical repeat",
                  evaluate(4, 18, 1, 175, 250, 900, 40, 800, 750, 500)
                  == evaluate(4, 18, 1, 175, 250, 900, 40, 800, 750, 500)))
    tests.append(("stability falls at extreme pressure",
                  evaluate(3, 16, 1, 200, 350, 850, 55, 600, 500, 500)
                  ["stability_permille"] < ref["stability_permille"]))
    tests.append(("entrainment peaks near declared optimum angle",
                  ref["entrainment_permille"] > evaluate(
                      3, 30, 1, 200, 100, 850, 55, 600, 500, 500)
                  ["entrainment_permille"]))
    tests.append(("failure boundary monotone in stages",
                  all((failure_boundary()[i]["gap_200um_min_alpha_deg"] or 99)
                      >= (failure_boundary()[i + 1]
                          ["gap_200um_min_alpha_deg"] or 99)
                      for i in range(4))))
    return tests


if __name__ == "__main__":
    count, winner = scaled_sweep()
    print(f"scaled sweep variants: {count}")
    print("scaled winner:", json.dumps(winner, sort_keys=True))
    results = all_tests()
    print(f"inverse Coanda tests: {sum(p for _, p in results)}/{len(results)}")

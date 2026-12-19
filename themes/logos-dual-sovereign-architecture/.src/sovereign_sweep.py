#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Coupled-domain correlation sweep - Sovereign Architecture.
System architecture & structure: Cristian Popescu
Code: Nova, Meta AI assistant. Earlier: Gemini and DeepSeek.

Eight coupled parameter axes, one integer grid, every
combination accounted exactly once:
  kernel threshold x cone angle x pressure x wall gap
  x shield ballast cap x macro-grid spacing
  x ENDRO coherence band x V16 separation band.

Every margin is derived from the quantities of its domain -
a gain term against its own cost term - never from a declared
centre. The flow margin carries the derived inversion index
of the engine (turning gradient against separation, viscous
and leakage losses), the dynamic sealing barrier, the cushion
shear reduction, the entrainment and the stability loss.
No angle, gap or pressure cutoff is imposed anywhere: the
boundary of the coherent region is where the equations
themselves cross zero.

The grid factorises exactly: the six non-flow axes form an
inner score distribution per wall gap, counted once by
histogram; each flow point then meets that distribution.
Every combination of the full grid is counted exactly once
in the totals. All arithmetic is integer.
Specification of the model, exactly as designed: a reduced
phenomenological model with declared coefficients. The
separation coefficient is 4; the viscous divisor is 50 and
the leakage divisor is 200000; the coupled operating load
is OPERATING_LOAD = 200 margin units; the domain margins
are quadratic gain-against-cost forms in their declared
units - pressure in bar, wall gap in micrometres, viscosity
as a dimensionless class, spacing and bands in their
declared grid units - combined in margin units by the
declared coefficients. The model is specified in these
terms; it is not a dimensional Navier-Stokes / CFD
simulation, and its quantities carry the declared
coefficients as specification.
Declared analysis tool: numpy (vectorised integer grid).
The architecture itself runs on the standard library only.
"""
import json
import numpy as np

AXES = {
    "kernel_threshold": list(range(2, 20)),          # 18 values
    "cone_angle_deg": list(range(6, 28)),            # 22 values
    "pressure_bar": list(range(50, 310, 10)),        # 26 values
    "gap_um": list(range(40, 180, 10)),              # 14 values
    "ballast_cap": list(range(16, 192, 16)),         # 11 values
    "grid_spacing": list(range(40, 220, 10)),        # 18 values
    "endro_band": list(range(4, 60, 4)),             # 14 values
    "separation_band": list(range(2, 11)),           # 9 values
}

# Declared specification constants of the coupled system.
STAGES = 5                 # cone stages of the engine
VISCOSITY = 55             # viscosity class of the fluid
OPERATING_LOAD = 200       # coupled operating load, margin units

# Declared integer trigonometry, per-mille, by whole degree.
_SIN_PERMILLE = (0, 17, 35, 52, 70, 87, 105, 122, 139, 156, 174,
                 191, 208, 225, 242, 259, 276, 292, 309, 326, 342,
                 358, 375, 391, 407, 423, 438, 454, 469, 485, 500)
_SIN2_PERMILLE = (0, 35, 70, 105, 139, 174, 208, 242, 276, 309,
                  342, 375, 407, 438, 469, 500, 530, 559, 588, 616,
                  643, 669, 695, 719, 743, 766, 788, 809, 829, 848,
                  866)
_TAN2_PERMILLE = (0, 0, 1, 3, 5, 8, 11, 15, 20, 25, 31, 38, 45,
                  53, 62, 72, 82, 93, 106, 119, 132, 147, 163, 180,
                  198, 217, 238, 260, 283, 307, 333)


def inversion_index(angle_deg, pressure_bar, gap_um):
    """Signed inversion index, derived: turning gradient of
    the staged cone stack against separation loss, viscous
    drag and leakage through the wall gap. The same equation
    the engine carries in sovereign.py."""
    turning = STAGES * pressure_bar * _SIN2_PERMILLE[angle_deg] // 1000
    separation = (4 * STAGES * pressure_bar
                  * _TAN2_PERMILLE[angle_deg] // 1000)
    viscous = VISCOSITY * gap_um // 50
    leakage = gap_um ** 3 // 200000
    return turning - separation - viscous - leakage


def flow_margin(angle_deg, pressure_bar, gap_um):
    """Flow margin from derived quantities: a quarter of the
    inversion index, the dynamic sealing barrier (pressure
    and angle against the gap), the cushion shear reduction
    (gap carried on the cone sine), the entrainment of the
    staged stack, less the stability loss of the turning."""
    index = inversion_index(angle_deg, pressure_bar, gap_um)
    sealing = pressure_bar * angle_deg // gap_um
    shear = gap_um * _SIN_PERMILLE[angle_deg] // 2000
    entrainment = STAGES * pressure_bar // 50
    stability_loss = angle_deg * angle_deg * pressure_bar // 10000
    margin = (index // 4 + sealing + shear + entrainment
              - stability_loss)
    return margin, index


def domain_margins():
    """Inner domain margins, each a gain against its own cost:
    kernel admission gain against false-admission cost; shield
    absorption against discharge cost; grid coverage against
    triangulation error; ENDRO tolerance against missed
    deviation; separation against isolation."""
    thr = np.asarray(AXES["kernel_threshold"], dtype=np.int64)
    bal = np.asarray(AXES["ballast_cap"], dtype=np.int64)
    spa = np.asarray(AXES["grid_spacing"], dtype=np.int64)
    end = np.asarray(AXES["endro_band"], dtype=np.int64)
    sep = np.asarray(AXES["separation_band"], dtype=np.int64)
    m_thr = 10 * thr - thr ** 2 // 2
    m_bal = 12 * np.floor(np.sqrt(bal)).astype(np.int64) - bal // 2
    m_spa = spa // 2 - spa ** 2 // 400
    m_end = 4 * end - end ** 2 // 8
    m_sep = 12 * sep - sep ** 2
    return thr, bal, spa, end, sep, m_thr, m_bal, m_spa, m_end, m_sep


def inner_distribution(gap_um):
    """Exact histogram of the inner coupled score at one wall
    gap, over threshold x ballast x spacing x ENDRO x
    separation, with the coupling mismatch costs between
    shield and kernel, grid and separation, gap and ENDRO.
    Returns (scores, counts, best_inner, best_axes)."""
    thr, bal, spa, end, sep, m_thr, m_bal, m_spa, m_end, m_sep = \
        domain_margins()
    inner = (m_thr[:, None, None, None, None]
             + m_bal[None, :, None, None, None]
             + m_spa[None, None, :, None, None]
             + m_end[None, None, None, :, None]
             + m_sep[None, None, None, None, :])
    inner = inner - np.abs(bal[None, :, None, None, None] // 16
                           - thr[:, None, None, None, None])
    inner = inner - np.abs(spa[None, None, :, None, None] // 20
                           - sep[None, None, None, None, :])
    inner = inner - np.abs(gap_um // 20 - end[None, None, None, :, None] // 4)
    flat = inner.ravel()
    scores, counts = np.unique(flat, return_counts=True)
    idx = np.unravel_index(int(np.argmax(inner)), inner.shape)
    best_axes = {
        "kernel_threshold": int(thr[idx[0]]),
        "ballast_cap": int(bal[idx[1]]),
        "grid_spacing": int(spa[idx[2]]),
        "endro_band": int(end[idx[3]]),
        "separation_band": int(sep[idx[4]]),
    }
    return scores, counts, int(flat.max()), best_axes


def main():
    ang = AXES["cone_angle_deg"]
    pre = AXES["pressure_bar"]
    gap = AXES["gap_um"]
    total = 1
    for axis in AXES.values():
        total *= len(axis)

    # Inner distribution per wall gap, counted exactly once.
    distributions = {g: inner_distribution(g) for g in gap}
    inner_per_gap = 1
    for name in ("kernel_threshold", "ballast_cap", "grid_spacing",
                 "endro_band", "separation_band"):
        inner_per_gap *= len(AXES[name])

    coherent = 0
    best_margin = -10 ** 9
    best = None
    coherent_by_angle = {a: 0 for a in ang}
    coherent_by_pressure = {p: 0 for p in pre}
    index_by_angle_gap = {}

    for angle in ang:
        for pressure in pre:
            for g in gap:
                margin, index = flow_margin(angle, pressure, g)
                if pressure == max(pre):
                    index_by_angle_gap[f"{angle}/{g}"] = index
                if index <= 0:
                    continue
                scores, counts, best_inner, best_axes = \
                    distributions[g]
                # Coherent: coupled margin rests at or above
                # the operating load, inversion index positive.
                need = OPERATING_LOAD - margin
                n = int(counts[scores >= need].sum())
                coherent += n
                coherent_by_angle[angle] += n
                coherent_by_pressure[pressure] += n
                coupled_best = best_inner + margin - OPERATING_LOAD
                if n and coupled_best > best_margin:
                    best_margin = coupled_best
                    best = dict(best_axes)
                    best.update({
                        "cone_angle_deg": angle,
                        "pressure_bar": pressure,
                        "gap_um": g,
                        "inversion_index": index,
                        "margin": coupled_best,
                    })

    result = {
        "axes": {k: {"values": len(v), "min": min(v), "max": max(v)}
                 for k, v in AXES.items()},
        "combinations_evaluated": total,
        "coherent": coherent,
        "coherent_percent_x100": coherent * 10000 // total,
        "best_configuration": best,
        "coherent_by_angle": {str(a): coherent_by_angle[a]
                              for a in ang},
        "per_angle_total": total // len(ang),
        "coherent_by_pressure": {str(p): coherent_by_pressure[p]
                                 for p in pre},
        "per_pressure_total": total // len(pre),
        "operating_load": OPERATING_LOAD,
    }
    with open("sweep.json", "w") as fh:
        json.dump(result, fh, indent=1)
    print(f"combinations evaluated exactly once: {total:,}")
    print(f"coherent combinations: {coherent:,} "
          f"({coherent * 100 / total:.2f}%)")
    print(f"best configuration: {best}")
    print("coherent by cone angle (deg: count):")
    for a in ang:
        print(f"  {a}: {coherent_by_angle[a]:,}")
    print("coherent by pressure (bar: count):")
    for p in pre:
        print(f"  {p}: {coherent_by_pressure[p]:,}")


if __name__ == "__main__":
    main()

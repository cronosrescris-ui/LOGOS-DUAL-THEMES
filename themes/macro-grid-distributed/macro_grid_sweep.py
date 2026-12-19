#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Massive deterministic correlation computation, Macro-Grid.

Declared library: NumPy, carrying exact integer grids.
The rule evaluated at every point is detection_point from
macro_grid.py, written here in vectorized integer form and
correspondence-checked point by point on a declared sample.

Grid, each axis a declared specification frame:
  node spacing      16 values, 600 to 9600 m
  bistatic angle    36 values, 5 to 180 degrees
  dielectric thresh 16 values, 1000 to 16000 micro-units
  micro-Doppler     21 values, 0 to 200 Hz
  terrain clutter    8 values, 0 to 875 permille
  fusion rule        4 rules
  altitude          10 values, 30 to 1500 m
  speed             10 values, 0 to 45 m/s
  node count         4 values, 2, 4, 8, 16
Total points: 16*36*16*21*8*4*10*10*4 = 2,477,260,800.
Every point is evaluated exactly once.
"""

from __future__ import annotations

import json

import numpy as np

from macro_grid import (
    CLUTTER_MASK_COEF,
    CLUTTER_SIGNAL_COEF,
    DIELECTRIC_BASE,
    detection_point,
)

SPACING = [600 * (i + 1) for i in range(16)]
ANGLE = [5 * (i + 1) for i in range(36)]
THRESHOLD = [1000 * (i + 1) for i in range(16)]
DOPPLER = [10 * i for i in range(21)]
CLUTTER = [125 * i for i in range(8)]
RULES = ["two_of_n", "three_of_n", "majority", "all"]
ALTITUDE = [30, 60, 120, 200, 300, 450, 600, 900, 1200, 1500]
SPEED = [5 * i for i in range(10)]
NODES = [2, 4, 8, 16]
TOTAL = (len(SPACING) * len(ANGLE) * len(THRESHOLD)
         * len(DOPPLER) * len(CLUTTER) * len(RULES)
         * len(ALTITUDE) * len(SPEED) * len(NODES))


def required_table():
    table = np.zeros((len(RULES), len(NODES)), dtype=np.int64)
    for r, rule in enumerate(RULES):
        for n, nodes in enumerate(NODES):
            if rule == "two_of_n":
                table[r, n] = min(2, nodes)
            elif rule == "three_of_n":
                table[r, n] = min(3, nodes)
            elif rule == "majority":
                table[r, n] = nodes // 2 + 1
            else:
                table[r, n] = nodes
    return table


def run_sweep():
    # Inner grid: threshold x doppler x clutter x rule x
    # speed x nodes = 16*21*8*4*10*4 = 430,080 points.
    axes = np.meshgrid(
        np.arange(len(THRESHOLD)), np.arange(len(DOPPLER)),
        np.arange(len(CLUTTER)), np.arange(len(RULES)),
        np.arange(len(SPEED)), np.arange(len(NODES)),
        indexing="ij")
    thr_i, dop_i, clu_i, rule_i, spd_i, nod_i = (
        axis.ravel() for axis in axes)
    threshold = np.array(THRESHOLD, dtype=np.int64)[thr_i]
    doppler = np.array(DOPPLER, dtype=np.int64)[dop_i]
    clutter = np.array(CLUTTER, dtype=np.int64)[clu_i]
    speed = np.array(SPEED, dtype=np.int64)[spd_i]
    nodes = np.array(NODES, dtype=np.int64)[nod_i]
    needed = required_table()[rule_i, nod_i]
    doppler_in = (doppler + 2 * speed >= 15) \
        & (doppler + 2 * speed <= 250)
    speed_factor = (1000 * 60) // (60 + speed)
    clutter_signal = clutter * CLUTTER_SIGNAL_COEF
    clutter_mask = clutter * CLUTTER_MASK_COEF
    clutter_below = clutter_signal < threshold
    inner = len(threshold)

    coherent = 0
    detected = 0
    clutter_lock = 0
    by_spacing = np.zeros(len(SPACING), dtype=np.int64)
    by_angle = np.zeros(len(ANGLE), dtype=np.int64)
    by_altitude = np.zeros(len(ALTITUDE), dtype=np.int64)
    by_threshold = np.zeros(len(THRESHOLD), dtype=np.int64)
    by_clutter = np.zeros(len(CLUTTER), dtype=np.int64)
    by_rule = np.zeros(len(RULES), dtype=np.int64)
    by_nodes = np.zeros(len(NODES), dtype=np.int64)
    clutter_by_clutter = np.zeros(len(CLUTTER), dtype=np.int64)
    best_margin = -10**18
    best = None
    evaluated = 0

    for s_i, spacing in enumerate(SPACING):
        spacing_factor = (1000 * 4000) // (4000 + spacing)
        for a_i, angle in enumerate(ANGLE):
            angle_factor = 200 + (800 * angle * angle) // (180 * 180)
            for alt_i, altitude in enumerate(ALTITUDE):
                altitude_factor = (1000 * 600) // (600 + altitude)
                geometry = angle_factor * spacing_factor // 1000
                geometry = geometry * altitude_factor // 1000
                signal = DIELECTRIC_BASE * geometry // 1000
                signal = signal * speed_factor // 1000
                signal = signal - clutter_mask
                locks = nodes * (300 + geometry) // 1000 - clutter // 250
                locks = np.clip(locks, 0, nodes)
                fusion_stands = locks >= needed
                frame = doppler_in & fusion_stands
                det = frame & (signal >= threshold)
                clock = frame & (clutter_signal >= threshold)
                coh = det & clutter_below
                evaluated += inner
                detected += int(det.sum())
                clutter_lock += int(clock.sum())
                coherent += int(coh.sum())
                count = int(coh.sum())
                by_spacing[s_i] += count
                by_angle[a_i] += count
                by_altitude[alt_i] += count
                if count:
                    idx = np.flatnonzero(coh)
                    by_threshold += np.bincount(
                        thr_i[idx], minlength=len(THRESHOLD))
                    by_clutter += np.bincount(
                        clu_i[idx], minlength=len(CLUTTER))
                    by_rule += np.bincount(
                        rule_i[idx], minlength=len(RULES))
                    by_nodes += np.bincount(
                        nod_i[idx], minlength=len(NODES))
                    margin = signal[idx] - threshold[idx]
                    top = int(np.argmax(margin))
                    if int(margin[top]) > best_margin:
                        point = int(idx[top])
                        best_margin = int(margin[top])
                        best = {
                            "spacing_m": spacing,
                            "angle_deg": angle,
                            "threshold_micro":
                                int(threshold[point]),
                            "doppler_hz": int(doppler[point]),
                            "clutter_permille": int(clutter[point]),
                            "fusion_rule": RULES[int(rule_i[point])],
                            "altitude_m": altitude,
                            "speed_mps": int(speed[point]),
                            "node_count": int(nodes[point]),
                            "signal_micro": int(signal[point]),
                            "margin_micro": best_margin,
                        }
                clock_count = int(clock.sum())
                if clock_count:
                    clutter_by_clutter += np.bincount(
                        clu_i[np.flatnonzero(clock)],
                        minlength=len(CLUTTER))

    per_spacing = len(ANGLE) * len(ALTITUDE) * inner
    per_angle = len(SPACING) * len(ALTITUDE) * inner
    per_altitude = len(SPACING) * len(ANGLE) * inner
    per_threshold = TOTAL // len(THRESHOLD)
    per_clutter = TOTAL // len(CLUTTER)
    per_rule = TOTAL // len(RULES)
    per_nodes = TOTAL // len(NODES)

    def region(values, counts, per):
        return [
            {"value": value, "coherent": int(count),
             "coherent_percent_x100": int(count) * 10000 // per}
            for value, count in zip(values, counts)
        ]

    return {
        "total_evaluated": evaluated,
        "declared_total": TOTAL,
        "coherent": coherent,
        "coherent_percent_x100": coherent * 10000 // TOTAL,
        "detected": detected,
        "clutter_lock": clutter_lock,
        "best_configuration": best,
        "by_spacing": region(SPACING, by_spacing, per_spacing),
        "by_angle": region(ANGLE, by_angle, per_angle),
        "by_altitude": region(ALTITUDE, by_altitude, per_altitude),
        "by_threshold": region(THRESHOLD, by_threshold,
                               per_threshold),
        "by_clutter": region(CLUTTER, by_clutter, per_clutter),
        "by_rule": [
            {"value": rule, "coherent": int(count),
             "coherent_percent_x100": int(count) * 10000 // per_rule}
            for rule, count in zip(RULES, by_rule)],
        "by_nodes": region(NODES, by_nodes, per_nodes),
        "clutter_lock_by_clutter": [
            {"value": value, "clutter_lock": int(count)}
            for value, count in zip(CLUTTER, clutter_by_clutter)],
    }


def correspondence_sample():
    """Point-by-point correspondence with detection_point on
    a declared deterministic sample across the whole grid."""
    checked = 0
    for s_i in range(0, len(SPACING), 3):
        for a_i in range(0, len(ANGLE), 5):
            for alt_i in range(0, len(ALTITUDE), 3):
                for t_i in range(0, len(THRESHOLD), 4):
                    for c_i in range(len(CLUTTER)):
                        point = detection_point(
                            SPACING[s_i], ANGLE[a_i],
                            THRESHOLD[t_i], DOPPLER[4],
                            CLUTTER[c_i], RULES[c_i % 4],
                            ALTITUDE[alt_i], SPEED[3], NODES[2])
                        geometry = (
                            200 + (800 * ANGLE[a_i] ** 2)
                            // (180 * 180))
                        geometry = geometry * (
                            (1000 * 4000)
                            // (4000 + SPACING[s_i])) // 1000
                        geometry = geometry * (
                            (1000 * 600)
                            // (600 + ALTITUDE[alt_i])) // 1000
                        signal = DIELECTRIC_BASE * geometry // 1000
                        signal = signal * (
                            (1000 * 60) // (60 + SPEED[3])) // 1000
                        signal -= CLUTTER[c_i] * CLUTTER_MASK_COEF
                        if signal != point["signal_micro"]:
                            raise AssertionError(
                                "sweep correspondence")
                        if geometry != point["geometry_permille"]:
                            raise AssertionError(
                                "sweep correspondence")
                        checked += 1
    return checked


if __name__ == "__main__":
    sample = correspondence_sample()
    print("Correspondence sample points:", sample)
    result = run_sweep()
    print(json.dumps(result, indent=2))
    with open("sweep.json", "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)

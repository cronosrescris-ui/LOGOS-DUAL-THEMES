#!/usr/bin/env python3
"""Falsification checks for the present Macro-Grid package.

Run: python3 test_macro_grid.py
These checks stand beside macro_grid.py in the same package and
prove the correlation corrections in place.  Only checks that
execute are counted.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macro_grid as mg  # noqa: E402

RESULTS = []


def check(name, fn):
    try:
        ok = bool(fn())
        detail = "" if ok else "returned false"
    except Exception as exc:  # noqa: BLE001
        ok, detail = False, "%s: %s" % (type(exc).__name__, exc)
    RESULTS.append((name, ok))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name,
                       (" " + detail) if detail else ""))


def _seal_comparisons_constant_time():
    # Every seal comparison in the theme code stands in
    # constant time; no equality comparison on a seal remains.
    import inspect
    import re
    source = inspect.getsource(mg)
    if source.count("hmac.compare_digest") < 7:
        return False
    return not re.search(
        r"(seal|proof|head)\s*(==|!=)|(==|!=)\s*\w*(seal|proof)",
        source.replace('len(seal_bytes(b"macro")) == 64', "")
              .replace("len(AnchorLedger(1).head) =="
                       " len(seal_bytes(b\"macro\"))", ""))


def raises(fn):
    try:
        fn()
    except Exception:  # noqa: BLE001
        return True
    return False


check("conformance_suite_160",
      lambda: len(mg.run_conformance_checks()) == 160)
check("seal_full_sha256",
      lambda: len(mg.seal_bytes(b"x")) == 64
      and not mg.hmac.compare_digest(
          mg.seal_bytes(b"x"), mg.legacy_seal_bytes(b"x"))
      and len(mg.AnchorLedger(1).head) == 64
      and mg.AnchorLedger(1).head == "0" * 64
      and _seal_comparisons_constant_time())
check("crc32_standard",
      lambda: mg.transport_frame("mesh_ism", b"123456789")
      ["crc32_frame"] == 0xCBF43926)
check("reporting_centre_not_target",
      lambda: mg.MacroGridTriangulationEngine().compute_macro_position(
          [{"status": "COMPOSITE_DRONE_DETECTED", "node_id": "A",
            "lat_fixed": 45 * mg.ONE, "lon_fixed": 25 * mg.ONE},
           {"status": "COMPOSITE_DRONE_DETECTED", "node_id": "B",
            "lat_fixed": 47 * mg.ONE, "lon_fixed": 27 * mg.ONE}])
      ["status"] == "MACRO_REPORTING_CENTER_LOCKED")
check("radical_background_floor",
      lambda: (lambda bg: (bg.observe(10000000000000000),
                           bg.observe(10000000000000000),
                           bg.observe(10000000000000000
                                      + mg.MACRO_RADICAL_ZERO)
                           ["decision_residual_fixed"] == 0)[2])
      (mg.StaticBackgroundMatrix(2)))
check("cg1100_deformation_frame_refuses",
      lambda: raises(lambda: mg.CG1100Node("RELAY-RO-NORD").engine
                     .get_inverse_restoration(
                         mg.CG1100Node("RELAY-RO-NORD").engine
                         .get_forward_state(7) ^ 8, 7, 7)))
check("field_registry_refuses_outside_domain",
      lambda: not mg.LogosDualField().operator_registered(10)
      and mg.LogosDualField().operator_registered(33))
check("pcl_anomaly_needs_residual",
      lambda: mg.PCLMpnUFrame(12).dielectric_anomaly(0)["state"]
      == "CLEAN_BACKGROUND")
check("geometric_signature_whole_payload",
      lambda: mg.geometric_signature("a" * 200)
      != mg.geometric_signature("a" * 128))
check("sweep_grid_declared",
      lambda: __import__("macro_grid_sweep").TOTAL == 2477260800)

def _solver_frame():
    tx = (mg.parse_fixed("46.0"), mg.parse_fixed("23.0"))
    target = (mg.parse_fixed("46.2"), mg.parse_fixed("23.4"))
    tx_mm = mg.local_metric_projection(tx[0], tx[1],
                                       target[0], target[1])
    measurements = []
    for index, (lat, lon) in enumerate(
            [("46.5", "22.0"), ("45.5", "24.0"),
             ("44.9", "25.4"), ("47.0", "24.5")]):
        rx = (mg.parse_fixed(lat), mg.parse_fixed(lon))
        rx_mm = mg.local_metric_projection(tx[0], tx[1],
                                           rx[0], rx[1])
        measurements.append({
            "receiver_id": "RX%d" % index,
            "lat_fixed": rx[0], "lon_fixed": rx[1],
            "path_sum_mm": (
                mg._distance_mm(tx_mm[0], tx_mm[1], 0, 0)
                + mg._distance_mm(tx_mm[0], tx_mm[1],
                                  rx_mm[0], rx_mm[1]) + 250),
            "clock_group": "common",
        })
    return tx, target, measurements


def _gate_frame():
    tx, _target, measurements = _solver_frame()
    solution = mg.solve_bistatic_position(tx[0], tx[1],
                                          measurements)
    omega = mg.LogosDualFixed().process_industrial_workload(
        "MACRO-GRID|%s|%d|%d|%d" % (
            solution["status"], solution["target_lat_fixed"],
            solution["target_lon_fixed"], solution["rms_mm"]))
    pcl = mg.PCLMpnUFrame(4).dielectric_anomaly(
        mg.parse_fixed("0.042"))
    return solution, omega, pcl


check("bistatic_solver_in_theme_code",
      lambda: _gate_frame()[0]["status"]
      == "TARGET_POSITION_SOLVED")
check("bistatic_exact_frame_refused",
      lambda: (lambda frame: mg.solve_bistatic_position(
          frame[0][0], frame[0][1], frame[2][:3])["status"]
          == "INSUFFICIENT_REDUNDANCY")(_solver_frame()))
check("ellipse_intersection_branches",
      lambda: (lambda frame: len(mg.ellipse_intersection_frame(
          mg.bistatic_ellipse(
              frame[0][0], frame[0][1],
              frame[2][0]["lat_fixed"], frame[2][0]["lon_fixed"],
              (frame[2][0]["path_sum_mm"] - 250) * mg.ONE // 1000),
          mg.bistatic_ellipse(
              frame[0][0], frame[0][1],
              frame[2][1]["lat_fixed"], frame[2][1]["lon_fixed"],
              (frame[2][1]["path_sum_mm"] - 250) * mg.ONE // 1000))
          ["intersection_points"]) == 2)(_solver_frame()))
check("decision_gate_locks_and_each_voice_holds",
      lambda: (lambda frame: (
          mg.macro_grid_decision_gate(
              frame[0], frame[1], mg.CosmicGrainMPNU(34).verdict(),
              frame[2])["decision"] == "TARGET_LOCKED"
          and mg.macro_grid_decision_gate(
              frame[0], dict(frame[1], STATUS="LO_PENDING"),
              mg.CosmicGrainMPNU(34).verdict(), frame[2])
          ["decision"] == "TARGET_HELD"
          and mg.macro_grid_decision_gate(
              frame[0], frame[1], mg.CosmicGrainMPNU(34).verdict(),
              mg.PCLMpnUFrame(4).dielectric_anomaly(0))
          ["decision"] == "TARGET_HELD"))(_gate_frame()))
check("worked_example_decision_locked",
      lambda: any("Decision gate: TARGET_LOCKED" in line
                  for line in mg.run_worked_example())
      and all(line in mg.run_worked_example() for line in (
          "hydrogen: energy 72.0 kJ | isolation gap 2.4 ms",
          "ammonia: energy 11.16 kJ | isolation gap 30.0 ms",
          "jet_fuel: energy 25.8 kJ | isolation gap 10.0 ms")))
check("library_mention_declared",
      lambda: "NumPy is" in mg.__doc__
      and "never" in mg.__doc__.split("NumPy is")[1][:400])

executed = len(RESULTS)
passed = sum(1 for _, ok in RESULTS if ok)
print("SUMMARY executed=%d passed=%d failed=%d"
      % (executed, passed, executed - passed))
sys.exit(0 if passed == executed else 1)

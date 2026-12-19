#!/usr/bin/env python3
"""Boundary tests for the geometric principle engine."""
from engine import *

CHECKS = 0
def check(condition, label):
    global CHECKS
    CHECKS += 1
    if not condition:
        raise AssertionError(label)

def expect_error(fn, error_type, label):
    global CHECKS
    CHECKS += 1
    try:
        fn()
    except error_type:
        return
    raise AssertionError(label)

# Exact constants at 10^18 scale
check(PHI == 1618033988749894848, "PHI exact")
check(DELTA_ZERO == 3105620015141858, "DELTA_ZERO exact")
check(RADICAL_0 == 55728090000841209, "RADICAL_0 exact")
check(RADICAL_0 * RADICAL_0 <= DELTA_ZERO * ONE, "radical lower")
check((RADICAL_0 + 1) ** 2 > DELTA_ZERO * ONE, "radical upper")
check(SYM_BASE == 100 and ASYM_BASE == 121 and VAR_AXIS_BASE == 16,
      "regime bases")
check(PULSE == (4, 6, 8, 9), "pulse")
check(len(SCHEMATIC_INDEX) == 9, "nine motifs")
check(len(MODULE_REGISTRY) == 50, "fifty modules")

# Fixed point and named errors, distinct from physical values
check(mul_fix(ONE, ONE) == ONE, "mul identity")
check(div_fix(ONE, 2 * ONE) == ONE // 2, "div half")
expect_error(lambda: div_fix(ONE, 0), DivisionByZero, "div zero named")
expect_error(lambda: mul_fix(1.5, ONE), InvalidParameter, "float refused")
expect_error(lambda: funnel_form(-1), InvalidParameter, "funnel negative")
check(saturation_fix(0) == 0, "saturate zero")
check(0 < saturation_fix(ONE) < ONE, "saturate range")
check(saturation_fix(-ONE) == -saturation_fix(ONE), "saturate sign")

# Operators
check(op7_deviation(O7) == 0, "op7 on line")
check(op11_detect(O11) is False, "op11 boundary")
check(op11_detect(O11 + 1) is True, "op11 boundary plus one")
check(op12_symmetric(ONE) == ONE // 144, "op12 symmetric")
check(op12_asymmetric(ONE) == ONE // 1728, "op12 asymmetric")
check(rectangle_7_8(O7, O8)["base_ratio"] == ONE, "rectangle base")
check(capped_ballast(10 ** 6) == 64, "ballast cap")
check(capped_ballast(64) == 64 and capped_ballast(65) == 64, "cap edge")
expect_error(lambda: capped_ballast(-1), InvalidParameter, "ballast neg")
for step in range(12):
    check(hexagonal_respiration(step) ==
          hexagonal_respiration(step + 6), "hexagonal period")
corrected, changed = zombie_corrector(ONE, 0)
check(changed and corrected == DELTA_ZERO, "zombie correction")
check(zombie_corrector(DELTA_ZERO, 0) == (DELTA_ZERO, False),
      "zombie boundary")
check(roly_poly_coupling(ONE, 0) == ONE, "roly-poly upright")
check(roly_poly_coupling(ONE, ONE) == 0, "roly-poly full tilt")
check(roly_poly_coupling(ONE, -ONE) == 2 * ONE, "roly-poly tilt sign")
check(roly_poly_coupling(2 * ONE, ONE // 2) == 2 * ONE - ONE // 4,
      "roly-poly restoring magnitude")
gate = op13_convergence_gate({
    "origin_anchored": True, "symmetry_compensated": True,
    "gradient_present": True, "probe_coupled": True,
    "ledger_sealed": True, "ballast_within_cap": True})
check(gate["passed"] and gate["failed"] == [], "gate passes")
gate = op13_convergence_gate({
    "origin_anchored": False, "symmetry_compensated": True,
    "gradient_present": True, "probe_coupled": True,
    "ledger_sealed": False, "ballast_within_cap": True})
check(not gate["passed"] and
      gate["failed"] == ["origin_anchored", "ledger_sealed"],
      "gate names failures")
expect_error(lambda: op13_convergence_gate({}), InvalidParameter,
             "gate missing conditions")

# Mobile origin and regimes
origin = MobileOrigin(ONE, ONE // 2)
first = origin.O
moved = origin.recalibrate(2 * ONE, ONE // 4)
check(moved["previous"] == first, "origin transport")
check(len(origin.history) == 2, "origin history")
num, den = moved["scale_ratio_fraction"]
check(moved["invariant_cross_check"]
      and moved["origin"] * den == num * moved["previous"],
      "scale ratio exact fraction")
check("invariant_ratio" not in moved, "scale ratio named honestly")
check(MobileOrigin.internal_reference(ONE, ONE, 0) ==
      MobileOrigin.internal_reference(ONE, ONE, 0), "reference stable")
engine = LimitRegimeEngine()
check(engine.symmetry_coupling(ONE, ONE)["compensated"], "symmetry")
check(not engine.symmetry_coupling(ONE, ONE + 1)["compensated"],
      "symmetry plus one")
check(engine.asymmetry_gradient(121, 100)["directional"], "gradient")
check(not engine.asymmetry_gradient(100, 100)["directional"],
      "gradient zero")
check(engine.variable_dilation(16 * ONE)["dilation"] == ONE, "dilation")
for cls, zone in [(4, "BELOW_5"), (5, "BELOW_9"), (8, "BELOW_9"),
                  (9, "BEYOND_9")]:
    check(engine.polar_threshold(cls)["zone"] == zone,
          "polar threshold " + str(cls))
for scale in (1, 10, 100):
    check(engine.scaling_invariance((3, 5, 8), scale)
          ["proportions_constant"], "scaling " + str(scale))
expect_error(lambda: engine.scaling_invariance((1,), 7),
             InvalidParameter, "scale refused")

# Probe, funnel, routing, radial
check(funnel_form(0) == 0, "funnel zero")
check(funnel_form(2 * ONE) > funnel_form(ONE) > 0, "funnel grows")
probe = QuantumProbe()
probe.advance_x(ONE // 2, PHI, 1)
check(probe.probe_y(ONE)["coherent"], "probe coupled at unity")
check(not probe.probe_y(0)["coherent"] or probe.x_trace <= DELTA_ZERO,
      "probe uncoupled")
expect_error(lambda: probe.advance_x(ONE, ONE, 0), InvalidParameter,
             "dt positive")
check(node_route(0, 9) == list(NODE_ROUTE), "node route full")
check(node_route(7, 1) == [7, 0], "node route loop closes")
expect_error(lambda: node_route(10, 1), InvalidParameter, "node range")
check(radial_address(0, 0)["address"] == "000", "radial root")
check(radial_address(2, 3)["fanout"] == 64, "radial 8^2 fanout")
check(radial_address(1, 4)["address"] == "4", "radial level one")
check(radial_address(2, 319)["components"] == [4, 63],
      "radial mixed radix top")
addresses = {radial_address(2, b)["address"] for b in range(320)}
check(len(addresses) == 320, "radial addresses distinct")
check(radial_address(3, 320)["components"] == [0, 0, 1],
      "radial depth three carries")
expect_error(lambda: radial_address(2, 320), InvalidParameter,
             "radial capacity bound")
expect_error(lambda: radial_address(1, 5), InvalidParameter,
             "radial level one bound")
expect_error(lambda: radial_address(9, 0), InvalidParameter,
             "radial depth bound")

# Pipeline and dual verdict: forged seal passes A, fails B
frame = b"frame"
check(dual_path_a(O8), "path A boundary")
check(not dual_path_a(O8 + 1), "path A boundary plus one")
check(dual_path_b(ONE, frame, seal_for(frame, ONE)), "path B seal")
expect_error(lambda: dual_path_b(ONE, frame, seal_for(frame, 2 * ONE)),
             ForgedSeal, "forged seal named")
verdict = dual_verdict(ONE, frame, seal_for(frame, 2 * ONE))
check(verdict["path_a"] and not verdict["path_b"]
      and not verdict["accepted"]
      and verdict["seal_error"] == "EFORGEDSEAL",
      "forged seal excluded")
candidate = pipeline_candidate(b"logos")
pipe = run_pipeline(b"logos", frame, seal_for(frame, candidate),
                    load=64, step=3)
check(pipe["accepted"], "pipeline accepted")
check(pipe["stabilized"]["ballast"] == 64, "pipeline ballast at cap")
check(run_pipeline(b"logos", frame, seal_for(frame, candidate))
      ["output_hash"] == pipe["output_hash"], "pipeline deterministic")
over = run_pipeline(b"logos", frame, seal_for(frame, candidate),
                    load=100, step=3)
check(over["gate"]["failed"] == ["ballast_within_cap"]
      and not over["accepted"], "gate ballast load above cap fails")
gate_cases = [
    ({"curvature": 0, "gamma": 0, "new_curvature": ONE,
      "new_gamma": ONE}, "origin_anchored"),
    ({"symmetry_right": ONE + 1}, "symmetry_compensated"),
    ({"asymmetric_pressure": 14642}, "symmetry_compensated"),
    ({"asymmetric_left": 100, "asymmetric_right": 100},
     "gradient_present"),
    ({"probe_coupling": 0}, "probe_coupled"),
]
for kwargs, failed_name in gate_cases:
    result = run_pipeline(b"logos", frame,
                          seal_for(frame, candidate), **kwargs)
    check(result["gate"]["failed"] == [failed_name]
          and not result["accepted"], "gate fails " + failed_name)
forged = run_pipeline(b"logos", frame, seal_for(frame, candidate + 1))
check(forged["gate"]["failed"] == ["ledger_sealed"]
      and not forged["accepted"], "gate fails ledger_sealed")
failing_data = next(bytes([i]) for i in range(256)
                    if abs(pipeline_candidate(bytes([i]))) > O8)
fail_candidate = pipeline_candidate(failing_data)
fail_pipe = run_pipeline(failing_data, frame,
                         seal_for(frame, fail_candidate))
check(not fail_pipe["verdict"]["path_a"]
      and fail_pipe["verdict"]["path_b"]
      and not fail_pipe["accepted"], "path A can fail in pipeline")
check(v16_collision(14641)["aligned"], "V16 boundary")
check(not v16_collision(14642)["aligned"], "V16 boundary plus one")
check(hyper_vectorize(b"a") != hyper_vectorize(b"b"), "vector distinct")
check(hyper_vectorize("text") == hyper_vectorize(b"text"),
      "vector string utf-8")
check(pipeline_candidate("logos") == pipeline_candidate(b"logos"),
      "candidate string utf-8")
expect_error(lambda: hyper_vectorize(123), InvalidParameter,
             "vector type refused")

# Packet markers, ledger chain, tamper
core = SDHMShadowCore()
core.ingest("PKT-1", "alpha", "1.1/1", pinned=True, tick=1)
core.ingest("PKT-2", "beta", "1.1/2", priority=ONE // 4, tick=2)
check(core.ledger.count() == 2, "ledger count")
check(core.ledger.verify_chain(), "ledger chain")
check(len(core.contextual_extract(address_prefix="1.1/")) == 2,
      "extract non-destructive")
check(core.ledger.count() == 2, "extract keeps records")
expect_error(lambda: core.ingest("PKT-3", "x", "1.2",
                                 p_start="FORGED"),
             ForgedMarker, "forged PSTART named")
expect_error(lambda: core.ingest("PKT-1", "x", "1.2"),
             InvalidParameter, "duplicate packet refused")
packet, digest = core.ledger._entries[0]
core.ledger._entries[0] = (packet, "f" * 64)
expect_error(lambda: core.ledger.verify_chain(), LedgerTamper,
             "tamper named")
core.ledger._entries[0] = (packet, digest)
from dataclasses import replace as packet_replace
for changes in ({"p_start": "XSTART"}, {"p_end": "XEND"},
                {"source": "forged"}, {"pinned": False},
                {"payload": "forged"}, {"tick": 99},
                {"address": "9.9"}, {"status": "FORGED"}):
    core.ledger._entries[0] = (packet_replace(packet, **changes), digest)
    expect_error(lambda: core.ledger.verify_chain(), LedgerTamper,
                 "tamper field " + next(iter(changes)))
core.ledger._entries[0] = (packet, digest)
check(core.ledger.verify_chain(), "ledger restored chain")
core2 = SDHMShadowCore()
core2.ingest("PKT-9", "gamma", "2.1", priority=0, tick=1)
check(core2.calendar and not core2.roulette, "calendar routing")
core2.revive_from_calendar("PKT-9")
check("PKT-9" in core2.roulette and not core2.calendar,
      "revive moves from calendar")
expect_error(lambda: core2.revive_from_calendar("PKT-9"),
             InvalidParameter, "revive twice refused")
core2.quarantine_packet("PKT-9")
check(len(core2.quarantine) == 1 and core2.ledger.count() == 1
      and "PKT-9" not in core2.roulette and not core2.calendar,
      "quarantine removes both zones")
core3 = SDHMShadowCore(roulette_capacity=1)
core3.ingest("PKT-A", "a", "1.1/1", pinned=True, tick=1)
core3.ingest("PKT-B", "b", "2.1", priority=0, tick=2)
expect_error(lambda: core3.revive_from_calendar("PKT-B"),
             CapacityError, "revive capacity named")
check(core3.calendar and "PKT-B" not in core3.roulette,
      "revive capacity keeps calendar")
core3.quarantine_packet("PKT-B")
check(not core3.calendar and len(core3.quarantine) == 1,
      "quarantine from calendar")
check(priority_counter(ONE, 0, 0) == ONE, "priority start")
check(priority_counter(ONE, 16, 0) < ONE // 2, "priority decay")
check(core2.shadow_audit(ONE, 0)["shadow_corrected"], "shadow audit")

# Plasma declared model and bio-coherence
plasma = PlasmaMagneticCoupler(ONE, 87200000000000000).resonance()
check(plasma["coherence_locked"], "plasma locked configuration")
far = PlasmaMagneticCoupler(ONE, ONE).resonance()
check(not far["coherence_locked"], "plasma far configuration")
check(plasma["normalised_deviation"] <= RADICAL_0, "plasma tolerance")
check(plasma["upper_modules"] == 4 and plasma["lower_modules"] == 6
      and plasma["module_ratio"] == "4:6", "plasma 4 against 6")
check(plasma["coordination_nodes_L0"] == ("upper", "lower")
      and plasma["external_sensors_in_design"] is False
      and plasma["autonomous_vortex"], "plasma architecture declared")
coupler = PlasmaMagneticCoupler(ONE, 87200000000000000)
check(coupler.drawer_closure(3 * ONE, ONE)["closure_fraction"]
      == 3 * ONE // 4, "drawer pressure closes")
check(coupler.drawer_closure(0, ONE)["drawer"] == "OPENING",
      "drawer opens at zero pressure")
expect_error(lambda: coupler.drawer_closure(-1, ONE),
             InvalidParameter, "drawer pressure bound")
expect_error(lambda: PlasmaMagneticCoupler(0, ONE), InvalidParameter,
             "plasma density positive")
step = nuclear_resonance_step(0, 100, 0)
check(step["driven"] == 100 and step["locked"] == 50, "nuclear step")
check(decoherence_sum(1, 2, 3, 10) == 60, "decoherence sum")
bio = BioCoherenceMonitor(ONE)
report = bio.vcz_step(ONE, ONE // 100)
check(report["cdr"] == 0 and not report["coherence_risk"], "bio calm")
for k in range(1, 30):
    report = bio.vcz_step(ONE + k * DELTA_ZERO, ONE // 100)
check(0 <= report["cdr"] < ONE, "cdr saturated range")
check(BioCoherenceMonitor.regeneration([10, 3, 7], 4) == 3,
      "regeneration closest")
check(BioCoherenceMonitor.regeneration([2, 6], 4) == 2,
      "regeneration tie first")
expect_error(lambda: bio.vcz_step(ONE, 0), InvalidParameter, "bio dt")

# Closed circuit
circuit = ClosedCircuit(b"perimeter")
seal = circuit.seal_transition(ONE)
check(circuit.admit(ONE, seal), "perimeter admits")
expect_error(lambda: circuit.admit(2 * ONE, seal), ForgedSeal,
             "perimeter forged seal named")
expect_error(lambda: circuit.admit(2 * ONE, seal), PerimeterBreach,
             "perimeter breach named")

# Demonstration and determinism
demo1, demo2 = demonstration(), demonstration()
check(demo1 == demo2, "demonstration deterministic")
check(demo1["pipeline_accepted"], "demonstration pipeline")
check(demo1["plasma"]["coherence_locked"], "demonstration plasma")
check(demo1["modules"] == 50 and demo1["diagrams"] == 9,
      "demonstration registry")

print("boundary tests passed:", CHECKS)

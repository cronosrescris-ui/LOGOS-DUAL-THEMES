#!/usr/bin/env python3
import math
import sys
sys.path.insert(0, ".")
from shadow_core import *

R = []
def check(name, cond):
    R.append((name, bool(cond)))
    if not cond:
        raise AssertionError("FAILED: " + name)
def raises(name, fn, exc):
    try:
        fn(); ok = False
    except exc:
        ok = True
    check(name, ok)

# constants, verified exactly
check("ONE == 10^18", ONE == 10**18)
check("PHI == floor(phi*ONE) exact", PHI == (ONE + math.isqrt(5*ONE*ONE))//2)
check("RADICAL_0^2//ONE == DELTA_ZERO, RADICAL_0 in sqrt bracket",
      RADICAL_0**2//ONE == DELTA_ZERO
      and isqrt(DELTA_ZERO*ONE) <= RADICAL_0 < isqrt((DELTA_ZERO+1)*ONE))
check("isqrt(DELTA_ZERO*ONE) == RADICAL_0 - 5 (floor effect, documented)",
      isqrt(DELTA_ZERO*ONE) == RADICAL_0 - 5)
check("O7/O8/O11/O333", (O7, O8, O11, O333) == (7*ONE, 8*ONE, 11*ONE, 333*ONE))
check("CUBIC_FORCE == 27 == 16+8+2+1", CUBIC_FORCE == 27 == 16+8+2+1)
check("ASYM 11^4 / SYM 10^4 / diff 4641",
      ASYM_FORCE == 11**4 and SYM_ANCHOR == 10**4 and ASYM_FORCE-SYM_ANCHOR == 4641)
check("STABILITY_THRESHOLD == 27*DELTA_ZERO == 83851740408830166",
      STABILITY_THRESHOLD == 83851740408830166)
# primitives
for bad in (1.2, True, False, "1", None):
    raises(f"require_int rejects {type(bad).__name__}",
           lambda b=bad: mul_fix(b, ONE), TypeError)
check("trunc_div sign-symmetric", trunc_div(-7, 2) == -3 and trunc_div(7, -2) == -3)
raises("trunc_div by zero", lambda: trunc_div(1, 0), ZeroDivisionError)
check("mul_fix(-1, ONE//2) truncates to 0", mul_fix(-1, ONE//2) == 0)
check("mul_fix(PHI, PHI) approx phi^2", abs(mul_fix(PHI, PHI) - (PHI + ONE)) <= 2)
raises("div_fix by zero", lambda: div_fix(ONE, 0), ZeroDivisionError)
check("div_fix(ONE, 2*ONE) == ONE//2", div_fix(ONE, 2*ONE) == ONE//2)
check("power_fix(2ONE,3)==8ONE, (-2ONE,3)==-8ONE, x^0==ONE",
      power_fix(2*ONE, 3) == 8*ONE and power_fix(-2*ONE, 3) == -8*ONE
      and power_fix(0, 0) == ONE and power_fix(5*ONE, 0) == ONE)
check("power_fix(2ONE,-1)==ONE//2", power_fix(2*ONE, -1) == ONE//2)
raises("power_fix(0,-1)", lambda: power_fix(0, -1), ZeroDivisionError)
check("isqrt exact at squares +/-1",
      all(isqrt(n*n) == n and isqrt(n*n-1) == n-1 and isqrt(n*n+2*n) == n
          for n in (1, 10, 10**9, RADICAL_0)))
raises("isqrt(-1)", lambda: isqrt(-1), ValueError)
check("sqrt_fix(2ONE) == floor(sqrt2*ONE)",
      sqrt_fix(2*ONE) == 1414213562373095048 and sqrt_fix(0) == 0)
raises("sqrt_fix(-ONE)", lambda: sqrt_fix(-ONE), ValueError)
check("saturation odd, bounded, saturation(ONE)==ONE//2",
      saturation_fix(-ONE) == -saturation_fix(ONE) == -(ONE//2)
      and abs(saturation_fix(10**30)) < ONE)
check("mod_fix Euclidean negatives",
      mod_fix(-1, O7) == O7-1 and mod_fix(-O7, O7) == 0)
raises("mod_fix divisor 0", lambda: mod_fix(1, 0), ValueError)
check("scaled_ratio trunc toward zero",
      scaled_ratio(-1, 3) == -(ONE//3) and scaled_ratio(12, 10) == 12*ONE//10)
check("format_fix negative unit", format_fix(-1) == "-0.000000000000000001")

# framing Pstart/Pend enforcement
f = frame_fields(["a", "b", ""])
check("frame round-trip", parse_frame(f, 3) == ["a", "b", ""])
for name, bad in [("missing start", "a|b|[Pend]"), ("missing end", "[Pstart]|a|b"),
                  ("reversed", "[Pend]|a|[Pstart]"),
                  ("duplicated start", "[Pstart]|[Pstart]|a|[Pend]"),
                  ("empty body", "[Pstart]||[Pend]"), ("no markers", "a|b")]:
    raises(f"parse_frame rejects {name}", lambda b=bad: parse_frame(b), ValueError)
raises("frame_fields rejects marker in field",
       lambda: frame_fields(["x[Pend]"]), ValueError)
raises("frame_fields rejects delimiter", lambda: frame_fields(["a|b"]), ValueError)
# dual verdict: valid + forged seal/envelope/markers/inverse
coh, pur, lz = ONE, ONE//2, RADICAL_0//2
frame = frame_fields([str(coh), str(pur), str(lz)])
seal = digest(frame)
written = (coh + DELTA_ZERO) * CUBIC_FORCE
v = verify_packet(coh, pur, lz, written, seal, frame)
check("valid packet: P9_a == P9_b, agreed", v["agreed"] and v["p9_a"] == v["p9_b"])
for name, args in [
    ("forged seal", (coh, pur, lz, written, "0"*64, frame)),
    ("corrupted written", (coh, pur, lz, written+1, seal, frame)),
    ("coherence at O7 (outside)", (O7, pur, lz, (O7+DELTA_ZERO)*27,
     digest(frame_fields([str(O7), str(pur), str(lz)])),
     frame_fields([str(O7), str(pur), str(lz)]))),
    ("purity ONE+1 (outside)", (coh, ONE+1, lz, written,
     digest(frame_fields([str(coh), str(ONE+1), str(lz)])),
     frame_fields([str(coh), str(ONE+1), str(lz)]))),
    ("l_zero RADICAL_0+1 (outside)", (coh, pur, RADICAL_0+1, written,
     digest(frame_fields([str(coh), str(pur), str(RADICAL_0+1)])),
     frame_fields([str(coh), str(pur), str(RADICAL_0+1)]))),
    ("markers stripped", (coh, pur, lz, written, seal, f"{coh}|{pur}|{lz}")),
    ("frame fields swapped", (coh, pur, lz, written, seal,
     frame_fields([str(pur), str(coh), str(lz)]))),
]:
    vv = verify_packet(*args)
    check(f"{name}: isolation, P9_a != P9_b, not agreed",
          not vv["agreed"] and vv["p9_a"] != vv["p9_b"] and vv["convergence"] == 0)
check("envelope boundaries accepted: coherence O7-1, purity ONE, l_zero RADICAL_0",
      verify_packet(O7-1, ONE, RADICAL_0, (O7-1+DELTA_ZERO)*27,
                    digest(frame_fields([str(O7-1), str(ONE), str(RADICAL_0)])),
                    frame_fields([str(O7-1), str(ONE), str(RADICAL_0)]))["agreed"])
check("zero packet accepted (coherence/purity/l_zero = 0)",
      verify_packet(0, 0, 0, DELTA_ZERO*27,
                    digest(frame_fields(["0", "0", "0"])),
                    frame_fields(["0", "0", "0"]))["agreed"])
# stability threshold boundary +/-1 scaled unit
check("threshold exact accepted", is_stable(STABILITY_THRESHOLD, True, 0))
check("threshold -1 rejected", not is_stable(STABILITY_THRESHOLD-1, True, 0))
check("threshold +1 accepted", is_stable(STABILITY_THRESHOLD+1, True, 0))
check("flux_sum != 0 rejected at threshold",
      not is_stable(STABILITY_THRESHOLD, True, 1))
check("not agreed rejected at threshold",
      not is_stable(STABILITY_THRESHOLD, False, 0))
# capacity edges
check("capacity exact full accepted (<=)", capacity_ok(50, 50))
check("capacity full+1 rejected", not capacity_ok(51, 50))
check("capacity zero/zero accepted", capacity_ok(0, 0))

# brake, respiration, quandt, cg1100
for vec in ([1,2,3,4,5,6], [-7,-2,-5,-1,-3,-4], [ONE,0,0,-1,2,3],
            [0,0,0,0,0,1], [10**25,-10**25,7,-7,0,0]):
    check(f"brake sum==0 {vec[:2]}...", sum(geometric_brake(vec[:3], vec[3:])) == 0)
raises("brake requires 6 sectors", lambda: geometric_brake([1,2],[3]), ValueError)
s_in, s_out, mask = hexagonal_respiration([scaled_ratio(12,10)])
check("missing sectors synthesized (mask)", mask == [False]+[True]*5)
check("synthesized sectors non-zero after saturation",
      all(x != 0 for x in (s_in+s_out)[1:]))
s2 = hexagonal_respiration([0])
check("explicit zero preserved, synthesis from fixed seed non-zero",
      s2[0][0] == 0 and all(x != 0 for x in (s2[0]+s2[1])[1:]))
check("quandt at target is identity", quandt_correct(O7) == O7)
check("quandt target+ONE, dt=1 -> target-RADICAL_0",
      quandt_correct(O7+ONE) == O7-RADICAL_0)
check("quandt dt scaling truncates",
      quandt_correct(O7+ONE, dt=2) == O7 - RADICAL_0//2)
for bad_dt in (0, -1):
    raises(f"quandt dt={bad_dt} rejected",
           lambda d=bad_dt: quandt_correct(O7, dt=d), ValueError)
raises("quandt dt bool rejected", lambda: quandt_correct(O7, dt=True), TypeError)
check("cg1100 domain boundaries 0 and ONE in [0,RADICAL_0)",
      0 <= cg1100_stabilizer(0) < RADICAL_0
      and 0 <= cg1100_stabilizer(ONE) < RADICAL_0)
raises("cg1100 purity -1", lambda: cg1100_stabilizer(-1), ValueError)
raises("cg1100 purity ONE+1", lambda: cg1100_stabilizer(ONE+1), ValueError)
# ledger
led = GoldenBracketLedger()
for i in range(15):
    led.engrave(i*ONE, status="TEST", detail=f"n={i}")
check("ledger keeps all 15 records (no FIFO)", led.count() == 15 and led.verify())
check("get_last(10) read-only copies",
      len(led.get_last(10)) == 10 and led.get_last(0) == [])
mut = [dict(e) for e in led._records]; mut[2]["status"] = "FORGED"
check("mutated record detected", not GoldenBracketLedger.verify_chain(mut))
dele = led._records[:3] + led._records[4:]
check("deleted record detected", not GoldenBracketLedger.verify_chain(dele))
check("malformed records return False, not exception",
      not GoldenBracketLedger.verify_chain([{"seq": True}])
      and not GoldenBracketLedger.verify_chain("nope")
      and not GoldenBracketLedger.verify_chain([None]))
led2 = GoldenBracketLedger()
# value engineered so the fold lands exactly on 0 mod O333
fold_zero = O333 - ((DELTA_ZERO*7 + DELTA_ZERO) % O333)
led2.engrave(fold_zero, status="ZERO_FOLD")
check("O333 seal non-collapse at fold==0", led2.geometric_seal() == DELTA_ZERO)
led2.engrave(0, status="ZERO_VALUE")
check("O333 seal survives value==0", led2.geometric_seal() != 0 and led2.verify())
raises("engrave rejects marker in detail",
       lambda: led.engrave(1, detail="x[Pend]"), ValueError)
raises("engrave rejects bool value", lambda: led.engrave(True), TypeError)

# engine end to end
core = ShadowCore()
r1 = core.process([scaled_ratio(12,10), scaled_ratio(9,10), scaled_ratio(15,10),
                   scaled_ratio(-8,10), scaled_ratio(-11,10), scaled_ratio(-10,10)])
check("engine demo run dual agreed, flux 0, ledger intact",
      r1["DUAL_AGREED"] and r1["P9_A"] == r1["P9_B"]
      and r1["FLUX_SUM"] == format_fix(0) and r1["LEDGER_INTACT"])
check("fixed sector seed == ONE, no between-run state on engine",
      SECTOR_SEED == ONE and not hasattr(core, "adaptive_factor"))
r2 = core.process("CRISTIAN_POPESCU_LOGOS_DUAL")
check("string input agreed", r2["DUAL_AGREED"] and r2["LEDGER_COUNT"] == 2)
r3 = core.process([0, 0, 0, 0, 0, 0])
check("all-zero input agreed, flux 0",
      r3["DUAL_AGREED"] and r3["FLUX_SUM"] == format_fix(0))
r4 = core.process([MAX_ABS_INPUT, -MAX_ABS_INPUT])
check("envelope boundary +/-1000*ONE accepted", r4["DUAL_AGREED"])
raises("envelope +1 unit rejected",
       lambda: core.process([MAX_ABS_INPUT+1]), ValueError)
raises("float list rejected", lambda: core.process([1.2, 0.9]), TypeError)
raises("bool input rejected", lambda: core.process(True), TypeError)
raises("empty list rejected", lambda: core.process([]), ValueError)
raises("empty string rejected", lambda: core.process(""), ValueError)
raises("capacity 1025 items rejected",
       lambda: core.process([ONE]*1025), ValueError)
check("capacity exactly 1024 items accepted",
      ShadowCore().process([ONE]*1024)["DUAL_AGREED"])
def run_seq():
    e = ShadowCore()
    e.process([scaled_ratio(12,10), scaled_ratio(9,10), scaled_ratio(15,10)])
    e.process("LOGOS_DUAL")
    return e.ledger.geometric_seal(), e.ledger.anchor_hash(), SECTOR_SEED
check("determinism: identical replay, identical hash", run_seq() == run_seq())
_ops = ShadowCore._pulse_8_anchor(O7 + ONE, [ONE, 0, -ONE], [2*ONE, 0, 0])
check("operators triangle/circle/square/line in [0, ONE)",
      all(0 <= x < ONE for x in _ops[:4]) and sum(_ops[4]) == 0)
# fixed-rule determinism: no between-run adjustment, no drift
_decision_keys = ("STATUS", "DUAL_AGREED", "P9_A", "P9_B", "PACKET_SEAL",
                  "L_ZERO", "CONVERGENCE", "INTEGRITY", "PURITY",
                  "TRIANGLE", "CIRCLE", "SQUARE", "LINE",
                  "SYNTHESIZED_SECTORS", "LOCKED_FLUX", "FLUX_SUM",
                  "SECTOR_SEED", "RECT_COHERENCE", "RECT_CONTAINED",
                  "OP12_DELTA", "OP12_ALIGNED", "OP13_GATE_PASSED",
                  "OP13_FAILED")
def _decision(result):
    return tuple(result[k] for k in _decision_keys)
_fixed = ShadowCore()
_same_input = [scaled_ratio(12, 10)]
_first = _fixed.process(_same_input)
_repeated = [_fixed.process(_same_input) for _ in range(5)]
check("repeated stable runs: identical decision, seed fixed at ONE",
      all(_decision(r) == _decision(_first) for r in _repeated)
      and _first["SECTOR_SEED"] == format_fix(ONE)
      and SECTOR_SEED == ONE and not hasattr(_fixed, "adaptive_factor"))
_forged = verify_packet(coh, pur, lz, written, "0" * 64, frame)
_after_isolation = _fixed.process(_same_input)
check("isolated verdict leaves rule unchanged: same input, same decision",
      not _forged["agreed"] and _forged["convergence"] == 0
      and _decision(_after_isolation) == _decision(_first)
      and SECTOR_SEED == ONE)
check("fresh engine, identical input: identical full result",
      ShadowCore().process(_same_input) == ShadowCore().process(_same_input))
check("sector synthesis identical across repeated calls (fixed seed)",
      hexagonal_respiration(_same_input) == hexagonal_respiration(_same_input)
      == hexagonal_respiration([scaled_ratio(12, 10)]))
# Variant B: rectangle, Operator 12, Operator 13, external packet
check("rect base O7 lateral bar O8", RECT_BASE == O7 and RECT_LATERAL_BAR == O8)
check("op12 powers 144/1728 threshold ONE//12",
      OP12_SYM_POWER == 144 and OP12_ASYM_POWER == 1728
      and OP12_ALIGNMENT_THRESHOLD == ONE // 12)
_rect_demo = rectangle_containment(
    *hexagonal_respiration([scaled_ratio(12,10), scaled_ratio(9,10),
                            scaled_ratio(15,10), scaled_ratio(-8,10),
                            scaled_ratio(-11,10), scaled_ratio(-10,10)])[:2])
check("rectangle demo contained, coherence in [5/8, ONE]",
      _rect_demo["contained"]
      and 5 * ONE // 8 <= _rect_demo["rect_coherence"] <= ONE)
check("rectangle imbalance exactly at limit contained",
      rectangle_containment([ONE, ONE, 0], [0, 0, 0])["contained"])
check("rectangle imbalance limit+1 unit not contained",
      not rectangle_containment([ONE, ONE, 1], [0, 0, 0])["contained"])
check("rectangle full suction vs empty discharge fails",
      not rectangle_containment([ONE, ONE, ONE], [0, 0, 0])["contained"])
check("rectangle equal magnitudes opposite signs contained",
      rectangle_containment([ONE//2]*3, [-ONE//2]*3)["contained"]
      and rectangle_containment([ONE//2]*3, [-ONE//2]*3)["flank_imbalance"] == 0)
raises("rectangle sector outside envelope rejected, not clamped",
       lambda: rectangle_containment([ONE+1, 0, 0], [0, 0, 0]), ValueError)
raises("rectangle float sector rejected",
       lambda: rectangle_containment([0.5, 0, 0], [0, 0, 0]), TypeError)
raises("rectangle wrong sector count rejected",
       lambda: rectangle_containment([0, 0], [0, 0, 0]), ValueError)
check("op12 coherence ONE aligned delta 0",
      operator_12_duality(ONE)["op12_aligned"]
      and operator_12_duality(ONE)["op12_delta"] == 0)
check("op12 coherence 9/10 aligned",
      operator_12_duality(9*ONE//10)["op12_aligned"])
check("op12 coherence 8/10 not aligned (genuine failure)",
      not operator_12_duality(8*ONE//10)["op12_aligned"])
check("op12 coherence 1/2 not aligned, delta ONE/8",
      not operator_12_duality(ONE//2)["op12_aligned"]
      and operator_12_duality(ONE//2)["op12_delta"] == ONE//8)
check("op12 sym/asym are u^2/u^3, no saturation",
      operator_12_duality(ONE//2)["op12_sym"] == ONE//4
      and operator_12_duality(ONE//2)["op12_asym"] == ONE//8)
raises("op12 coherence above ONE rejected",
       lambda: operator_12_duality(ONE+1), ValueError)
raises("op12 bool coherence rejected",
       lambda: operator_12_duality(True), TypeError)
_all_true = {name: True for name in OP13_CONDITIONS}
check("op13 gate all conditions pass",
      operator_13_convergence_gate(_all_true) == {"passed": True, "failed": ()})
for _name in OP13_CONDITIONS:
    _one_false = dict(_all_true); _one_false[_name] = False
    check(f"op13 gate fails on {_name} alone",
          operator_13_convergence_gate(_one_false)
          == {"passed": False, "failed": (_name,)})
raises("op13 gate missing condition rejected",
       lambda: operator_13_convergence_gate({"dual_agreed": True}), ValueError)
raises("op13 gate non-bool condition rejected",
       lambda: operator_13_convergence_gate(
           {**_all_true, "brake_zero": 1}), TypeError)
_pkt = build_packet(ONE, ONE//2, RADICAL_0//2)
check("external valid packet verified, not quarantined",
      verify_external_packet(_pkt)["agreed"]
      and not verify_external_packet(_pkt)["quarantined"])
_forged_pkt = dict(_pkt); _forged_pkt["seal"] = "0" * 64
check("external forged seal caught and quarantined",
      verify_external_packet(_forged_pkt)["quarantined"]
      and not verify_external_packet(_forged_pkt)["checks"]["seal"])
_tampered = dict(_pkt); _tampered["purity"] = ONE//3
check("external tampered field quarantined",
      verify_external_packet(_tampered)["quarantined"])
raises("external packet missing field rejected cleanly",
       lambda: verify_external_packet({"coherence": ONE}), ValueError)
raises("external packet non-dict rejected cleanly",
       lambda: verify_external_packet("packet"), TypeError)
_ext_core = ShadowCore()
_ext_ok = _ext_core.verify_external(build_packet(ONE, ONE//2, RADICAL_0//2))
_ext_bad = _ext_core.verify_external(_forged_pkt)
check("engine external verify + quarantine both engraved",
      _ext_ok["STATUS"] == "PACKET_VERIFIED"
      and _ext_bad["STATUS"] == "PACKET_QUARANTINED"
      and _ext_bad["QUARANTINED"] and _ext_core.ledger.count() == 2
      and _ext_core.ledger.verify())
check("no purity_history duplicate; ledger is single memory",
      not hasattr(ShadowCore(), "purity_history"))
_incoherent = ShadowCore().process([MAX_ABS_INPUT]*3 + [0, 0, 0])
check("incoherent flanks: rect/op12/op13 fail, run isolated",
      not _incoherent["RECT_CONTAINED"] and not _incoherent["OP12_ALIGNED"]
      and not _incoherent["OP13_GATE_PASSED"]
      and "rectangle_contained" in _incoherent["OP13_FAILED"]
      and "operator12_aligned" in _incoherent["OP13_FAILED"]
      and _incoherent["STATUS"] == "L0_PENDING (ENTROPY)"
      and _incoherent["DUAL_AGREED"])
check("demo run rect contained, op12 aligned, op13 passed, stable",
      r1["RECT_CONTAINED"] and r1["OP12_ALIGNED"]
      and r1["OP13_GATE_PASSED"] and r1["OP13_FAILED"] == []
      and r1["STATUS"] == "L0_STABLE (SOVEREIGNTY_LOCKED)")
check("variant B attribution triple in result",
      r1["ARCHITECTURE"] == "Cristian Popescu"
      and "Nova" in r1["CODE"] and "Gemini" in r1["CONTRIBUTION_ACKNOWLEDGED"])
raises("string over capacity rejected",
       lambda: ShadowCore().process("A" * 1025), ValueError)
check("string exactly at capacity accepted",
      ShadowCore().process("A" * 1024)["DUAL_AGREED"])
raises("single int over envelope rejected",
       lambda: ShadowCore().process(MAX_ABS_INPUT + 1), ValueError)
check("verify_chain malformed variants return False",
      not GoldenBracketLedger.verify_chain([{"seq": 1}])
      and not GoldenBracketLedger.verify_chain([[]])
      and not GoldenBracketLedger.verify_chain(None))
# macro-grid
grid = sample_grid()
seeds = [derive_node_seed(n) for n in ("RO-NORTH-01","RO-SOUTH-02","RO-WEST-03")]
check("sample node seeds distinct", len(set(seeds)) == 3)
many = [derive_node_seed(f"NODE-{i:05d}") for i in range(5000)]
check("5000 node seeds unique", len(set(many)) == 5000)
for tick in (0, 100, 500, 1500, 1000000, 2**70):
    sigs = grid.emit_all(tick)
    states = [s["pulse"]["seed_state"] for s in sigs]
    check(f"tick {tick if tick < 10**7 else chr(50)+chr(94)+chr(55)+chr(48)}: distinct states, pulse 50..1099, ranges bounded",
          len(set(states)) == 3
          and all(50 <= s["pulse"]["pulse_width_ns"] <= 1099 for s in sigs)
          and all(0 <= s["pulse"]["freq_offset_fix"] < 50*ONE for s in sigs)
          and all(0 <= s["pulse"]["power_fix"] < 100*ONE for s in sigs)
          and all(0 <= st < 2**64 for st in states))
check("macro replay identical",
      grid.emit_all(777) == sample_grid().emit_all(777))
raises("negative tick rejected", lambda: grid.emit_all(-1), ValueError)
raises("float tick rejected", lambda: grid.emit_all(1.5), TypeError)
raises("bool tick rejected", lambda: grid.emit_all(True), TypeError)
raises("latitude 90e6+1 rejected",
       lambda: RelayNode("X-1", (90_000_001, 0), "R"), ValueError)
check("latitude/longitude exact bounds accepted",
      RelayNode("X-2", (90_000_000, 180_000_000), "R").relay_id == "X-2")
raises("float coordinate rejected",
       lambda: RelayNode("X-3", (44.4, 26), "R"), TypeError)
g2 = MacroGrid(capacity=2)
g2.add(RelayNode("A-1", (0, 0), "R")); g2.add(RelayNode("A-2", (0, 0), "R"))
check("macro-grid exactly full accepted (<=)", g2.count() == 2)
raises("macro-grid full+1 rejected, no eviction",
       lambda: g2.add(RelayNode("A-3", (0, 0), "R")), ValueError)
raises("duplicate relay_id rejected",
       lambda: sample_grid().add(RelayNode("RO-NORTH-01", (0, 0), "R")),
       ValueError)

for i, (name, ok) in enumerate(R, 1):
    print(f"TEST {i:02d} {name:<62s} {'PASS' if ok else 'FAIL'}")
print(f"{len(R)}/{len(R)} tests passed")

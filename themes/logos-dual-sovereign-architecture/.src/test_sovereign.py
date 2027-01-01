#!/usr/bin/env python3
"""Boundary and conformance tests - Sovereign Architecture.
System architecture & structure: Cristian Popescu
Code: Nova, Meta AI assistant. Earlier: Gemini and DeepSeek."""
import sovereign as S

passed = 0
failed = []


def check(name, cond):
    global passed
    if cond:
        passed += 1
    else:
        failed.append(name)


ONE = S.ONE
# Fixed-point primitives
check("fp_mul identity", S.fp_mul(ONE, ONE) == ONE)
check("fp_mul phi", S.fp_mul(S.PHI, ONE) == S.PHI)
check("fp_mul zero", S.fp_mul(0, S.PHI) == 0)
check("fp_mul negative", S.fp_mul(-2 * ONE, 3 * ONE) == -6 * ONE)
check("fp_div identity", S.fp_div(ONE, ONE) == ONE)
check("fp_div zero divisor excluded", S.fp_div(ONE, 0) == S.EPERM)
check("fp_div half", S.fp_div(ONE, 2 * ONE) == ONE // 2)
check("fp_pow zero exp", S.fp_pow(S.PHI, 0) == ONE)
check("fp_pow square", S.fp_pow(2 * ONE, 2) == 4 * ONE)
check("fp_pow negative exp excluded", S.fp_pow(ONE, -1) == S.EPERM)
check("isqrt exact", S.isqrt(144) == 12)
check("isqrt floor", S.isqrt(150) == 12)
check("isqrt zero", S.isqrt(0) == 0)
check("isqrt negative excluded", S.isqrt(-4) == S.EPERM)
check("isqrt large", S.isqrt(10 ** 36) == 10 ** 18)
check("saturate inside", S.saturate(3 * ONE) == 3 * ONE)
check("saturate above", S.saturate(99 * ONE) == S.O7)
check("saturate below", S.saturate(-99 * ONE) == -S.O7)
check("parse integer", S.parse_fixed("7") == 7 * ONE)
check("parse decimal", S.parse_fixed("1.5") == 15 * ONE // 10)
check("parse negative", S.parse_fixed("-2.25") == -225 * ONE // 100)
check("parse comma", S.parse_fixed("1,5") == 15 * ONE // 10)
check("parse garbage excluded", S.parse_fixed("abc") == S.EPERM)
check("parse double dot excluded", S.parse_fixed("1.2.3") == S.EPERM)
check("format round trip",
      S.format_fixed(S.parse_fixed("3.141592653589793238"))
      == "3.141592653589793238")
check("format negative", S.format_fixed(-ONE // 2)
      == "-0.500000000000000000")
# Operators
check("square holds line", S.op_square(20 * ONE) == S.O7)
check("circle phase range", all(0 <= S.op_circle(i, 1) < 6
                                for i in range(50)))
check("triangle deviation", S.op_triangle(9 * ONE) == 2 * ONE)
check("triangle on line", S.op_triangle(3 * ONE) == 0)
check("op12 symmetric anchor", S.op12_symmetric(144 * 5) == 0)
check("op12 asymmetric anchor", S.op12_asymmetric(1728 * 3) == 0)
check("op12 asymmetric can fail", S.op12_asymmetric(100) == 100)
check("rectangle bar", S.op_rectangle(99 * ONE) == S.O8)
check("rectangle base", S.op_rectangle(-99 * ONE) == -S.O7)
check("rectangle inside", S.op_rectangle(5 * ONE) == 5 * ONE)
ok, f = S.op13_convergence_gate([True] * 6)
check("gate passes whole", ok and f == ())
ok, f = S.op13_convergence_gate(
    [True, False, True, True, False, True])
check("gate names failures",
      not ok and f == ("straight_line", "ballast_within_cap"))
ok, f = S.op13_convergence_gate([True] * 5)
check("gate arity", not ok and f == ("gate_arity",))
# Journal and compressor
j = S.Journal()
j.append("a", "1")
j.append("b", "2")
check("journal length", len(j) == 2)
check("journal chain whole", j.verify_chain() == (True, -1))
j._entries[0] = ("a", "forged", j._entries[0][2])
check("journal forgery caught at 0", j.verify_chain() == (False, 0))
j2 = S.Journal()
for i in range(4097):
    j2.append("tick", str(i))
check("journal segments", j2.segment_count() == 2)
check("journal long chain whole", j2.verify_chain() == (True, -1))
c = S.GeometricCompressor()
for v in range(1000):
    c.absorb(v)
check("compressor bounded", 0 <= c.h < 333 and c.count == 1000)
# Constants, exact at 10^18 scale
check("DELTA_ZERO exact phi^-12",
      S.DELTA_ZERO == 3105620015141858)
check("RADICAL_0 canonical, derived floor root distinct",
      S.RADICAL_0 == 55728090000841214
      and S.RADICAL_0_DERIVED_FLOOR_ROOT == 55728090000841209
      and S.RADICAL_0_DERIVED_FLOOR_ROOT ** 2 <= S.DELTA_ZERO * ONE
      < (S.RADICAL_0_DERIVED_FLOOR_ROOT + 1) ** 2)
check("DELTA_ZERO rests below PHI^-11",
      S.fp_mul(S.DELTA_ZERO, S.PHI) < ONE // 100)
# Kernel dual routing and convergence
for v in (-8 * ONE, -7 * ONE, 0, ONE // 3, 7 * ONE, 8 * ONE):
    a, b, agree = S.dual_route(v)
    check(f"dual route agrees {v // ONE}", agree and a == b)
for v in (-99 * ONE, 11 * ONE, 99 * ONE):
    a, b, agree = S.dual_route(v)
    check(f"dual route excludes outside band {v // ONE}",
          a == S.EPERM and b == S.EPERM and not agree)
# Independence of the paths: a forged seal passes Path A, which
# never reads it, and fails Path B, which judges frame and seal.
frame, seal = S.make_packet(3 * ONE)
check("path A scaled deviation admits",
      S.kernel_path_a(3 * ONE) == 3 * ONE)
check("path B ratio envelope admits sealed packet",
      S.kernel_path_b(3 * ONE, frame, seal) == 3 * ONE)
check("forged seal passes A fails B",
      S.kernel_path_a(3 * ONE) == 3 * ONE
      and S.kernel_path_b(3 * ONE, frame, "0" * 64) == S.EPERM
      and S.dual_route(3 * ONE, frame, "0" * 64)
      == (3 * ONE, S.EPERM, False))
check("broken frame fails B",
      S.kernel_path_b(3 * ONE, "[Pstart]3", seal) == S.EPERM)
check("duplicated marker fails B",
      S.kernel_path_b(3 * ONE, "[Pstart][Pstart]3[Pend]",
                      seal) == S.EPERM)
check("framed value mismatch fails B",
      S.kernel_path_b(4 * ONE, frame, seal) == S.EPERM)
check("ratio envelope boundary exact",
      S.kernel_path_b(8 * ONE, *S.make_packet(8 * ONE)) == S.O7
      and S.kernel_path_b(8 * ONE + 1,
                          *S.make_packet(8 * ONE + 1)) == S.EPERM)
check("deviation band boundary exact",
      S.kernel_path_a(8 * ONE) == S.O7
      and S.kernel_path_a(8 * ONE + ONE // 1000) == S.EPERM)
# No quantisation window: Path A is exact at every unit of
# the boundary, in agreement with Path B unit for unit.
for delta in (0, 1, 10 ** 15 - 1, 10 ** 15, ONE // 1000):
    v = 8 * ONE + delta
    a, b, agree = S.dual_route(v)
    check(f"boundary exact at 8 + {delta} scaled units",
          (a == S.O7 and b == S.O7 and agree) if delta == 0
          else (a == S.EPERM and b == S.EPERM and not agree))
check("path A magnitude from zero, sign symmetric",
      S.kernel_path_a(-8 * ONE) == -S.O7
      and S.kernel_path_a(-8 * ONE - 1) == S.EPERM)
steps, resting = S.converge_l0(ONE)
check("converge rests", steps != S.EPERM
      and resting <= S.DELTA_ZERO)
steps, _ = S.converge_l0(0)
check("converge zero immediate", steps == 0)
steps, _ = S.converge_l0(10 ** 30, max_steps=2)
check("converge budget exclusion", steps == S.EPERM)
check("v16 inside band", S.v16_collision(3 * ONE) == 3 * ONE)
check("v16 zero", S.v16_collision(0) == 0)
check("v16 pressure ratio",
      S.v16_collision(14641 * ONE) == 10000 * ONE)
# Shadow cores and zombie corrector
j3 = S.Journal()
sa = S.ShadowCoreA(j3)
state, corrected = sa.audit(5, 5)
check("shadow A quiet", state == 5 and not corrected)
state, corrected = sa.audit(9, 5)
check("shadow A restores", state == 5 and corrected
      and sa.corrections == 1 and len(j3) == 1)
sb = S.ShadowCoreB(j3)
check("shadow B admits anchor",
      sb.admit(1728, [True] * 6) == 1728)
check("shadow B quarantines residue",
      sb.admit(100, [True] * 6) == S.EPERM
      and len(sb.quarantine) == 1)
check("shadow B quarantines gate failure",
      sb.admit(1728, [False] + [True] * 5) == S.EPERM)
# Both paths excluded: named agreement in exclusion, no
# correction counted, nothing admitted.
j3b = S.Journal()
sa_both = S.ShadowCoreA(j3b)
state, corrected = sa_both.audit(S.EPERM, S.EPERM)
check("shadow both excluded named, not corrected",
      state == S.EPERM and not corrected
      and sa_both.corrections == 0
      and j3b.entries()[0][0] == "shadow_both_paths_excluded")
check("zombie corrector",
      S.zombie_corrector([1, 2, 2, 2, 2, 3]) == [1, 2, 2, 2, 0, 3])
check("zombie quiet series",
      S.zombie_corrector([1, 2, 3, 4]) == [1, 2, 3, 4])
# Shield capped ballast
j4 = S.Journal()
sh = S.LogosShield(j4, cap=10)
check("shield holds", sh.absorb(4) == "held" and sh.ballast == 4)
check("shield discharges at cap",
      sh.absorb(6) == "discharged" and sh.ballast == 0
      and sh.discharges == 1)
check("shield ballast bounded",
      all(sh.absorb(3) in ("held", "discharged")
          and sh.ballast < 10 for _ in range(50)))
# SDHM
r1 = S.sdhm_roulette(7, 64)
check("roulette deterministic", r1 == S.sdhm_roulette(7, 64))
check("roulette in 333 space", all(0 <= x < 333 for x in r1))
check("roulette seed matters", S.sdhm_roulette(8, 64) != r1)
cal = S.sdhm_calendar(100)
check("calendar pulse", cal["pulse"] == 4)
check("calendar hex side", cal["hex_side"] == 4)
resp = S.hexagonal_respiration(2)
check("respiration table", len(resp) == 12)
check("respiration intake first",
      [r["phase"] for r in resp[:6]]
      == ["intake"] * 3 + ["release"] * 3)
# CFA geometry and regime
check("cone radius grows",
      S.cone_radius(1000, 500, 16000) > 500)
check("cone radius at throat",
      S.cone_radius(0, 500, 16000) == 500)
check("cone radius exact tan table values",
      S.cone_radius(1000, 500, 0) == 500
      and S.cone_radius(1000, 500, 16000) == 787
      and S.cone_radius(1000, 500, 30000) == 1077)
check("cone radius monotonic in angle",
      all(S.cone_radius(1000, 500, d * 1000)
          < S.cone_radius(1000, 500, (d + 1) * 1000)
          for d in range(30)))
check("tan table aligned with tan2 table",
      all(abs(S._TAN_PERMILLE[d] ** 2 // 1000
              - S._TAN2_PERMILLE[d]) <= 1 for d in range(31)))
for bad_angle in (16500, 31000, -1000):
    try:
        S.cone_radius(1000, 500, bad_angle)
        raised = False
    except S.InvalidParametersError:
        raised = True
    check(f"cone angle {bad_angle} named exclusion", raised)
check("cone force positive", S.cone_force(300, 500) > 0)
check("cone force exact integer values",
      S.cone_force(300, 500) == 235
      and S.cone_force(150, 500) == 117)
check("regime declared point inverts",
      S.inverse_coanda_regime(16000, 100, 300, 55, 5) == "invert")
check("inversion index declared point exact",
      S.inversion_index(16000, 100, 300, 55, 5) == 188)
check("regime boundary emergent at 21 to 22 degrees",
      S.inversion_index(21000, 100, 300, 55, 5) == 6
      and S.inversion_index(22000, 100, 300, 55, 5) == -51
      and S.inverse_coanda_regime(21000, 100, 300, 55, 5)
      == "invert"
      and S.inverse_coanda_regime(22000, 100, 300, 55, 5)
      == "adhesion")
check("index declines gradually, no imposed wall",
      S.inversion_index(18000, 100, 300, 55, 5)
      > S.inversion_index(19000, 100, 300, 55, 5)
      > S.inversion_index(20000, 100, 300, 55, 5)
      > S.inversion_index(21000, 100, 300, 55, 5) > 0)
check("regime wide gap derived adhesion",
      S.inverse_coanda_regime(16000, 250, 300, 55, 5)
      == "adhesion")
check("regime low pressure derived adhesion",
      S.inverse_coanda_regime(16000, 100, 50, 55, 5)
      == "adhesion")
# Invalid parameters are a named error, distinct from a
# legitimate physical index of -1.
check("physical index minus one is adhesion",
      S.inversion_index(6000, 60, 80, 55, 5) == -1
      and S.inverse_coanda_regime(6000, 60, 80, 55, 5)
      == "adhesion")
for bad in ((16000, 100, 300, 55, 0), (16000, 0, 300, 55, 5),
            (16000, 100, -1, 55, 5), (31000, 100, 300, 55, 5),
            (16500, 100, 300, 55, 5)):
    try:
        S.inversion_index(*bad)
        raised = False
    except S.InvalidParametersError:
        raised = True
    check(f"invalid inversion {bad} named error", raised)
    check(f"invalid regime {bad} named distinctly",
          S.inverse_coanda_regime(*bad)
          == "excluded_invalid_parameters")
check("stages carry inversion at gentle angle",
      S.inverse_coanda_regime(8000, 100, 300, 55, 5) == "invert"
      and S.inverse_coanda_regime(8000, 100, 300, 55, 1)
      == "adhesion")
states, over = S.hopa_mitica([3, -2, 4, -3, 2, -4, 3, -2] * 20, 12)
check("hopa-mitica fluctuation rests", over == -1)
states, over = S.hopa_mitica([5] * 12, 12)
check("hopa-mitica one-sided overturn named", over == 3)
states, over = S.hopa_mitica([-5] * 12, 12)
check("hopa-mitica negative overturn named", over == 3)
# ENDRO, V16 separation, Macro-Grid, clipboard
check("endro straight zero",
      S.endro_coherence([10, 12, 14, 16, 18]) == 0)
check("endro bent positive",
      S.endro_coherence([10, 12, 30, 16, 18]) > 0)
check("endro short series excluded",
      S.endro_coherence([5]) == S.EPERM)
check("separation inside",
      S.v16_separation(3 * ONE, S.O8) == "sovereign_path")
check("separation outside",
      S.v16_separation(30 * ONE, S.O8) == "separated")
cell = S.macro_grid_cell(1250, 640, 100)
check("macro-grid cell", cell["cell"] == (12, 6))
check("macro-grid drift bounded", 0 <= cell["drift_phase"] < 333)
check("macro-grid spacing guard",
      S.macro_grid_cell(1, 1, 0) == S.EPERM)
chain = S.adhesive_clipboard([10, 20, 30])
check("clipboard chain length", len(chain) == 3)
check("clipboard anchor accumulates",
      chain[2]["anchor"] == 60)
# Sovereign lock and pipeline
j5 = S.Journal()
sh5 = S.LogosShield(j5)
locked, named = S.sovereign_lock(3 * ONE, j5, sh5)
check("lock admits inside envelope",
      locked != S.EPERM and named == ())
locked, named = S.sovereign_lock(30 * ONE, j5, sh5)
check("lock excludes outside, named",
      locked == S.EPERM and "envelope" in named
      and "separation" in named)
results, journal = S.run_pipeline(
    [S.parse_fixed(s) for s in ("1.5", "-2.25", "7", "11")])
check("pipeline length", len(results) == 4)
check("pipeline paths agree inside band, exclude outside",
      [r["paths_agree"] for r in results]
      == [True, True, True, False])
check("pipeline lock pattern",
      [r["lock"] for r in results]
      == ["admitted", "admitted", "admitted", "excluded"])
check("pipeline both paths excluded named at 11",
      results[3]["shadow_audit"] == "both_paths_excluded"
      and not results[3]["shadow_corrected"]
      and results[3]["lock"] == "excluded")
check("pipeline packet source constructed labelled",
      all(r["packet_source"] == "constructed"
          for r in results))
# External packet route is primary: a forged external seal
# is quarantined by the pipeline itself.
ext_values = [S.parse_fixed(s) for s in ("3", "4.5")]
ext_packets = [S.make_packet(v) for v in ext_values]
ext_packets[0] = (ext_packets[0][0], "0" * 64)
ext_results, ext_journal = S.run_pipeline(ext_values,
                                          ext_packets)
check("pipeline external forged seal excluded",
      ext_results[0]["packet_source"] == "external"
      and not ext_results[0]["paths_agree"]
      and ext_results[0]["lock"] == "excluded")
check("pipeline external sealed packet admitted",
      ext_results[1]["packet_source"] == "external"
      and ext_results[1]["paths_agree"]
      and ext_results[1]["lock"] == "admitted")
try:
    S.run_pipeline(ext_values, ext_packets[:1])
    raised = False
except S.InvalidParametersError:
    raised = True
check("pipeline packet count named error", raised)
# Radical of Zero invoked in the pipeline shock step.
check("radical zero shock exact line",
      S.radical_zero_shock(S.RADICAL_0_DERIVED_FLOOR_ROOT) == (0, True)
      and S.radical_zero_shock(S.RADICAL_0_DERIVED_FLOOR_ROOT - 1)
      == (S.RADICAL_0_DERIVED_FLOOR_ROOT - 1, False)
      and S.radical_zero_shock(-S.RADICAL_0_DERIVED_FLOOR_ROOT) == (0, True))
check("pipeline radical zero fields carried",
      all(r["radical_zero_crossed"]
          and 0 <= r["radical_zero_residual"] < S.RADICAL_0_DERIVED_FLOOR_ROOT
          for r in results))
check("pipeline journal whole",
      journal.verify_chain() == (True, -1))
results2, journal2 = S.run_pipeline(
    [S.parse_fixed(s) for s in ("1.5", "-2.25", "7", "11")])
check("pipeline bit-identical rerun",
      results == results2 and journal.seal == journal2.seal)
# Registry and envelope
check("module registry count", len(S.MODULES) == 63)
check("module registry unique",
      len(set(S.MODULES)) == len(S.MODULES))
check("envelope declared point",
      S.ENVELOPE["cone_angle_millideg"] == 16000
      and S.ENVELOPE["gap_um"] == 100
      and S.ENVELOPE["pressure_bar_max"] == 300)
check("pulse cycle", S.PULSE == (4, 6, 8, 9))
check("operator constants",
      S.CUBIC_FORCE == 27 and S.ASYM_FORCE == 11 ** 4
      and S.SYM_ANCHOR == 10 ** 4)

print(f"passed: {passed}")
print(f"failed: {len(failed)} {failed}")
raise SystemExit(1 if failed else 0)

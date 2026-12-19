import sys, copy
sys.path.insert(0, "/home/hatch/workspace/your_files/axial-logos-omega-executive-summary/.src")
from modules import *

N = 0
def check(cond, label):
    global N
    N += 1
    if not cond:
        raise AssertionError(label)
def raises(fn, label):
    global N
    N += 1
    try:
        fn()
    except (ValueError, ZeroDivisionError, KeyError):
        return
    raise AssertionError("no raise: " + label)

# helpers / constants
check(ONE == 10**18, "ONE")
check(CG1100_K == 10 * ONE // 11, "CG1100_K exact")
check(abs(PHI - 1618033988749894848) == 0, "PHI")
check(mul_fix(ONE, ONE) == ONE, "mul identity")
check(mul_fix(-ONE, ONE) == -ONE, "mul sign")
check(mul_fix(ONE // 2, ONE // 2) == ONE // 4, "mul half")
check(div_fix(ONE, 2 * ONE) == ONE // 2, "div half")
check(div_fix(-ONE, 2 * ONE) == -ONE // 2, "div neg num")
check(div_fix(ONE, -2 * ONE) == -ONE // 2, "div neg den")
check(div_fix(-ONE, -2 * ONE) == ONE // 2, "div both neg")
raises(lambda: div_fix(ONE, 0), "div zero raises")
check(cg1100(11, 0) == 10, "cg1100 pos")
check(cg1100(-11, 0) == -10, "cg1100 symmetric neg")
check(cg1100(1, 0) == 0 and cg1100(-1, 0) == 0, "cg1100 trunc zero")
check(brake(10 * ONE, ONE) == ONE, "brake hard cap")
check(brake(-10 * ONE, ONE) == -ONE, "brake hard cap neg")
check(soft_brake(10 * ONE, ONE) > ONE, "soft brake declared exceed")
check(deviation(0, 0) == 0, "dev zero zero")
check(deviation(ONE, 0) == ONE, "dev nonzero zero target")
check(band_of(WARN) == "ACCEPTED", "warn exact accepted")
check(band_of(WARN + 1) == "WARNING_ACCEPTED", "warn+1")
check(band_of(BLOCK) == "WARNING_ACCEPTED", "block exact warning")
check(band_of(BLOCK + 1) == "QUARANTINED", "block+1")
check(valid_address("1.1/1"), "addr ok")
check(not valid_address("1..1"), "addr empty part")
check(not valid_address("01.1"), "addr leading zero")
check(not valid_address(""), "addr empty")
raises(lambda: need_int(1.0, "x"), "float rejected")
raises(lambda: need_int(True, "x"), "bool rejected")

# ledger
led = Ledger(capacity=3)
led.append("A", "P1", "1.1/1", "CALENDAR", "OK")
led.append("A", "P2", "1.1/2", "CALENDAR", "OK")
led.append("A", "P3", "1.1/3", "CALENDAR", "OK")
check(led.verify(), "ledger verify")
raises(lambda: led.append("A", "P4", "1", "CALENDAR", "OK"), "ledger exact-full then exceed")
tampered = copy.deepcopy(led); tampered.entries[1]["value"] = 99
check(not tampered.verify(), "ledger tamper caught")
deleted = copy.deepcopy(led); del deleted.entries[1]
check(not deleted.verify(), "ledger deletion caught")
malformed = copy.deepcopy(led); malformed.entries[0] = "junk"
check(not malformed.verify(), "ledger malformed clean")

# M1
m1 = ShadowCoreSection1()
check(m1.ingest("A", "1.1/1", {"doc": "invoice"}, pinned=True)["zone"] == "ROULETTE", "m1 pinned roulette")
check(m1.ingest("B", "1.1/2", {"note": "x"}, priority=0)["zone"] == "CALENDAR", "m1 calendar")
check(m1.extract(address_prefix="1.1/") == ["A", "B"], "m1 extract prefix")
check(m1.extract(keyword="INVOICE") == ["A"], "m1 extract keyword")
check(m1.revive("B") and m1.zone_of("B") == "ROULETTE", "m1 revive")
check(not m1.revive("A"), "m1 revive roulette refused")
raises(lambda: m1.ingest("A", "1.1/9", {}), "m1 duplicate")
raises(lambda: m1.ingest("C", "1.1/9", {}, p_start="PSTART"), "m1 marker enforced")
raises(lambda: m1.ingest("C", "bad addr", {}), "m1 address")

# M2
m2 = HierarchicalUnforgettingStore()
m2.pack_and_store("P-01", "1.1/1", {"invoice": "INV-1"})
m2.pack_and_store("P-02", "1.1/2", {"invoice": "INV-2"})
m2.pack_and_store("P-03", "1.1/1/1", {"note": "urgent"})
check(m2.extract("1.1/1") == ["P-01", "P-03"], "m2 hierarchy")
check(m2.extract(seq_from=2, seq_to=2) == ["P-02"], "m2 seq window")
check(m2.extract(keyword="urgent") == ["P-03"], "m2 keyword")
raises(lambda: m2.pack_and_store("P-04", "1.1/4", {}, p_end="PEND"), "m2 marker")

# M3
m3 = RouletteCalendarEngine(eviction_threshold=2 * ONE, max_roulette_unlocked=2)
check(m3.register("L", "1.1/1", base_priority=ONE, locked=True) == "ROULETTE", "m3 locked")
check(m3.register("U", "1.1/2", base_priority=22 * ONE // 10) == "ROULETTE", "m3 above thr")
check(m3.register("C", "1.1/3", base_priority=ONE) == "CALENDAR", "m3 below thr")
moved = m3.advance(30)
check("U" in moved and m3.zone_of("U") == "CALENDAR", "m3 fixed decay migration")
check(m3.zone_of("L") == "ROULETTE", "m3 locked stays")
check(m3.revive("U", pin_lock=True) and m3.zone_of("U") == "ROULETTE", "m3 revive pin")
raises(lambda: m3.advance(-1), "m3 negative ticks")
raises(lambda: m3.register("X", "1", base_priority=1.5), "m3 float priority")

# M4
m4 = ShadowCoreGateEngine()
check(m4.evaluate("I1", "1.1/1", lambda: (True, "D1"), lambda: (True, "D1"), 2 * ONE // 100)["disposition"] == "ACCEPTED", "m4 accepted")
check(m4.evaluate("I2", "1.1/1", lambda: (True, "D2"), lambda: (True, "D2"), WARN)["disposition"] == "ACCEPTED", "m4 warn exact")
check(m4.evaluate("I3", "1.1/1", lambda: (True, "D3"), lambda: (True, "D3"), WARN + 1)["disposition"] == "WARNING_ACCEPTED", "m4 warn+1")
check(m4.evaluate("I4", "1.1/1", lambda: (True, "D4"), lambda: (True, "D4"), BLOCK)["disposition"] == "WARNING_ACCEPTED", "m4 block exact")
check(m4.evaluate("I5", "1.1/1", lambda: (True, "D5"), lambda: (True, "D5"), BLOCK + 1)["disposition"] == "QUARANTINED", "m4 block+1")
check(m4.evaluate("I6", "1.1/1", lambda: (True, "A"), lambda: (True, "B"), 0)["disposition"] == "QUARANTINED", "m4 dual mismatch")
check(m4.evaluate("I7", "1.1/1", lambda: (False, "A"), lambda: (True, "A"), 0)["reasons"] == ("check_a_failed",), "m4 check a named")
raises(lambda: m4.evaluate("I8", "1", lambda: (True, 1), lambda: (True, 1), -1), "m4 negative dev")

# M5
m5 = DeterministicCalcEngine()
check(m5.evaluate("C1", "1.1/1", 103 * ONE, 100 * ONE)["band"] == "NOMINAL", "m5 nominal")
check(m5.evaluate("C2", "1.1/1", 140 * ONE, 100 * ONE)["band"] == "BREACH", "m5 breach")
check(m5.evaluate("C3", "1.1/1", 105 * ONE, 100 * ONE)["band"] == "NOMINAL", "m5 warn exact")
check(m5.evaluate("C4", "1.1/1", 0, 0)["deviation"] == 0, "m5 zero zero")
check(m5.evaluate("C5", "1.1/1", ONE, 0)["band"] == "BREACH", "m5 zero target")
check(not m5.evaluate("C6", "1", ONE, ONE, path_b=lambda o, e: (True, o + 1))["dual_converged"], "m5 dual divergence")
raises(lambda: m5.evaluate("C7", "1", 1.0, ONE), "m5 float rejected")

# M6
m6 = LogosBaseLayer()
check(m6.process("J1", "1.1/1", 100 * ONE, 100 * ONE, pinned=True)["zone"] == "ROULETTE", "m6 roulette")
check(m6.process("J2", "1.1/2", 150 * ONE, 100 * ONE)["zone"] == "QUARANTINE", "m6 quarantine")
check(m6.process("J2R", "1.1/2", 100 * ONE, 100 * ONE, supersedes="J2")["disposition"] == "ACCEPTED", "m6 revision")
check(m6.zone_of("J2") == "CALENDAR", "m6 released by revision")
check(m6.extract("1.1/") == ["J1", "J2", "J2R"], "m6 extract")
raises(lambda: m6.process("J3", "1", ONE, ONE, supersedes="J1"), "m6 revision non-quarantined")

# M7
adj, res = enforce_equilibrium_l0([3 * ONE, -ONE, 2 * ONE, ONE])
check(res == 0 and sum(adj) == 0, "m7 L0 exact")
check(enforce_equilibrium_l0([]) == ([], 0), "m7 empty")
mem = O333GeometricMemory()
a1 = mem.ingest(ONE); check(mem.count == 1, "m7 o333 count")
check(is_int(mem.golden_bracket_anchor(0)), "m7 anchor untouched")
tick = DeterministicTickEngine(seed=2 * ONE)
check(tick.state_at_tick(10000) == DeterministicTickEngine(2 * ONE).state_at_tick(10000), "m7 tick deterministic")
raises(lambda: tick.state_at_tick(-1), "m7 negative tick")
twin = ShadowTwin(tolerance=ONE)
v, engaged = twin.verify_and_brake(10 * ONE, 0)
check(engaged and twin.brake_activations == 1, "m7 twin brake")
v, engaged = twin.verify_and_brake(ONE, ONE)
check(not engaged, "m7 twin agree")
trap = StructuralTrapCore()
r1 = trap.engage(5 * ONE); r2 = trap.engage(-5 * ONE)
check(r1["trapped_signature"] == r2["trapped_signature"] == -3 * ONE, "m7 trap locks first")
check(set(protocol_4_6_8_9(ONE)) == {"4_cfa_alignment", "6_quandt_filter", "8_hml_anchor", "9_dual_seal"}, "m7 protocol keys")
check(scu_measure_and_water_ball(2 * ONE, 2 * ONE)["xy_coupling"] == 4 * ONE, "m7 scu coupling once")
check(mpnu_verdict_33(3 * ONE, 3 * ONE)["verdict"] == 33, "m7 mpnu coherent")
check(mpnu_verdict_33(3 * ONE, -3 * ONE)["verdict"] == -33, "m7 mpnu antisym")
triad = FieldTriadState(ONE, 0, 0)
triad.apply_step(2 * ONE)
check(triad.hopa_mitica_return() and (triad.static_field, triad.arrow_x, triad.fragmented_y) == (ONE, 0, 0), "m7 triad exact return")
check(not triad.hopa_mitica_return(), "m7 triad empty return")
check(digital_root_9(0) == 0 and digital_root_9(99) == 9 and digital_root_9(44) == 8, "m7 digital root")
shield = LogosShieldConverter()
out = shield.absorb_impact(50 * ONE)
check(out["dual_verified"], "m7 shield dual can pass")
check(out["ballast"] <= LogosShieldConverter.BALLAST_CAP, "m7 ballast capped")

# M8
omega = AxialLogosOmegaKernel()
check(is_int(omega.pulse(2 * ONE)) and omega.cycles == 1, "m8 omega pulse")
train = NeuralTrainSDHM()
flows = train.step(3 * ONE, ONE)
check(flows["net_flow"] == flows["cw_flow"] - flows["ccw_flow"], "m8 net flow")
cfa = CranklessCFA(stages=4)
check(len(cfa.propagate(ONE)) == 4, "m8 cfa stages")
raises(lambda: CranklessCFA(stages=0), "m8 cfa zero stages")
check(endro_scan([ONE], [2 * ONE], tolerance=ONE)["coherent"], "m8 scan exact tol")
check(not endro_scan([ONE], [2 * ONE + 1], tolerance=ONE)["coherent"], "m8 scan tol+1")
raises(lambda: endro_scan([ONE], [ONE, ONE]), "m8 scan dims")
grid = MacroGridSCU([4 * ONE, -2 * ONE, 3 * ONE, -ONE])
nodes, residual = grid.balance_grid()
check(residual == 0 and sum(nodes) == 0, "m8 grid L0")
check(is_int(aero_axial_logos_step(ONE, -ONE // 2, ONE // 2)["harmonic_lift"]), "m8 aero")
check(axial_logos_quantum_phase(2 * ONE, 42) == axial_logos_quantum_phase(2 * ONE, 42), "m8 phase deterministic")
raises(lambda: axial_logos_quantum_phase(ONE, -1), "m8 phase negative")
check(logos_dual_x1_genomic_signature([1, 3, 2, 4]) == logos_dual_x1_genomic_signature([1, 3, 2, 4]), "m8 genomic deterministic")
check(logos_dual_x1_genomic_signature([1, 3, 2, 4]) != logos_dual_x1_genomic_signature([4, 2, 3, 1]), "m8 genomic order matters")
reg = SovereignRegistry()
reg.register("hook", lambda x: cg1100(x))
check(is_int(reg.run("hook", ONE)), "m8 registry run")
raises(lambda: reg.run("missing", ONE), "m8 registry missing")
raises(lambda: reg.register("hook", lambda x: x), "m8 registry duplicate")

# M9
m9 = LogosClosingArchitect()
r = m9.restore_and_route("K1", "1.1/1", 100 * ONE, 102 * ONE, pinned=True)
check(r["zone"] == "ROULETTE" and r["restored"] < 102 * ONE, "m9 damped restore")
check(m9.restore_and_route("K2", "1.1/2", 100 * ONE, 200 * ONE)["zone"] == "QUARANTINE", "m9 quarantine")
before = len(m9.ledger.entries)
check(m9.read_non_destructive("K1")["observed"] == 102 * ONE, "m9 read")
check(len(m9.ledger.entries) == before, "m9 read non-mutating")
check(m9.seal() and not m9.seal(), "m9 seal once")
raises(lambda: m9.restore_and_route("K3", "1", ONE, ONE), "m9 sealed refuses")

# M10
m10 = Sections1To9AlignmentBridge()
check(m10.align_step("A1", "1.1/1", 100 * ONE, 100 * ONE, pinned=True)["zone"] == "ROULETTE", "m10 roulette")
check(m10.align_step("A2", "1.1/2", 200 * ONE, 100 * ONE)["zone"] == "QUARANTINE", "m10 quarantine")
check(m10.extract_non_destructive("1.1/") == ["A1", "A2"], "m10 extract")

# M11 host invariance
def run_kernel(host):
    k = PortableWorkflowKernel("accounting", host_mode=host)
    k.add_rule(lambda p: p["value"] > 0)
    return [k.process_step("W1", "1.1/1", 100 * ONE, 100 * ONE)["disposition"],
            k.process_step("W2", "1.1/2", -ONE, 100 * ONE)["disposition"]]
check(run_kernel("subscription") == run_kernel("dedicated_server"), "m11 host invariant")
check(run_kernel("subscription") == ["ACCEPTED", "QUARANTINED"], "m11 rule quarantine")

# M12
check(op_frana(ONE, ONE) == -ONE, "m12 wrap declared")
check(step_chain(0, CORE_OPERATORS) == MIDPOINT, "m12 chain zero")
ok, verdict = verdict_o333(0, 0)
check(is_int(verdict), "m12 verdict int")
m12 = BoundArchitectureEssence()
out = m12.bind_packet("B1", "1.1/1", MIDPOINT, 0, 0)
check(out["xor_diff"] == 0, "m12 parity at midpoint")
out2 = m12.bind_packet("B2", "1.1/2", MIDPOINT, 100 * ONE, 0)
check(out2["status"] == "RECTIFIED_ONCE" and m12.rectified_count == 1, "m12 rectified once")
raises(lambda: m12.bind_packet("B3", "1", MIDPOINT, 0, 0, p_start="PSTART"), "m12 marker")

# M13
aligned, agreed = geometric_brake_dual([12 * ONE, -4 * ONE, 8 * ONE, -16 * ONE])
check(sum(aligned) == 0, "m13 zero sum")
aligned2, agreed2 = geometric_brake_dual([ONE, 0, 0])
check(sum(aligned2) == 0, "m13 remainder zero sum")
check(geometric_brake_dual([]) == ([], True), "m13 empty")
m13 = LogosDualIndustrialKernel()
r1 = m13.run_packet("PKT-01", "1.1/1", "accounting", [12 * ONE, -4 * ONE, 8 * ONE, -16 * ONE], pinned=True)
check(sum(r1["aligned_values"]) == 0, "m13 packet zero sum")
r2 = m13.run_packet("PKT-02", "1.1/2", "governance", [5 * ONE, -2 * ONE, 9 * ONE, -12 * ONE])
check(r2["disposition"] in ("COHERENT_L0", "SHADOW_RECTIFIED", "QUARANTINED"), "m13 disposition named")
check(m13.ledger.verify(), "m13 ledger chain")
raises(lambda: m13.run_packet("X", "1", "d", []), "m13 empty values")
raises(lambda: m13.run_packet("X", "1", "d", [1.5]), "m13 float value")

# M14
demo = DemoEngine()
check(demo.process("PKT-001", "1.1/1", 100 * ONE, 100 * ONE, pinned=True)["zone"] == "ROULETTE", "m14 perfect")
check(demo.process("PKT-002", "1.1/2", 110 * ONE, 100 * ONE)["disposition"] == "WARNING_ACCEPTED", "m14 warning")
check(demo.process("PKT-003", "1.1/3", 150 * ONE, 100 * ONE)["zone"] == "QUARANTINE", "m14 quarantine")
check(demo.process("PKT-004", "1.1/4", 105 * ONE, 100 * ONE)["disposition"] == "ACCEPTED", "m14 warn exact")

# M15
mem15 = MemoryEngine()
mem15.ingest("PKT-001", "1.1/1", {"data": "A"}, zone="CALENDAR")
mem15.ingest("PKT-002", "1.1/2", {"data": "B"}, zone="ROULETTE")
check(mem15.revive("PKT-001") and mem15.zone_of("PKT-001") == "ROULETTE", "m15 revive")
check([a[1] for a in mem15.audit("PKT-001")] == ["INGEST", "REVIVE"], "m15 audit keeps history")
check(not mem15.revive("PKT-002"), "m15 revive roulette refused")
raises(lambda: mem15.ingest("PKT-003", "1", {}, zone="NOWHERE"), "m15 bad zone")

# M16 integrated operators
check(operator_12(ONE)["passed"], "op12 high coherence passes")
check(not operator_12(ONE // 2)["passed"], "op12 middling fails")
check(operator_12(11 * ONE // 12)["passed"], "op12 exact threshold")
check(not operator_12(11 * ONE // 12 - 1)["passed"], "op12 threshold-1")
check(rectangle_operator(7 * ONE, 8 * ONE)["contained"], "rectangle exact limits")
check(not rectangle_operator(7 * ONE + 1, 8 * ONE)["contained"], "rectangle base+1")
check(not rectangle_operator(7 * ONE, 8 * ONE + 1)["contained"], "rectangle lateral+1")
bal = Ballast(cap=4 * ONE)
check(bal.absorb(4 * ONE)["full"], "ballast exact full")
check(bal.absorb(ONE)["overflow"] == ONE, "ballast overflow reported")
raises(lambda: bal.absorb(-1), "ballast negative")
resp = HexagonalRespiration()
phases = [resp.advance()["phase"] for _ in range(6)]
check(phases[-1] == "INHALE" and resp.cycles == 1, "respiration full cycle")
check(resp.advance(expected="EXPAND")["break_detected"], "respiration break detected")
zombie = ZombieCorrector()
check(zombie.correct("Z1", "1.1/1", 200 * ONE, 100 * ONE)["disposition"] == "RECTIFIED_ONCE", "zombie first correction")
check(zombie.correct("Z1", "1.1/1", 200 * ONE, 100 * ONE)["disposition"] == "QUARANTINED", "zombie second quarantines")
gate = operator_13_convergence_gate(True, rectangle_operator(0, 0), operator_12(ONE), {"overflow": 0}, True, True)
check(gate["converged"] and gate["failures"] == (), "op13 all pass")
gate2 = operator_13_convergence_gate(False, rectangle_operator(99 * ONE, 0), operator_12(0), {"overflow": 1}, False, False)
check(not gate2["converged"] and len(gate2["failures"]) == 6, "op13 each failure named")

# M17 consolidated
eng = ConsolidatedEngine(max_packets=3, max_roulette=1)
check(eng.submit(sealed_packet("P1", "1.1/1", 100 * ONE, 100 * ONE, priority=ONE, pinned=True))["zone"] == "ROULETTE", "m17 roulette")
check(eng.submit(sealed_packet("P2", "1.1/2", 110 * ONE, 100 * ONE))["disposition"] == "WARNING_ACCEPTED", "m17 warning")
check(eng.submit(sealed_packet("P3", "1.1/3", 150 * ONE, 100 * ONE))["zone"] == "QUARANTINE", "m17 quarantine exact-full capacity")
check(eng.submit(sealed_packet("P4", "1.1/4", ONE, ONE))["reasons"] == ("capacity_exceeded",), "m17 capacity exceeded")
check(eng.submit(sealed_packet("P1", "1.1/1", ONE, ONE))["reasons"] == ("duplicate_packet",), "m17 duplicate")
eng2 = ConsolidatedEngine()
forged = sealed_packet("F1", "1.1/1", 100 * ONE, 100 * ONE); forged["value"] = 999 * ONE
check(eng2.submit(forged)["reasons"][0] == "seal_mismatch", "m17 forged seal caught")
bad_frame = sealed_packet("F2", "1.1/2", ONE, ONE); bad_frame["p_start"] = "PSTART"
check("bad_frame_markers" in eng2.submit(bad_frame)["reasons"], "m17 forged frame caught")
float_pkt = sealed_packet("F3", "1.1/3", ONE, ONE); float_pkt["value"] = 1.0
check("non_integer_value" in eng2.submit(float_pkt)["reasons"], "m17 float rejected")
bool_pkt = sealed_packet("F4", "1.1/4", ONE, ONE); bool_pkt["value"] = True
check("non_integer_value" in eng2.submit(bool_pkt)["reasons"], "m17 bool rejected")
check(eng2.release_quarantine("F1")["disposition"] == "REJECTED", "m17 direct release refused")
check(eng2.submit(sealed_packet("F1R", "1.1/1", 100 * ONE, 100 * ONE), supersedes="F1")["disposition"] == "ACCEPTED", "m17 revision accepted")
check(eng2.zone_of("F1") == "CALENDAR", "m17 released by revision")
check(eng2.revive("F1")["disposition"] == "REVIVED", "m17 revive calendar")
check(eng2.revive("F2")["disposition"] == "REJECTED", "m17 quarantine cannot revive")
check(eng2.ledger.verify(), "m17 chain valid")
check(eng2.submit(sealed_packet("Z1", "2.1/1", 0, 0))["disposition"] == "ACCEPTED", "m17 zero zero")
check(eng2.submit(sealed_packet("Z2", "2.1/2", -100 * ONE, 100 * ONE))["disposition"] == "QUARANTINED", "m17 negative value")
check(eng2.submit(sealed_packet("Z3", "2.1/3", 105 * ONE, 100 * ONE))["disposition"] == "ACCEPTED", "m17 warn exact")
check(eng2.submit(sealed_packet("Z4", "2.1/4", 125 * ONE, 100 * ONE))["disposition"] == "WARNING_ACCEPTED", "m17 block exact")

# determinism verifier (Nova contribution)
packets = [sealed_packet("D1", "1.1/1", 100 * ONE, 100 * ONE, pinned=True),
           sealed_packet("D2", "1.1/2", 150 * ONE, 100 * ONE)]
verdict = DeterminismVerifier.replay(packets)
check(verdict["identical"] and verdict["divergent_at"] is None, "replay identical")

print("ALL TESTS PASSED:", N)

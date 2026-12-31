#!/usr/bin/env python3
"""Falsification suite for X2/1: each operator must change the decision."""
import x2_1_e_waste as m

checks = []
def check(name, cond):
    checks.append((name, bool(cond)))

# X2 gate removed from policy -> held lot passes: gate has real effect.
lot = m.sim_lot("F-X2")
check("x2_holds_intangible",
      m.run_gates(lot, m.POLICY, zone="certified-claim")["decision"]
      == "HOLD_X2_INTANGIBLE")
open_policy = m.X2Policy(target_zones=("certified-claim",), intangibles=())
lot2 = m.sim_lot("F-X2-OPEN")
check("x2_removal_flips", m.run_gates(lot2, open_policy,
      zone="certified-claim")["decision"] == "PASS_COND")
# Closure short-circuited would hide ghost mass; exact closure refuses.
delta, closed = m.close_balance(m.parse_scaled("1000"),
                                {"a": m.parse_scaled("999.999")})
check("ghost_mass_refused", not closed and delta == 10**15)
# Toxic profile changes route before any gate output exists.
toxic = m.sim_lot("F-TOXIC"); toxic.risk = "INVALID"
res = m.run_gates(toxic, m.POLICY)
check("risk_gate_blocks_outputs", res["outputs"] == {})
# Rework limit is a hard wall, not a label.
try:
    m.rework_loop(m.parse_scaled("50"), 4); check("k_wall", False)
except ValueError:
    check("k_wall", True)
# Leaching threshold flips decision at the declared limit.
over = m.sim_lot("F-LEACH-OVER")
check("leach_over_rejects", m.run_gates(over, m.POLICY, leach_mg_l="0.501")
      ["decision"] == "REJECT_LEACHING")
at = m.sim_lot("F-LEACH-AT")
check("leach_at_limit_passes", m.run_gates(at, m.POLICY, leach_mg_l="0.500")
      ["decision"] == "PASS_COND")
# Missing measurement is never an estimate.
missing = m.sim_lot("F-MISSING")
check("missing_not_estimated", m.run_gates(missing, m.POLICY, leach_mg_l=None)
      ["decision"] == "NOT_YET_MEASURED")
# Append-only: rewriting history breaks verification.
lot3, _ = m.run_sim_02()
check("ledger_intact", lot3.ledger.verify())
lot3.ledger.records[1]["detail"] = "silent repair"
check("ledger_tamper_caught", not lot3.ledger.verify())
# Simulations are lot-isolated: SIM-01 journal does not carry SIM-02 events.
lot1, _, _ = m.run_sim_01()
check("sim_isolation", all(r["lot"] == "LOT-SIM-01"
                           for r in lot1.ledger.records))
# Series filters multiply: four 95% retentions keep 81.45%, not 95%.
num, den = m.series_retention()
check("series_loss_real", num * 10000 // den == 8145)
# Float input is refused by name.
try:
    m.parse_scaled(0.5); check("float_named_refusal", False)
except ValueError as e:
    check("float_named_refusal", str(e) == "REJECT_TYPE_SCALE")

failed = [n for n, ok in checks if not ok]
for name, ok in checks:
    print(("PASS " if ok else "FAIL ") + name)
print(f"SUMMARY executed={len(checks)} passed={len(checks)-len(failed)} "
      f"failed={len(failed)}")
raise SystemExit(0 if not failed else 1)

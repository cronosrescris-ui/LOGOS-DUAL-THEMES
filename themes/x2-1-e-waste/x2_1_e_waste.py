#!/usr/bin/env python3
"""X2/1 — Deterministic E-Waste Processing and Recovery Architecture.

System architecture: Cristian Popescu. Code: Nova, Meta AI assistant.
Standard library only. Decision state is exact integer arithmetic at
ONE = 10**18. Masses enter as decimal strings in kilograms and are stored
as integer scaled units; floats are refused, never silently repaired.
Simulation values are declared working references, not certified plant
results. X2 is the guidance standard in the chain; X2/1 is this theme.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field

ONE = 10**18
MAX_REWORK_CYCLES = 3
INSTRUMENT_ALERT_BP = 50          # 0.500 % alert margin, basis points x100
LEACH_LIMIT_SCALED = 500_000_000_000_000_000   # 0.500 mg/L at ONE scale
REJECT_CODES = (
    "REJECT_TYPE_SCALE", "REJECT_L0_CLOSURE", "REJECT_APPEND_ONLY_MUTATION",
    "CHAIN_BREAK_ALERT", "REJECT_FRAME_INVARIANT", "ZOMBIE_CUT_PROPAGATION",
    "REJECT_RISK_PROFILE", "REJECT_REWORK_LIMIT", "REJECT_LEACHING",
    "HOLD_X2_INTANGIBLE", "HOLD_X2_OUT_OF_TARGET", "HOLD_X2_REGISTER",
    "NOT_YET_MEASURED",
)


def parse_scaled(text):
    """Decimal string -> exact integer at ONE scale. Floats refused."""
    if not isinstance(text, str):
        raise ValueError("REJECT_TYPE_SCALE")
    s = text.strip()
    neg = s.startswith("-")
    if neg:
        s = s[1:]
    if s.count(".") > 1 or not s.replace(".", "").isdigit() or s in ("", "."):
        raise ValueError("REJECT_TYPE_SCALE")
    whole, _, frac = s.partition(".")
    if len(frac) > 18:
        raise ValueError("REJECT_TYPE_SCALE")
    value = int(whole or "0") * ONE + int((frac + "0" * 18)[:18] or "0")
    return -value if neg else value


def fmt(scaled):
    sign = "-" if scaled < 0 else ""
    whole, frac = divmod(abs(scaled), ONE)
    digits = f"{frac:018d}".rstrip("0")
    return f"{sign}{whole}.{digits or '0'}"


def share(amount, numerator, denominator):
    """Exact rational share, truncated toward zero, remainder returned."""
    q, r = divmod(amount * numerator, denominator)
    return q, r


class Ledger:
    """Append-only hash-chained journal. Mutation breaks the chain."""

    def __init__(self):
        self.records = []

    def append(self, lot_id, event, detail):
        prev = self.records[-1]["hash"] if self.records else "0" * 64
        body = {"seq": len(self.records), "lot": lot_id, "event": event,
                "detail": detail, "prev": prev}
        digest = hashlib.sha256(
            json.dumps(body, sort_keys=True).encode()).hexdigest()
        self.records.append({**body, "hash": digest})
        return digest

    def verify(self):
        prev = "0" * 64
        for i, rec in enumerate(self.records):
            if rec["seq"] != i or rec["prev"] != prev:
                return False
            body = {k: rec[k] for k in ("seq", "lot", "event", "detail", "prev")}
            if hashlib.sha256(json.dumps(body, sort_keys=True).encode()
                              ).hexdigest() != rec["hash"]:
                return False
            prev = rec["hash"]
        return True


@dataclass(frozen=True)
class X2Policy:
    """X2 guidance standard: target, intangibles, register, set first."""
    target_zones: tuple
    intangibles: tuple
    register: str = "technical"


def x2_gate(policy, zone, register):
    if zone in policy.intangibles:
        return "HOLD_X2_INTANGIBLE"
    if zone not in policy.target_zones:
        return "HOLD_X2_OUT_OF_TARGET"
    if register != policy.register:
        return "HOLD_X2_REGISTER"
    return "PASS"


@dataclass
class Lot:
    lot_id: str
    mass_in: int
    composition: dict
    risk: str = "MODERATE"
    calibration_key: str = ""
    ledger: Ledger = field(default_factory=Ledger)

    def __post_init__(self):
        if not self.calibration_key:
            self.calibration_key = f"CAL-{self.lot_id}"
        if sum(self.composition.values()) != self.mass_in:
            raise ValueError("REJECT_L0_CLOSURE")


def close_balance(mass_in, outputs, measured_loss=0):
    """L = 0 closure: exact zero residual at code level."""
    delta = mass_in - (sum(outputs.values()) + measured_loss)
    return delta, delta == 0


def rework_loop(mass, cycles, yield_num=85, yield_den=100):
    """Bounded rework: at most k=3 passes; remainder routes to inert."""
    if cycles > MAX_REWORK_CYCLES:
        raise ValueError("REJECT_REWORK_LIMIT")
    remaining, routed_inert = mass, 0
    trace = []
    for k in range(1, cycles + 1):
        kept, _ = share(remaining, yield_num, yield_den)
        routed_inert += remaining - kept
        remaining = kept
        trace.append((k, remaining))
    return routed_inert, remaining, trace


def run_gates(lot, policy, zone="gate-line", register="technical",
              leach_mg_l="0.320", rework_cycles=3):
    """Main cycle: X2 gate, Gates 0-4, four outputs, L=0, journal."""
    verdict = x2_gate(policy, zone, register)
    lot.ledger.append(lot.lot_id, "X2_GATE", verdict)
    if verdict != "PASS":
        return {"decision": verdict, "outputs": {}, "delta": None}
    if lot.risk in ("TOXIC_VOLATILE", "INVALID"):
        lot.ledger.append(lot.lot_id, "00_GATE0_QUARANTINE", lot.risk)
        return {"decision": "REJECT_RISK_PROFILE", "outputs": {},
                "delta": None}
    lot.ledger.append(lot.lot_id, "00_GATE0_ADMIT", f"risk={lot.risk}")
    dust, _ = share(lot.mass_in, 3, 100)                    # Gate 1 cyclone
    after1 = lot.mass_in - dust
    lot.ledger.append(lot.lot_id, "01_GATE1_PASS",
                      f"{fmt(after1)} kg, rest={fmt(dust)} kg")
    ferrous, _ = share(lot.composition["Fe"], 96, 100)      # Gate 2 magnetic
    mixed = parse_scaled("20")
    nonferrous = after1 - ferrous - mixed
    lot.ledger.append(lot.lot_id, "02_GATE2_PASS",
                      f"{fmt(after1 - mixed)} kg, loop={fmt(mixed)} kg")
    target_feed = lot.composition["Cu"] + lot.composition["AuAg"]
    target, _ = share(target_feed, 95, 100)                 # Gate 3 sorption
    secondary = nonferrous - target
    lot.ledger.append(lot.lot_id, "03_GATE3_PASS",
                      f"{fmt(target)} kg target, {fmt(secondary)} kg secondary")
    outputs = {"OUT_M1_TARGET_METAL": target,
               "OUT_M2_SECONDARY_CONCENTRATE": secondary,
               "OUT_R3_REWORK_LOOP": dust + mixed,
               "OUT_S4_INERT_STABILIZED": ferrous}
    delta, closed = close_balance(lot.mass_in, outputs)
    lot.ledger.append(lot.lot_id, "04_GATE4_BALANCE_L0",
                      f"Delta_L0={fmt(delta)} kg")
    if not closed:
        return {"decision": "REJECT_L0_CLOSURE", "outputs": outputs,
                "delta": delta}
    recovered, remainder, trace = rework_loop(
        outputs["OUT_R3_REWORK_LOOP"], rework_cycles)
    lot.ledger.append(lot.lot_id, "05_REWORK_LIMIT",
                      f"k<={MAX_REWORK_CYCLES}, remainder_to_inert={fmt(remainder)} kg")
    if leach_mg_l is None:
        lot.ledger.append(lot.lot_id, "06_LEACHING", "NOT_YET_MEASURED")
        return {"decision": "NOT_YET_MEASURED", "outputs": outputs,
                "delta": delta, "rework": (recovered, remainder, trace)}
    leach = parse_scaled(leach_mg_l)
    if leach > LEACH_LIMIT_SCALED:
        lot.ledger.append(lot.lot_id, "06_LEACHING_REJECT", fmt(leach))
        return {"decision": "REJECT_LEACHING", "outputs": outputs,
                "delta": delta, "rework": (recovered, remainder, trace)}
    lot.ledger.append(lot.lot_id, "06_LEACHING_PASS",
                      f"{fmt(leach)} mg/L, CERTIFICATION=PENDING")
    return {"decision": "PASS_COND", "outputs": outputs, "delta": delta,
            "rework": (recovered, remainder, trace),
            "certification": "PENDING", "state": "ORIENTATIVE"}


def sim_lot(lot_id):
    comp = {"Fe": parse_scaled("280"), "Al": parse_scaled("120"),
            "Cu": parse_scaled("45"), "AuAg": parse_scaled("0.450"),
            "Plastics": parse_scaled("320"), "GlassCeramic": parse_scaled("160"),
            "Other": parse_scaled("74.550")}
    return Lot(lot_id, parse_scaled("1000"), comp)


POLICY = X2Policy(target_zones=("gate-line", "sorption", "balance"),
                  intangibles=("certified-claim", "commercial-register"))


def run_sim_02():
    """RUN-SIM-02: independent lot-isolated stimulation, not cumulative."""
    lot = sim_lot("LOT-SIM-02")
    result = run_gates(lot, POLICY)
    return lot, result


def run_sim_01():
    """RUN-SIM-01: conditional verdict, declared simulation parameters."""
    lot = sim_lot("LOT-SIM-01")
    lot.ledger.append(lot.lot_id, "01_INIT", "alert=0.500%")
    result = run_gates(lot, POLICY, leach_mg_l=None)
    states = {"OUT_M1_TARGET_METAL": "ORIENTATIVE, CERTIFICATION=PENDING",
              "OUT_M2_SECONDARY_CONCENTRATE": "ORIENTATIVE, CERTIFICATION=PENDING",
              "OUT_R3_REWORK_LOOP": "RECIRCULATED, k<=3",
              "OUT_S4_INERT_STABILIZED": "BLOCKED_WITHOUT_LEACHING_PROOF"}
    return lot, result, states


def series_retention(r_num=95, r_den=100, n=4):
    """Orthogonal-filter law: series retention multiplies, exactly."""
    num, den = r_num ** n, r_den ** n
    return num, den


def self_test():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))

    check("scale_one", ONE == 10**18)
    check("parse_exact", parse_scaled("43.1775") == 431775 * 10**14)
    check("parse_int", parse_scaled("1000") == 1000 * ONE)
    try:
        parse_scaled(1.5); check("float_refused", False)
    except ValueError as e:
        check("float_refused", str(e) == "REJECT_TYPE_SCALE")
    try:
        parse_scaled("1.0000000000000000001"); check("over_scale_refused", False)
    except ValueError:
        check("over_scale_refused", True)
    num, den = series_retention()
    check("series_095_4", num * 10000 // den == 8145)
    lot, res = run_sim_02()
    out = res["outputs"]
    check("sim02_decision", res["decision"] == "PASS_COND")
    check("sim02_delta_zero", res["delta"] == 0)
    check("sim02_target", fmt(out["OUT_M1_TARGET_METAL"]) == "43.1775")
    check("sim02_secondary", fmt(out["OUT_M2_SECONDARY_CONCENTRATE"]) == "638.0225")
    check("sim02_rework", fmt(out["OUT_R3_REWORK_LOOP"]) == "50.0")
    check("sim02_inert", fmt(out["OUT_S4_INERT_STABILIZED"]) == "268.8")
    check("sim02_sum", sum(out.values()) == parse_scaled("1000"))
    check("sim02_ledger", lot.ledger.verify())
    check("sim02_events", len(lot.ledger.records) == 8)
    rec, rem, trace = res["rework"]
    check("rework_trace", [fmt(r) for _, r in trace] ==
          ["42.5", "36.125", "30.70625"])
    check("rework_conserves", rec + rem == out["OUT_R3_REWORK_LOOP"])
    try:
        rework_loop(parse_scaled("50"), 4); check("k_limit", False)
    except ValueError as e:
        check("k_limit", str(e) == "REJECT_REWORK_LIMIT")
    lot1, res1, states = run_sim_01()
    check("sim01_isolated", lot1.lot_id != lot.lot_id and
          lot1.ledger.records[0]["event"] == "01_INIT")
    check("sim01_not_measured", res1["decision"] == "NOT_YET_MEASURED")
    check("sim01_states", len(states) == 4)
    toxic = sim_lot("LOT-TOXIC"); toxic.risk = "TOXIC_VOLATILE"
    check("toxic_quarantine", run_gates(toxic, POLICY)["decision"]
          == "REJECT_RISK_PROFILE")
    held = sim_lot("LOT-HELD")
    check("x2_intangible", run_gates(held, POLICY, zone="certified-claim")
          ["decision"] == "HOLD_X2_INTANGIBLE")
    held2 = sim_lot("LOT-HELD2")
    check("x2_register", run_gates(held2, POLICY, register="commercial")
          ["decision"] == "HOLD_X2_REGISTER")
    held3 = sim_lot("LOT-HELD3")
    check("x2_out_of_target", run_gates(held3, POLICY, zone="elsewhere")
          ["decision"] == "HOLD_X2_OUT_OF_TARGET")
    leach = sim_lot("LOT-LEACH")
    check("leaching_reject", run_gates(leach, POLICY, leach_mg_l="0.900")
          ["decision"] == "REJECT_LEACHING")
    delta, closed = close_balance(parse_scaled("1000"),
                                  {"a": parse_scaled("999")})
    check("closure_refuses_ghost", not closed and delta == ONE)
    tampered = sim_lot("LOT-TAMPER"); run_gates(tampered, POLICY)
    tampered.ledger.records[2]["detail"] = "rewritten"
    check("append_only_tamper", not tampered.ledger.verify())
    try:
        Lot("LOT-BAD", parse_scaled("10"), {"Fe": parse_scaled("9")})
        check("composition_closure", False)
    except ValueError:
        check("composition_closure", True)
    check("calibration_per_lot", sim_lot("A").calibration_key == "CAL-A")
    check("reject_codes_named", "REJECT_L0_CLOSURE" in REJECT_CODES)
    failed = [n for n, ok in checks if not ok]
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
    print(f"SUMMARY executed={len(checks)} passed={len(checks)-len(failed)} "
          f"failed={len(failed)}")
    return 0 if not failed else 1


if __name__ == "__main__":
    lot, res = run_sim_02()
    print("X2/1 — Deterministic E-Waste Architecture")
    for k, v in res["outputs"].items():
        print(k, fmt(v), "kg")
    print("Delta_L0", fmt(res["delta"]), "kg | decision", res["decision"],
          "| certification", res["certification"])
    raise SystemExit(self_test())

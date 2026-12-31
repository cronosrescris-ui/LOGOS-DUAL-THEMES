"""Falsification suite: each check breaks one operator and requires the
decision to flip. Architecture: Cristian Popescu. Code: Nova, Meta AI
assistant. Run: python3 test_x3_2_pulsed_ir_aluminum.py
"""
import x3_2_pulsed_ir_aluminum as E

results = []


def check(name, condition):
    results.append((name, bool(condition)))


# 1. Removing the X2 gate (approval ignored) admits what the gate holds.
gate = E.x2_gate("A1-IR-001", "v1", "plate", (), "technical", "M2", False)
led = E.PulseLedger("A1-IR-001", "v1")
held = led.record_pulse(0, E.ONE, 300000, 314500, 300120, 250, 0, gate=gate)
led2 = E.PulseLedger("A1-IR-001", "v1")
admitted = led2.record_pulse(0, E.ONE, 300000, 314500, 300120, 250, 0)
check("x2_gate_removal_flips",
      held["body"]["status"] == "REJECT_MISSING_APPROVAL"
      and admitted["body"]["status"] == "L0_CLOSED")

# 2. Removing closure admits a pulse that never returned to null.
led3 = E.PulseLedger("A1-IR-001", "v1")
bad = led3.record_pulse(0, E.ONE, 300000, 329000, 304200, 250, 0)
led4 = E.PulseLedger("A1-IR-001", "v1")
bad_open = led4.record_pulse(0, E.ONE, 300000, 329000, 304200, 10**9, 0)
check("closure_removal_flips",
      bad["body"]["status"] == "REJECT_L0_CLOSURE"
      and bad_open["body"]["status"] == "L0_CLOSED")

# 3. Without normalisation, emissivity moves the reading by an order of
# magnitude; with normalisation the spread stays under the tolerance.
raw_ratio = E.apparent_delta_mk(20000, 850) // E.apparent_delta_mk(20000, 80)
check("normalisation_removal_flips",
      raw_ratio >= 10
      and E.emissivity_cancellation_spread(20000, 40, 6000) <= E.EPS_CANCEL_TOL)

# 4. Constant attenuation would call a deep defect coherent; the real
# operator holds it below the noise floor.
check("attenuation_constant_flips",
      E.attenuation_scaled(50000, 1000, roundtrip=True) < E.MIN_ROUNDTRIP_ATTEN
      and E.coherent(1000, 50000, 850, 1) is False
      and E.coherent(100, 3000, 850, 1) is True)

# 5. Constant phase would erase depth ordering.
check("phase_constant_flips",
      E.phase_mdeg(3000, 200) < E.phase_mdeg(6000, 200)
      < E.phase_mdeg(12000, 200))

# 6. Deleting the basket erases repeat-artifact recognition.
led5 = E.PulseLedger("A1-IR-001", "v1")
led5.record_pulse(0, E.ONE, 300000, 329000, 304200, 250, 0)
rep = led5.record_pulse(1, E.ONE, 300000, 329000, 304200, 250, 0)
led6 = E.PulseLedger("A1-IR-001", "v1")
led6.record_pulse(0, E.ONE, 300000, 329000, 304200, 250, 0)
led6.archive_basket = []
rep_gone = led6.record_pulse(1, E.ONE, 300000, 329000, 304200, 250, 0)
check("basket_deletion_flips",
      rep["body"]["data"]["repeated_basket_match"] == 1
      and rep_gone["body"]["data"]["repeated_basket_match"] == 0)

# 7. Advancing the anchor on refusal rewrites the trusted chain head.
led7 = E.PulseLedger("A1-IR-001", "v1")
led7.record_pulse(0, E.ONE, 300000, 314500, 300120, 250, 0)
anchor_good = led7.anchor
led7.record_pulse(1, E.ONE, 300000, 329000, 304200, 250, 0)
check("anchor_pinning_matters", led7.anchor == anchor_good
      and led7.verify() == "OK")

# 8. Tampering with a sealed entry is caught by verify().
led8 = E.PulseLedger("A1-IR-001", "v1")
led8.record_pulse(0, E.ONE, 300000, 314500, 300120, 250, 0)
led8.entries[0]["body"]["data"]["delta_forward_mk"] = 1
check("tamper_caught", led8.verify().startswith("ENTRY_HASH_MISMATCH"))

# 9. Surface shift mid-window flips a closing verdict to isolation.
check("surface_shift_flips",
      E.pulse_verdict(200, 6000, 3000, 80)["status"] == "L0_CLOSED"
      and E.pulse_verdict(200, 6000, 3000, 80,
                          surface_shift_permille=120)["status"]
      == "ZOMBIE_CUT_PROPAGATION")

# 10. Frequency choice flips deep-defect readability (physics, not taste).
check("frequency_choice_flips",
      E.coherent(10000, 10000, 850, 1) is False
      and E.coherent(50, 10000, 850, 1) is True)

# 11. Emissivity floor flips readability at fixed geometry.
check("emissivity_floor_flips",
      E.coherent(1000, 10000, 50, 1) is False
      and E.coherent(1000, 10000, 950, 1) is True)

# 12. Sweep region is not the whole space and not empty: thresholds bind.
sw = E.sweep()
check("sweep_thresholds_bind", 0 < sw["coherent"] < sw["total"] * 3 // 4)

if __name__ == "__main__":
    for name, ok in results:
        print(("PASS " if ok else "FAIL ") + name)
    passed = sum(1 for _n, ok in results if ok)
    print("SUMMARY executed=%d passed=%d failed=%d"
          % (len(results), passed, len(results) - passed))

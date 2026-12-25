"""Mass correlation sweep for A1 anchor — deterministic, integer only.

System architecture and structure: Cristian Popescu
Code: Nova, Meta AI assistant (principal code partner)
Earlier contributions recognised: Gemini and DeepSeek

Declared addition by Nova: the sweep space and its encodings.
Space = 7 operators x 2 directions x 4 pulse positions x 2 cadence
states x 4 axis kinds x 3 frame deltas (-1/0/+1) x 2 quarantine
states x 5 value kinds x 5 seq kinds. Every variant is classified by
the engine's admit_check priority order, so coherent + nominal
refusals partition the space and sum exactly to the total.
Writes sweep-output.json beside this file.
"""

import hashlib
import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import a1_anchor_engine as e


def run_sweep():
    counts = {}
    per_operator = {}
    per_pulse = {}
    total = 0
    space = itertools.product(
        range(len(e.OPERATOR_CYCLE)),   # operator
        (0, 1),                          # direction FORWARD/REVERSE
        range(4),                        # pulse position in 4-6-8-9
        (0, 1),                          # cadence_state
        e.AXIS_KINDS,                    # axis
        (-1, 0, 1),                      # frame delta
        (0, 1),                          # quarantine
        e.VALUE_KINDS,                   # value kind
        e.SEQ_KINDS,                     # seq kind
    )
    for op, direction, pulse, cadence, axis, fdelta, quar, vkind, skind \
            in space:
        verdict = e.classify_variant(op, direction, pulse, cadence, axis,
                                     fdelta, quar, vkind, skind)
        code = verdict["code"]
        counts[code] = counts.get(code, 0) + 1
        per_operator.setdefault(verdict["operator"], {})
        per_operator[verdict["operator"]][code] = \
            per_operator[verdict["operator"]].get(code, 0) + 1
        key = str(verdict["pulse_phase"])
        per_pulse.setdefault(key, {})
        per_pulse[key][code] = per_pulse[key].get(code, 0) + 1
        total += 1

    coherent = counts.get(e.COHERENT, 0)
    refusals = {k: v for k, v in sorted(counts.items()) if k != e.COHERENT}
    assert coherent + sum(refusals.values()) == total, "partition must sum"

    # determinism anchors from the industrial path, same input thrice
    anchors = []
    for _ in range(3):
        led = e.IndustrialLedger()
        led.submit(300000000000000000, 49)
        led.submit(300000000000000000, 50)
        anchors.append(led.fingerprint())
    assert anchors[0] == anchors[1] == anchors[2]

    result = {
        "theme": "A1 Complete Architecture Anchor & Stress Test",
        "architecture": "Cristian Popescu",
        "code": "Nova, Meta AI assistant",
        "recognised": ["Gemini", "DeepSeek"],
        "space": {
            "operators": len(e.OPERATOR_CYCLE),
            "directions": 2,
            "pulse_positions": 4,
            "cadence_states": 2,
            "axis_kinds": list(e.AXIS_KINDS),
            "frame_deltas": [-1, 0, 1],
            "quarantine_states": 2,
            "value_kinds": list(e.VALUE_KINDS),
            "seq_kinds": list(e.SEQ_KINDS),
        },
        "total_variants": total,
        "coherent": coherent,
        "refusals": refusals,
        "refusals_total": sum(refusals.values()),
        "partition_sums_exactly": coherent + sum(refusals.values()) == total,
        "per_operator": per_operator,
        "per_pulse_phase": per_pulse,
        "determinism_fingerprint": anchors[0],
        "in_cases_fingerprint": e.run_in_cases()["ledger"].fingerprint(),
    }
    result["sweep_fingerprint"] = hashlib.sha256(
        (e.HASH_PREFIX + e.canonical_json(
            {k: result[k] for k in ("total_variants", "coherent",
                                    "refusals")})).encode("utf-8")
    ).hexdigest()
    return result


if __name__ == "__main__":
    out = run_sweep()
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "sweep-output.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print("total_variants:", out["total_variants"])
    print("coherent:", out["coherent"])
    for code, n in out["refusals"].items():
        print("refusal %s: %d" % (code, n))
    print("refusals_total:", out["refusals_total"])
    print("partition_sums_exactly:", out["partition_sums_exactly"])
    print("determinism_fingerprint:", out["determinism_fingerprint"])
    print("in_cases_fingerprint:", out["in_cases_fingerprint"])
    print("sweep_fingerprint:", out["sweep_fingerprint"])
    print("wrote:", path)

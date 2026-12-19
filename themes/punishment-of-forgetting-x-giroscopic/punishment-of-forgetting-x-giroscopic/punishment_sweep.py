"""Mass correlation for PUNISHMENT OF FORGETTING — LOGOS DUAL X-GIROSCOPIC.
Declared reduced model, exact integer counting by factorization.
Axes: deviation 0..63, pulse gain 0..47, tolerance 0..31, anchor 0..23,
ballast 0..15, imbalance 0..7, sector 0..11, tolerance layer 1..3.
Coherent: every margin positive and margin sum reaches load 900.
Standard library only."""
import bisect
from collections import Counter

LOAD = 900

def margins(deviation, pulse_gain, tolerance, anchor, ballast, imbalance, sector, layer):
    return (
        340 - 7 * deviation + 5 * pulse_gain - (pulse_gain - 24) ** 2 // 3,
        220 - 4 * deviation + 6 * tolerance - 40 * (layer - 1) - (tolerance - 16) ** 2 // 2,
        160 + 9 * anchor - 3 * ballast - (anchor - 14) ** 2 // 2,
        190 - 18 * imbalance - 2 * deviation + 3 * sector - (sector - 6) ** 2,
        240 - 11 * ballast + 4 * pulse_gain - (ballast - 6) ** 2,
    )

def count_coherent():
    total = 0
    by_layer = Counter()
    by_deviation = {}
    for deviation in range(64):
        gain_side = Counter()   # convergence + ballast + anchor margins
        for pulse_gain in range(48):
            convergence = 340 - 7 * deviation + 5 * pulse_gain - (pulse_gain - 24) ** 2 // 3
            if convergence <= 0:
                continue
            for ballast in range(16):
                ballast_margin = 240 - 11 * ballast + 4 * pulse_gain - (ballast - 6) ** 2
                if ballast_margin <= 0:
                    continue
                for anchor in range(24):
                    anchor_margin = 160 + 9 * anchor - 3 * ballast - (anchor - 14) ** 2 // 2
                    if anchor_margin > 0:
                        gain_side[convergence + ballast_margin + anchor_margin] += 1
        suffix, running = [], 0
        for value, count in sorted(gain_side.items(), reverse=True):
            running += count
            suffix.append((value, running))
        suffix.reverse()
        keys = [value for value, _ in suffix]
        def gain_count(need):
            index = bisect.bisect_left(keys, need)
            return suffix[index][1] if index < len(suffix) else 0
        deviation_total = 0
        for layer in (1, 2, 3):
            cost_side = Counter()   # tolerance + rectangle margins
            for tolerance in range(32):
                tolerance_margin = (220 - 4 * deviation + 6 * tolerance
                                    - 40 * (layer - 1) - (tolerance - 16) ** 2 // 2)
                if tolerance_margin <= 0:
                    continue
                for imbalance in range(8):
                    for sector in range(12):
                        rectangle_margin = (190 - 18 * imbalance - 2 * deviation
                                            + 3 * sector - (sector - 6) ** 2)
                        if rectangle_margin > 0:
                            cost_side[tolerance_margin + rectangle_margin] += 1
            coherent = sum(count * gain_count(LOAD - value)
                           for value, count in cost_side.items())
            by_layer[layer] += coherent
            deviation_total += coherent
        by_deviation[deviation] = deviation_total
        total += deviation_total
    return total, by_layer, by_deviation

if __name__ == "__main__":
    evaluated = 64 * 48 * 32 * 24 * 16 * 8 * 12 * 3
    coherent, by_layer, by_deviation = count_coherent()
    print("evaluated", evaluated)
    print("coherent", coherent, coherent * 1000 // evaluated, "permille")
    print("by layer", [by_layer[layer] for layer in (1, 2, 3)])
    print("deviation 0/30/60/61", by_deviation[0], by_deviation[30],
          by_deviation[60], by_deviation[61])
    best = margins(0, 37, 21, 23, 0, 0, 7, 1)
    print("maximum margin above load", sum(best) - LOAD, best)

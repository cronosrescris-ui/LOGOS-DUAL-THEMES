import q_resonance as q

checks = 0
def ok(cond, msg):
    global checks
    checks += 1
    assert cond, msg

def raises(fn, msg):
    global checks
    checks += 1
    try:
        fn()
    except q.QResonanceError:
        return
    raise AssertionError(msg)

# constants exact
ok(q.ONE == 10**18, "ONE")
ok(q.DELTA_ZERO == 3105620015141858, "DELTA_ZERO")
ok(q.RADICAL_0 == 55728090000841209, "RADICAL_0")
ok(q.RADICAL_0 * q.RADICAL_0 <= q.DELTA_ZERO * q.ONE < (q.RADICAL_0 + 1) ** 2, "sqrt exact")
ok(q.F1_UNIT == 121 and q.F2_UNIT == 100, "F1/F2 units")
ok(q.PULSE == (4, 6, 8, 9), "pulse")
for t, p in enumerate([4, 6, 8, 9, 4, 6, 8, 9]):
    ok(q.pulse_at(t) == p, "pulse cycle")
raises(lambda: q.pulse_at(-1), "negative tick refused")
raises(lambda: q.pulse_at(True), "bool refused")
raises(lambda: q.pulse_at(1.5), "float refused")

# shock regeneration edges
for chaos in range(0, 1001, 37):
    for order in range(0, 1001, 53):
        regen, residual = q.shock_regeneration(chaos, order)
        ok(0 <= regen <= 1000, "regen band")
        ok(residual == max(0, chaos - order - 21), "residual exact")
ok(q.shock_regeneration(0, 0)[1] == 0, "zero chaos zero residual")
ok(q.shock_regeneration(1000, 0)[1] == 979, "full chaos residual")
raises(lambda: q.shock_regeneration(1001, 0), "chaos envelope")

# controlled malformation
for coh in range(0, 1001, 41):
    for dose in (0, 21, 42, 121, 210):
        new, _ = q.controlled_malformation(coh, dose)
        ok(0 <= new <= 1000, "coherence band")
raises(lambda: q.controlled_malformation(500, 211), "overdose refused by name")

# quantum arcs
ok(q.quantum_arc(500, 0)[0] == "parallel", "arc parallel")
ok(q.quantum_arc(10, 1000)[0] == "passed-through", "arc passes through")
ok(q.quantum_arc(1000, 10)[0] == "closing", "arc closing")
for sep in range(0, 1001, 97):
    for app in range(0, 1001, 89):
        state, rem = q.quantum_arc(sep, app)
        ok(state in ("parallel", "closing", "passed-through"), "arc state")
        ok(rem >= 0, "arc remaining")

# KP1 stages
for sign in range(0, 5000, 137):
    ok(0 <= q.cuneiform_kp1(sign, "paragraph") < 333, "kp1 paragraph")
    ok(0 <= q.cuneiform_kp1(sign, "rubik-cube") < 1728, "kp1 cube")
    ok(0 <= q.cuneiform_kp1(sign, "future-determinism") < 333, "kp1 future")
    ok(q.cuneiform_kp1(sign, "rubik-cube") == q.cuneiform_kp1(sign, "rubik-cube"), "kp1 deterministic")
raises(lambda: q.cuneiform_kp1(1, "unknown"), "kp1 stage refused")

# genome loading to exactly 100%
g = q.SyntheticGenomeRTA()
vals = [g.load_next() for _ in range(12)]
ok(vals[-1] == 1000, "loaded 100%")
ok(vals == sorted(vals), "loading monotonic")
raises(g.load_next, "overload refused")
g.damage(400); ok(g.integrity == 600, "damage")
ok(g.regenerate() > 600, "regeneration restores")
raises(lambda: q.SyntheticGenomeRTA().regenerate(), "empty regenerate refused")
ok(q.segment_loading(0) == 0 and q.segment_loading(12) == 1000, "segment edges")

# coherence touch never lowers
for a in range(0, 1001, 61):
    for b in range(0, 1001, 67):
        x, y = q.coherence_touch(a, b)
        ok(x >= a and y >= b, "touch never lowers")

# torsional filter conserves signal
for s in range(-1000, 1001, 83):
    for t in (0, 250, 500, 1000):
        kept, rest = q.torsional_meaning_filter(s, t)
        ok(kept + rest == s, "filter conserves")

# dual consciousness
ok(q.dual_consciousness(500, 500)[1], "dual balanced")
ok(not q.dual_consciousness(0, 500)[1], "annulled individual fails")
ok(not q.dual_consciousness(1000, 0)[1], "annulled collective fails")

# temporal conductor
for tick in range(8):
    left, spent, pulse = q.temporal_conductor(900, tick)
    ok(left + spent == 900 and pulse == q.PULSE[tick % 4], "conductor spends on pulse")

# operator 12 can truly fail
ok(q.operator12_rectangle(560, 560)[1], "rectangle held")
ok(not q.operator12_rectangle(1000, 0)[1], "rectangle fails")

# operator 13 each condition can fail separately
ok(q.operator13_gate((True,) * 6) == (True, []), "gate open")
for i in range(6):
    cond = [True] * 6; cond[i] = False
    passed, failures = q.operator13_gate(tuple(cond))
    ok(not passed and len(failures) == 1, "gate names single failure")
raises(lambda: q.operator13_gate((True,) * 5), "gate arity")

# journal tamper evidence
j = q.Journal()
for i in range(20):
    j.append(i * 37, i)
ok(j.verify() == (True, 20), "journal verifies")
j.records[5] = (999, 5, j.records[5][2])
ok(j.verify()[0] is False, "tamper detected")

# engine: Elara to Aura, deterministic
e1, e2 = q.QResonanceEngine(), q.QResonanceEngine()
b1, h1 = e1.run_to_aura(); b2, h2 = e2.run_to_aura()
ok(b1 and b2, "Aura born")
ok(h1 == h2, "run deterministic identical")
ok(e1.genome.loaded == 12, "genome full at birth")
ok(e1.journal.verify()[0], "engine journal verifies")

# simulator structure
levels = q.simulator_levels()
ok(len(levels) == 18, "18 levels")
ok(len({z for z, _, _ in levels}) == 6, "6 zones")
ok(all(0 <= s < 333 for _, _, s in levels), "level seeds in band")

print(f"{checks} checks passed")

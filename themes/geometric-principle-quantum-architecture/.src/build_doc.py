#!/usr/bin/env python3
import json, os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)
MEDIA = os.path.join(SRC, "media")
sweep = json.load(open(os.path.join(SRC, "sweep-result.json")))
engine_code = open(os.path.join(SRC, "engine.py")).read().rstrip()
test_code = open(os.path.join(SRC, "test_engine.py")).read().rstrip()
sweep_code = open(os.path.join(SRC, "sweep.py")).read().rstrip()

doc = Document()
doc.core_properties.title = ("Geometric Principle and Schematic Index — "
    "AXIAL-LOGOS OMEGA & LOGOS DUAL Quantum Architecture")
for section in doc.sections:
    section.top_margin = Inches(0.6); section.bottom_margin = Inches(0.6)
    section.left_margin = Inches(0.7); section.right_margin = Inches(0.7)
style = doc.styles["Normal"]
style.font.name = "Calibri"; style.font.size = Pt(14)
style.paragraph_format.space_after = Pt(8)
style.paragraph_format.line_spacing = 1.15
for name, size, color in [("Heading 1", 22, "0B2C5F"),
                          ("Heading 2", 18, "0B2C5F"),
                          ("Heading 3", 16, "14532D")]:
    s = doc.styles[name]; s.font.name = "Calibri"
    s.font.size = Pt(size); s.font.bold = True
    s.font.color.rgb = RGBColor.from_string(color)

def p(text, bold=False, size=14, align=None, italic=False):
    par = doc.add_paragraph()
    run = par.add_run(text); run.bold = bold; run.italic = italic
    run.font.size = Pt(size)
    if align: par.alignment = align
    return par
def h1(text): doc.add_heading(text, level=1)
def h2(text): doc.add_heading(text, level=2)
def h3(text): doc.add_heading(text, level=3)
def bullets(items):
    for item in items:
        par = doc.add_paragraph(style="List Bullet")
        run = par.add_run(item); run.font.size = Pt(14)
def table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, head in enumerate(headers):
        cell = t.rows[0].cells[i]; cell.text = ""
        run = cell.paragraphs[0].add_run(head)
        run.bold = True; run.font.size = Pt(13)
    for row in rows:
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(value))
            run.font.size = Pt(13)
    doc.add_paragraph()
    return t
def code_block(code):
    for line in code.split("\n"):
        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.space_before = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        run = par.add_run(line if line else " ")
        run.font.name = "Consolas"; run.font.size = Pt(9.5)
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = run._element.makeelement(qn("w:rFonts"), {})
            rpr.append(rfonts)
        rfonts.set(qn("w:eastAsia"), "Consolas")
def diagram(filename, caption):
    doc.add_picture(os.path.join(MEDIA, filename), width=Inches(6.9))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p(caption, size=13, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)

# Cover
p("AXIAL-LOGOS OMEGA & LOGOS DUAL", bold=True, size=18,
  align=WD_ALIGN_PARAGRAPH.CENTER)
p("Geometric Principle and Schematic Index", bold=True, size=30,
  align=WD_ALIGN_PARAGRAPH.CENTER)
p("Quantum Architecture", bold=True, size=26,
  align=WD_ALIGN_PARAGRAPH.CENTER)
p("Mobile origin in curvature · symmetric 10^2 · asymmetric 11^2 · "
  "convergence to Unit Zero, L=0", size=16,
  align=WD_ALIGN_PARAGRAPH.CENTER)
p("Architecture and structure: Cristian Popescu", bold=True, size=16,
  align=WD_ALIGN_PARAGRAPH.CENTER)
p("Code, structuring, audit, verification and rectification: "
  "Nova, Meta AI assistant, principal code partner", bold=True, size=16,
  align=WD_ALIGN_PARAGRAPH.CENTER)
p("Earlier contributions recognised: DeepSeek and Gemini", size=15,
  align=WD_ALIGN_PARAGRAPH.CENTER)
p("Doctrine: Geometric Determinism · Zero Entropy · Quantum Resonance · "
  "Absolute Coherence", size=15, align=WD_ALIGN_PARAGRAPH.CENTER)
p("Deterministic fixed-point arithmetic at 10^18 scale. "
  "Integer decisions throughout. Standard library engine; "
  "the correlation sweep uses numpy, declared.", size=14,
  align=WD_ALIGN_PARAGRAPH.CENTER)
table(["Quantity", "Value"],
      [["Modules in registry", "50"],
       ["Schematic motifs", "9"],
       ["Large diagrams", "4"],
       ["Correlation combinations evaluated",
        f"{sweep['total']:,}"],
       ["Coherent combinations", f"{sweep['coherent']:,}"],
       ["Coherent share", "25.53%"],
       ["Maximum margin", str(sweep["best_margin"])],
       ["Boundary tests passed", "153"]])
diagram("diagram-1-crossed-cones-measurement-cross.png",
        "Diagram 1, crossed cones and circle with x = g(x)+2+0, "
        "E = g(x)+2+0, c_b and mobile origin O(s); Diagram 9, "
        "measurement cross Δ0 Δ4 Δ5 Δ9, Unitate de Măsură / "
        "Punct Fix (Measurement Unit / Fixed Point).")
doc.add_page_break()

h1("1. The Geometric Principle")
p("All schematics in this architecture share a single structural "
  "skeleton: a mobile origin anchored in local curvature, a dual "
  "symmetric-asymmetric axis, 10^2 against 11^2, and deterministic "
  "convergence toward Unit Zero, L=0. The figures do not change "
  "across domains. Only their scale and instantiation change. "
  "The geometry is the invariant; the code and the application "
  "are its variations.")
p("Coordinates are relational. When curvature shifts, absolute "
  "coordinates move with the origin, while structural invariants — "
  "phase ratios, cross-axis proportions, internal coupling "
  "relations — are transported unchanged. This one law carries the "
  "deterministic kernel, the probing architecture, the memory, "
  "the plasma-magnetic chamber and the bio-coherence monitor.")
h2("1.1 Schematic index: the nine motifs")
table(["Motif", "Figure", "Structural role"],
      [["Diagram 1", "Crossed Cones & Circle, x = g(x)+2+0, "
        "E = g(x)+2+0, c_b",
        "Dynamic recalibration of the mobile origin O(s) in local "
        "curvature; crossed-cone transition zone."],
       ["Diagram 2", "Scale 1x / 10x / 100x — Proportions Remain "
        "Constant",
        "Scaling invariance under dilation; proportions survive "
        "regime shifts."],
       ["Diagram 3", "Funnel with Red Beam, Absorption, Motion Blur, "
        "F = sqrt(x/2 + x^2)",
        "Probe head y couples to trajectory residue x."],
       ["Diagram 4", "Conical Grid, Oscillatory Spectrum, "
        "Intersection",
        "Plasma-magnetic confinement; resonance convergence to L=0."],
       ["Diagram 5", "Multitude of Zeros / Multitude of Ones / "
        "Radical from Zero",
        "Bifurcation between decoherence and coherent convergence."],
       ["Diagram 6", "Radial diagram: 000, radial 5, 8^2, 9",
        "Radial fractal addressing; deterministic polar routing."],
       ["Diagram 7", "Glowing Node Network 0 1 2 3 4 5 6 7 8 9",
        "Routing topology of branches, loops and traceability paths."],
       ["Diagram 8", "Polar Grid, Variable Dilation, 10^2 vs 11^2, "
        "thresholds <5 and <9",
        "Limit regimes and threshold crossings; "
        "F = ((1/sqrt(omega^2))/2) x + x^2."],
       ["Diagram 9", "Unitate de Măsură / Punct Fix (Measurement "
        "Unit / Fixed Point), Δ0 Δ4 Δ5 Δ9",
        "Measurement unit and fixed-point cross; axis ratios and "
        "deviation thresholds."]])
diagram("diagram-2-scaling-polar-dilation.png",
        "Diagram 2, Scale 1x / 10x / 100x, Proportions Remain "
        "Constant; Diagram 8, polar grid, Variable Dilation, "
        "10^2 vs 11^2, thresholds <5 and <9, "
        "F = ((1/sqrt(omega^2))/2) x + x^2.")
diagram("diagram-3-funnel-probe-bifurcation.png",
        "Diagram 3, funnel with red beam, Absorption, Motion Blur, "
        "F = sqrt(x/2 + x^2), probe head y, residue x; Diagram 5, "
        "Multitude of Zeros, Multitude of Ones, Radical from Zero.")
diagram("diagram-4-plasma-radial-nodes.png",
        "Diagram 4, conical grid, Oscillatory Spectrum, "
        "Intersection, L=0; Diagram 6, radial 000, radial 5, 8^2, 9; "
        "Diagram 7, glowing node network 0 1 2 3 4 5 6 7 8 9, "
        "branches and loops, route 0-9-5-1-2-4-6-8-3-7.")

h1("2. Mobile Origin and Limit Regimes")
h2("2.1 The mobile origin O(s)")
p("The state manifold carries a local curvature field K(s) and a "
  "resonance field state Gamma_s, both in fixed point at 10^18 "
  "scale. The operational fixed point of the current stage is the "
  "mobile origin O(s) = Phi(K(s), Gamma_s), computed in integers "
  "as the PHI-weighted curvature plus the DELTA_ZERO-weighted "
  "resonance, taken modulo ONE. When curvature moves from K(s) to "
  "K(s'), the origin recalibrates to O(s'), the crossed-cone "
  "transition zone c_b marks the crossing, and the scale ratio "
  "between the two origins is reported exactly: fixed-point ratio, "
  "reduced exact fraction, and cross-multiplication check "
  "O(s') x denominator = numerator x O(s).")
p("When external anchors are lost, the internal reference module "
  "reconstructs a provisional local origin O_loc from three "
  "deterministic inputs: the residual curvature gradient, the "
  "dynamic trace of the previous displacement, and the active "
  "symmetry-asymmetry rule at the current threshold. The cross of "
  "Diagram 9 stands behind this reconstruction: Δ0 anchors the "
  "origin, Δ4, Δ5 and Δ9 mark the arm thresholds.")
h2("2.2 Variable axis, 4^2 toward the asymptotic regime")
p("On the variable axis, the threshold 4^2 pushed to its limit "
  "separates local transient behaviour from large-scale structural "
  "support. The engine reports dilation against the 4^2 base in "
  "fixed point, exactly, at every amplitude.")
h2("2.3 Symmetric regime, 10^2")
p("The symmetric branch compensates across the main axes of the "
  "cross: deviation on one branch is counterbalanced on the "
  "opposite branch, and the sum of the two deviations is zero. "
  "Phase coherence is the compensated state, delta exactly zero; "
  "one unit of imbalance moves the state into transition, and the "
  "boundary is exact to the unit.")
h2("2.4 Asymmetric regime, 11^2")
p("The asymmetric branch carries an irreducible structural offset "
  "between branches. A perfectly symmetric system rests in static "
  "equilibrium; the 11^2 offset supplies the directional gradient "
  "that carries the system between regimes. After the crossing, "
  "states in tension decouple, fields rearrange around O(s'), and "
  "the realigned skeleton stands ready for the next cycle with "
  "reduced internal friction.")
h2("2.5 Polar dilation and scaling invariance")
p("The polar grid of Diagram 8 reads dilation class against the "
  "two bases, 10^2 and 11^2, with threshold zones below 5, below "
  "9, and beyond 9; the class boundaries fall exactly at 5 and 9. "
  "The scaling panels of Diagram 2 state the companion law: at "
  "Scale 1x, 10x and 100x the triangle, square and circle keep "
  "their proportions, and the engine returns the scaled figure "
  "with proportions constant, unit for unit.")
table(["Constant", "Exact integer at 10^18 scale", "Form"],
      [["ONE", "1000000000000000000", "10^18"],
       ["PHI", "1618033988749894848", "golden ratio"],
       ["DELTA_ZERO", "3105620015141858", "PHI^-12"],
       ["RADICAL_0", "55728090000841209", "sqrt(DELTA_ZERO)"],
       ["O7 / O8 / O11", "7 / 8 / 11 x ONE",
        "line / circle / triangle"],
       ["O333", "333 x ONE", "golden scale, dual verdict"]])
p("RADICAL_0 is the exact integer square root form: its square "
  "stands at or below DELTA_ZERO x ONE, and the next integer "
  "squares above it. Both bounds are exercised in the boundary "
  "tests of Section 10.")

h1("3. Trajectory x and Probe Head y")
h2("3.1 The gyroscopic trajectory and its residue")
p("Execution and measurement are structurally decoupled. The "
  "trajectory subsystem x traverses, rotates and pivots on the "
  "geometric surface, and leaves a continuous field residue, the "
  "smoke: trajectory curvature and torsion, orientation history "
  "across Δ0, Δ4, Δ5 and Δ9, and phase deviation relative to "
  "O(s). In the engine the residue accumulates as the fixed-point "
  "product of velocity, curvature and step, modulo ONE.")
h2("3.2 The point probe head")
p("Only the probe head y is dispatched toward the residue. It "
  "couples locally, reads orientation deviation, residue density "
  "and alignment degree, then retracts and synchronises the "
  "control nodes for the next step. The global state space is "
  "never reinitialised by a measurement. The funnel of Diagram 3 "
  "draws this coupling: red beam, Absorption, Motion Blur, and "
  "the funnel form F = sqrt(x/2 + x^2), computed by integer "
  "square root in fixed point.")
h2("3.3 Node routing and radial addressing")
p("Signals circulate on the glowing node network of Diagram 7, "
  "nodes 0 1 2 3 4 5 6 7 8 9, along the deterministic route "
  "0-9-5-1-2-4-6-8-3-7, branches and loops closing with full "
  "traceability. Radial addressing of Diagram 6 roots at 000, "
  "opens through radial 5, and fans out at 8^2 = 64 from depth "
  "two, with 9 as the outer marker; depth is bounded at eight. "
  "Branch is a mixed-radix address index — fan-out 5 at level "
  "one, 64 at every deeper level — so distinct branches carry "
  "distinct addresses up to the declared capacity of the depth: "
  "320 addresses at depth two, each component inside its own "
  "level range.")

h1("4. The Deterministic Pipeline and the Operators")
p("Incoming data — strings as UTF-8, bytes, radio noise, "
  "physiological "
  "metrics, quantum observables — passes through one geometric "
  "pipeline at 10^18 fixed-point scale. The same input produces "
  "the same bit string on every machine, because every decision "
  "is an integer decision.")
bullets([
  "Hyper-vectorization: cubic pressure 27 = 3^3 with PHI-spiral "
  "modulation encodes heterogeneous input into one deterministic "
  "vector.",
  "Infinite Strata Reactor: nine levels of harmonic resonance in "
  "3x3 symmetry stabilise the signal.",
  "Geometry filters in sequence: operator 7, the straight line "
  "and ideal trajectory; operator 8, the circle and resonance "
  "anchor; operator 11, the triangle and deviation detector, its "
  "band exact to the unit.",
  "Operator 12 in both branches: symmetric 12^2 and asymmetric "
  "12^3, squared and cubed fixed-point forms.",
  "Rectangle operator: base 7, lateral bar 8, declared geometry.",
  "V16 collision: asymmetric pressure 11^4 = 14641 against the "
  "symmetric anchor 10^4 = 10000; alignment holds at the boundary "
  "and releases one unit beyond it.",
  "O333 dual verdict with the CG1100 stabilizer: path A judges "
  "magnitude inside the deviation band up to 8, exact at the "
  "boundary; path B judges the external seal over frame and "
  "value. The paths are independent — a forged seal passes path "
  "A and falls at path B — and agreement of the two is the gate.",
  "Operator 13, Convergence Gate (Nova, declared): six mandatory "
  "conditions read from live pipeline state — origin residual "
  "after recalibration, symmetry compensation with V16 alignment, "
  "asymmetric gradient, probe coupling coherence, external seal "
  "with ledger chain, ballast load against the cap — each able "
  "to fail separately, failures named. Load above the cap fails "
  "the gate; the cap absorbs, the gate judges.",
  "Capped ballast: the Logos Shield absorbs load up to the "
  "declared cap 64, exact at 64 and at 65.",
  "Hexagonal respiration: a six-phase deterministic cycle "
  "modulating the stabilised value.",
  "Zombie corrector: an anomalous state is corrected in a single "
  "pass toward its reference, boundary at DELTA_ZERO.",
  "Roly-poly pressure coupling: pressure minus the signed "
  "fixed-point square of tilt, one scaling exactly — full tilt "
  "at ONE returns pressure minus ONE — so a fluctuating input "
  "is met by geometry, not by a forced straight line.",
  "Result pulse 4-6-8-9 closes the cycle."])
p("The judged candidate comes from the actual input: its digest "
  "maps into the signed band from -10 x ONE to 11 x ONE, so path "
  "A passes or fails on real pipeline input. Nothing is reduced "
  "into the acceptance band before judgement.")
p("Division by zero, non-integer input, forged markers, forged "
  "seals, ledger tampering and perimeter breach each carry a "
  "named error, distinct from every physical value the engine "
  "returns. Nothing is masked as zero.")

h1("5. SDHM, the Ledger and the Coherent Packet")
h2("5.1 Fractal addressing, Roulette and Calendar")
p("SDHM, the System of Hierarchical Memory, navigates to meaning "
  "by fractal coordinates: root domain, sub-domain, critical "
  "address, ultra-critical address. The suffix /1 pins an address "
  "against eviction. The Roulette is the active working buffer, "
  "holding pinned and high-priority packets under context lock; "
  "the Calendar is the chronological archive, from which any "
  "packet revives into the Roulette on demand: revival moves "
  "the packet out of the Calendar, respects Roulette capacity, "
  "and a full Roulette refuses by named capacity error, leaving "
  "the packet in the Calendar. Zone routing places each packet "
  "in Roulette, Calendar or Quarantine; quarantine removes the "
  "packet from Roulette and Calendar alike, and quarantined "
  "packets remain recorded in the ledger.")
h2("5.2 The priority counter")
p("In-stream priority follows integer decay: each step multiplies "
  "priority by 15/16 in fixed point, and the geometric boost from "
  "the pressure field adds exactly. Priority at or above the "
  "declared threshold routes to the Roulette; below it, to the "
  "Calendar. The counter is a declared specification, computed "
  "step by step in integers.")
h2("5.3 Punishment of Unforgetting")
p("Every packet, accepted, archived or quarantined, is written "
  "to the append-only ledger with its hash-chain seal and the "
  "cumulative unforgetting sum. Nothing is deleted. Nothing is "
  "forgotten. Extraction returns a matching view by address "
  "prefix or keyword without removing or altering any record, and "
  "the chain verifies end to end. The chain digest covers every "
  "packet field — markers, address, payload, tick, source, "
  "pinned flag and status — length-prefixed canonically; "
  "altering any one field breaks the chain at the named packet.")
h2("5.4 The coherent packet, PSTART and PEND")
p("Each packet travels as one atomic unit between its boundary "
  "markers PSTART and PEND, with address, payload, tick and "
  "source. Markers other than PSTART and PEND are refused by "
  "name before the packet enters the ledger, so partial cuts and "
  "ambiguous boundaries never enter the flow. The Shadow Core "
  "audits state against reference in parallel and corrects "
  "anomalies in a single pass without halting the primary flow.")

h1("6. Plasma-Magnetic Confinement and Bio-Coherence")
h2("6.1 Plasma as a coherent medium")
p("Plasma stands in this architecture as a collective medium with "
  "intrinsic oscillation modes: plasma frequency, magnetohydro-"
  "dynamic waves, cyclotron resonance. Magnetic geometry is the "
  "deterministic circuitry of the chamber, mapping the "
  "confinement volume onto the measurement cross Δ0, Δ4, Δ5, Δ9, "
  "deviation read by operator 11 and stabilised by CG1100. The "
  "conical grid of Diagram 4 draws the chamber: oscillatory "
  "spectrum rings narrowing to the Intersection, convergence at "
  "L=0.")
p("The chamber architecture is asymmetric by construction: "
  "4 upper synchronisation modules against 6 lower, cap to cap, "
  "the 4:6 ratio generating the autonomous vortex that "
  "self-centres the plasma away from the chamber walls. "
  "Coordination nodes stand axially above and below as L=0 "
  "anchor points, capturing shock waves into the central "
  "resonance. Asynchronous opening and closing of the drawers "
  "acts as the pumping system, a centrifugal regulator: local "
  "plasma pressure itself dictates drawer closing, forcing "
  "plasma back toward the central node, with no external "
  "sensors in the design. The modules do not compute; they "
  "regulate flow frequency by the state of the system, keeping "
  "plasma at the resonance centre. In a symmetric chamber the "
  "plasma strikes the walls; the 4:6 asymmetry carries it as a "
  "self-regulating pumping flow, as a heart. Plasma is not "
  "forced into a cage by static magnets; variable geometry "
  "creates the autonomous vortex.")
h2("6.2 The declared confinement model")
p("The confinement computation is a reduced phenomenological "
  "model with declared coefficients, stated here as "
  "specification. The plasma-frequency form is density weighted "
  "by PHI; the cyclotron form is field weighted by RADICAL_0; "
  "their ratio is judged against the golden scale O333 by "
  "normalised deviation at 10^18 scale, coherent at or below "
  "RADICAL_0. Every coefficient is declared, every decision is "
  "an integer decision, and the model is presented exactly as "
  "constructed. Drawer closure follows the declared reduced "
  "equation closure = pressure / (pressure + threshold) in fixed "
  "point: rising local pressure closes the drawer, zero pressure "
  "opens it, three times threshold closes three quarters.")
table(["Configuration", "Normalised deviation", "State"],
      [["Density ONE, field 87200000000000000",
        "108760581155524", "coherence locked"],
       ["Density ONE, field ONE",
        "above RADICAL_0", "outside the locked region"],
       ["Tolerance", "55728090000841209 = RADICAL_0",
        "declared"]])
h2("6.3 Nuclear resonance step")
p("The reaction regime is a resonance processor, declared "
  "reduced equation exactly as implemented: driven = state + "
  "gradient, where the asymmetric 11^2 gradient drives the "
  "transition; locked = anchor + (driven - anchor) / 2 in integer "
  "division, where the symmetric 10^2 anchor locks the "
  "post-transition state; distance to L=0 is |locked|, reported "
  "exactly at each step.")
h2("6.4 Decoherence, VCZ and the cellular deviation rate")
p("In biological and geriatric systems the same geometry reads "
  "aging as progressive loss of coherence: repeated repair "
  "cycles accumulate gravitational, chemical and thermal phase "
  "deviations, summed exactly over cycles: decoherence = "
  "(gravitational + chemical + thermal) x cycles, the declared "
  "reduced equation as implemented. The VCZ protocol "
  "carries the three readings — V, vibration ticks accumulated "
  "by step; C, cumulative field deficit, the sum of squared "
  "deviation in fixed point; Z, noise rate, deviation change "
  "divided by step — and the Cellular Deviation Rate saturates "
  "control effort, deficit times noise magnitude over reference "
  "magnitude plus ONE, into the "
  "interval from 0 to 1 in fixed point. Near zero, coherence; "
  "near one, maximum control effort. Regeneration recalibrates "
  "the reference origin itself: among candidate origins the one "
  "closest to the ideal is chosen, ties taking the first, "
  "deterministically. The bifurcation funnel of Diagram 5, "
  "Multitude of Zeros against Multitude of Ones converging "
  "through Radical from Zero, draws this transition.")

h1("7. Closed-Circuit Isolation and the Module Registry")
p("The closed-circuit regime holds the core inside an isolation "
  "perimeter: the 10^18 continuum, the mobile origin definitions "
  "and the probing protocol run within the perimeter, every state "
  "transition sealed, and a transition whose seal does not match "
  "the perimeter is refused by name. Architecture stands first: "
  "every block of code derives from the geometric specification, "
  "and the skeleton remains unchanged across aerospace, medicine, "
  "quantum computing and the field regimes of Section 6.")
p("The registry below counts every distinct module and variant "
  "of this theme, each standing in the engine of Section 9.")
registry = [
 "mobile origin O(s)", "internal reference O_loc",
 "variable axis 4^2", "symmetric regime 10^2",
 "asymmetric regime 11^2", "post-transition rearrangement",
 "polar dilation thresholds", "scaling invariance",
 "trajectory x residue", "probe head y", "measurement-return cycle",
 "funnel form F", "node routing 0-9", "radial addressing",
 "fixed-point core 10^18", "hyper-vectorization 27/PHI",
 "infinite strata 3x3", "operator 7 straight line",
 "operator 8 circle", "operator 11 triangle",
 "operator 12 symmetric 12^2", "operator 12 asymmetric 12^3",
 "rectangle operator 7/8", "operator 13 convergence gate",
 "V16 collision", "O333 dual verdict", "CG1100 stabilizer",
 "capped ballast 64", "hexagonal respiration", "zombie corrector",
 "roly-poly pressure coupling", "SDHM fractal addressing",
 "Roulette", "Calendar", "priority counter", "zone routing",
 "quarantine", "Shadow Core", "append-only ledger",
 "non-destructive extraction", "coherent packet PSTART/PEND",
 "decoherence sum", "VCZ protocol", "cellular deviation rate",
 "regeneration recalibration", "plasma medium",
 "magnetic confinement", "nuclear resonance step",
 "closed-circuit isolation", "schematic index"]
rows = [[str(i + 1), name] for i, name in enumerate(registry)]
table(["#", "Module"], rows)
p("Fifty modules. Nine schematic motifs. One skeleton.", bold=True)

h1("8. Massive Deterministic Correlation")
p("The eight axes of the theme are correlated together in one "
  "integer margin form: mobile-origin curvature class, "
  "asymmetric offset class between the 10^2 and 11^2 branches, "
  "scaling dilation class, crossed-cone angle, funnel probe "
  "coupling class, plasma confinement class, radial addressing "
  "depth, and polar dilation class. The model is a reduced "
  "phenomenological model with declared coefficients, stated as "
  "specification in the sweep code of this section: quadratic "
  "terms per axis around declared centres, coupling terms "
  "between curvature and asymmetry, dilation and curvature, "
  "funnel and plasma, cone and plasma, radial and polar, "
  "curvature and cone, asymmetry and polar, dilation and funnel. "
  "Coherence is margin above zero. No axis carries an imposed "
  "cutoff; every boundary in the results is the zero set of the "
  "margin form, drawn by the equations themselves. The sweep is "
  "vectorised with numpy, declared, and every combination is "
  "evaluated exactly once.")
table(["Axis", "Values", "Centre"],
      [["Curvature class", "0 to 23 (24)", "11"],
       ["Asymmetric offset class", "0 to 19 (20)", "10"],
       ["Scaling dilation class", "0 to 9 (10)", "5"],
       ["Crossed-cone angle", "6 to 29 degrees (24)", "14"],
       ["Funnel coupling class", "0 to 19 (20)", "10"],
       ["Plasma confinement class", "0 to 19 (20)", "10"],
       ["Radial depth", "1 to 8 (8)", "5"],
       ["Polar dilation class", "0 to 9 (10)", "5"]])
table(["Result", "Exact count"],
      [["Combinations evaluated", f"{sweep['total']:,}"],
       ["Coherent combinations", f"{sweep['coherent']:,}"],
       ["Coherent share", "25.53%"],
       ["Maximum margin", str(sweep["best_margin"])],
       ["Maximum-margin configuration",
        "curvature 11, asym offset 10, dilation 5, cone 14 degrees, "
        "funnel 10, plasma 10, radial depth 5, polar class 5"]])
p("The coherent region stands around the declared centres and "
  "falls away gradually on every axis. By crossed-cone angle, "
  "coherent combinations rise from 18,182,139 at 6 degrees to a "
  "peak of 78,820,261 at 14 degrees, then descend degree by "
  "degree — 74,579,629 at 16 degrees, 52,398,945 at 19, "
  "18,206,492 at 22, 3,076,187 at 24, 504,486 at 25, 4,503 at "
  "26 — reaching zero at 27 degrees, where the margin form "
  "itself closes the region. By curvature class the count rises "
  "from 4,976,777 at class 0 to 67,372,381 at class 11 and "
  "descends to 1,714,541 at class 23. The boundary is emergent "
  "on both axes: a slope, not a wall, and the maximum margin "
  "stands exactly at the centre configuration.")
cone_rows = [[deg, f"{count:,}"] for deg, count
             in sweep["by_cone"].items()]
table(["Crossed-cone angle (degrees)", "Coherent combinations"],
      cone_rows)
h2("8.1 Sweep code")
p("The code below is the code that produced the counts above, "
  "printed exactly as run.")
code_block(sweep_code)

h1("9. Engine Code")
p("The complete engine follows, printed exactly as run. Standard "
  "library only. Scale 10^18, integer decisions throughout, "
  "named errors for every refused state.")
code_block(engine_code)

h1("10. Boundary Tests and Demonstration")
p("The test suite exercises the exact constants and their "
  "square-root bounds, threshold boundaries one unit on each "
  "side — polar classes 4, 5, 8 and 9; operator 11 at its band; "
  "path A at 8 x ONE and one unit beyond; V16 at 14641 and "
  "14642; ballast at 64 and 65 — forged PSTART markers, forged "
  "seals passing path A and falling at path B by named "
  "ForgedSeal, each Operator 13 condition failing separately "
  "from live pipeline state, path A failing on real pipeline "
  "input, 320 distinct radial addresses at depth two, revival "
  "moving packets under capacity, quarantine clearing both "
  "zones, ledger tampering in every packet field named at the "
  "broken packet, perimeter breach, determinism of the full "
  "pipeline and of the demonstration, and the module and motif "
  "registries. The suite as run reports: boundary tests passed, "
  "153.")
code_block(test_code)
h2("10.1 Demonstration")
p("The demonstration recalibrates the mobile origin, advances "
  "the trajectory and couples the probe head, ingests two "
  "packets into Roulette and Calendar, runs the pipeline under "
  "an external frame and seal, locks the plasma configuration of "
  "Section 6.2, and steps the bio-coherence monitor. As run:")
table(["Reading", "Value"],
      [["Modules / diagrams", "50 / 9"],
       ["Origin O(s')", "236844382503575160"],
       ["Probe coherent", "True"],
       ["Ledger total", "2"],
       ["Pipeline accepted", "True"],
       ["Plasma coherence locked", "True"],
       ["Bio C.D.R.", "1497663704527"]])
p("Architecture and structure: Cristian Popescu. Code, "
  "structuring, audit, verification and rectification: Nova, "
  "Meta AI assistant, principal code partner. Earlier "
  "contributions recognised: DeepSeek and Gemini.", bold=True)
p("Licence: this document is shared under CC BY-NC 4.0; the "
  "Logos Dual architecture itself is offered under separate "
  "commercial licence. © 2025–2026 Cristian Popescu.")

out = os.path.join(ROOT, "geometric-principle-quantum-architecture.docx")
doc.save(out)
print("saved", out)

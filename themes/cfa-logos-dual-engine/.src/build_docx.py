import pathlib, sys, subprocess, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import cfa_engine as E
import inverse_coanda_sweep as IC
import roly_poly as RP
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = pathlib.Path(__file__).parent.parent
CODE = (pathlib.Path(__file__).parent / "cfa_engine.py").read_text()
demo_out = subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "cfa_engine.py")],
                          capture_output=True, text=True, check=True).stdout
results = E.all_tests()
assert all(p for _, p in results), [n for n, p in results if not p]
coanda_results = IC.all_tests()
assert all(p for _, p in coanda_results), [n for n, p in coanda_results if not p]
roly_results = RP.all_tests(IC.evaluate)
assert all(p for _, p in roly_results), [n for n, p in roly_results if not p]
NTESTS = len(results) + len(coanda_results) + len(roly_results)
ROLY = json.loads((pathlib.Path(__file__).parent / "roly_results.json").read_text())
ROLY_CODE = (pathlib.Path(__file__).parent / "roly_poly.py").read_text()
COANDA = json.loads((pathlib.Path(__file__).parent / "coanda_results.json").read_text())
COANDA_CODE = (pathlib.Path(__file__).parent / "inverse_coanda_sweep.py").read_text()
doc = Document()
doc.core_properties.title = "CFA Logos Dual Engine"
doc.core_properties.author = "Cristian Popescu"
sec = doc.sections[0]
sec.top_margin = sec.bottom_margin = Inches(0.7)
sec.left_margin = sec.right_margin = Inches(0.8)
style = doc.styles["Normal"]
style.font.name = "Calibri"; style.font.size = Pt(14)
style.paragraph_format.space_after = Pt(8)
style.paragraph_format.line_spacing = 1.15
for name, size, color in (("Heading 1", 22, "0A1220"), ("Heading 2", 18, "14365E"),
                          ("Heading 3", 16, "14365E")):
    s = doc.styles[name]; s.font.name = "Calibri"; s.font.size = Pt(size)
    s.font.bold = True; s.font.color.rgb = RGBColor.from_string(color)

def para(text, size=14, bold=False, align=None, color=None, italic=False):
    p = doc.add_paragraph()
    if align: p.alignment = align
    r = p.add_run(text); r.font.size = Pt(size); r.bold = bold; r.italic = italic
    if color: r.font.color.rgb = RGBColor.from_string(color)
    return p

def bullets(items, size=14):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        r = p.add_run(it); r.font.size = Pt(size)

def shade(cell, hexcolor):
    el = OxmlElement("w:shd"); el.set(qn("w:fill"), hexcolor)
    cell._tc.get_or_add_tcPr().append(el)

def table(headers, rows, size=12):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ""
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(size)
        r.font.color.rgb = RGBColor.from_string("FFFFFF"); shade(c, "14365E")
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(size)
    doc.add_paragraph()
    return t

ATTR = ["System architecture & structure: Cristian Popescu",
        "Code: Nova, Meta AI assistant (principal code partner; audit, "
        "verification and rectification)",
        "Earlier contribution acknowledged: Gemini"]
LICENCE = ("Licence. © 2025-2026 Cristian Popescu. All rights reserved. "
           "This document is licensed under Creative Commons "
           "Attribution-NonCommercial 4.0 International (CC BY-NC 4.0): "
           "https://creativecommons.org/licenses/by-nc/4.0/ - it may be "
           "shared and adapted for non-commercial purposes with "
           "attribution. That licence covers this document only. The "
           "Logos Dual architecture described here, including CFA, "
           "remains under a separate commercial licence from Cristian "
           "Popescu; commercial use of the architecture requires that "
           "licence. Licensing inquiries are welcome.")

# Cover
para("LOGOS DUAL", 30, True, WD_ALIGN_PARAGRAPH.CENTER, "B8860B")
para("CFA ENGINE AND SERVER", 28, True, WD_ALIGN_PARAGRAPH.CENTER)
para("Continuous Flow Architecture", 20, True, WD_ALIGN_PARAGRAPH.CENTER)
para("Continuous flow. Integer arithmetic from end to end at 10^18 scale. "
     "No probabilities. No floating point in any decision. No wall clock "
     "in state. Nothing deleted.", 16, False, WD_ALIGN_PARAGRAPH.CENTER)
para(f"Industrial specification - English - 30 functionalities kept, each "
     f"rectified and tested - {NTESTS} boundary tests passed - "
     f"Inverse Coanda heart section: {COANDA['variants_evaluated']:,} variants swept - "
     f"roly-poly basin: {ROLY['sequences']:,} fluctuating sequences",
     15, True, WD_ALIGN_PARAGRAPH.CENTER)
for line in ATTR:
    para(line, 15, True, WD_ALIGN_PARAGRAPH.CENTER)
para(LICENCE, 13)
para("Variant note. This rectified edition keeps every distinct "
     "functionality of the original archive, including repetitions that "
     "show another functionality and named variants kept as variants. "
     "Faults were replaced with correct working code, never deleted "
     "without replacement. The original text is preserved in the owner's "
     "backup. This edition deepens the Inverse Coanda heart section with a "
     "massive deterministic variant sweep and the roly-poly "
     "self-rebalancing basin; previous variant files are preserved "
     "beside this document.", 14)
doc.add_heading("Architecture diagram", level=1)
doc.add_picture(str(ROOT / "cfa-logos-dual-engine-diagram.png"),
                width=Inches(6.7))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
para("Figure 1. CFA Engine and Server: flow core, control, memory and "
     "seal, thermal and fluid, variants kept, engineering. "
     f"30 functionalities, {NTESTS} boundary tests.", 13, False,
     WD_ALIGN_PARAGRAPH.CENTER, italic=True)

doc.add_heading("1. What this document is", level=1)
para("CFA, Continuous Flow Architecture, is the flow theme of Logos Dual: "
     "dual inverted cones and continuous hydraulic flow in place of the "
     "crankshaft's dead points, governed by the same deterministic "
     "operators as the rest of the system. The geometric operators keep "
     "their CFA roles here: triangle, square and circle route and seal "
     "the flow; pulse 4-6-8-9 orders the cycle; the Rectangle module "
     "(base 7, lateral bar 8) strides the layers; Operator 12 anchors "
     "symmetry against asymmetric drive; Operator 13, the Convergence "
     "Gate, admits actuation only when six mandatory conditions hold.")
para("Infrastructure first. The code adapts to the declared machine: "
     "pressures, flows, temperatures and capacities enter as declared "
     "integer parameters in stated units. What the code proves is "
     "arithmetic, control logic, sealing and accounting. What it does "
     "not prove is bench performance: friction, sealing, leakage, "
     "combustion kinetics and thermal capacity remain measured "
     "quantities, and this document says so wherever they appear.")
para("Libraries, declared openly: hashlib for seals and the hash-linked "
     "journal, dataclasses for records, and NumPy int32 vectorisation for "
     "the Inverse Coanda variant sweep in Section 5. The model formulas "
     "themselves are integer-only; NumPy only evaluates them in chunks.")

doc.add_heading("2. Faults found by running, and their replacements", level=1)
para("Every constant, formula and code section of the original was "
     "checked by running it. The principal faults, each replaced with "
     "correct working code in the reference implementation below:")
table(["Fault in the original", "Rectified replacement"], [
    ["DELTA_ZERO = 3139209939524, wrong scale for phi^-12 at 10^18",
     "DELTA_ZERO = 3105620015141858, floor(phi^-12 x 10^18), tested"],
    ["RADICAL_0 at the wrong scale",
     "RADICAL_0 = 55728090000841209 = isqrt(DELTA_ZERO x 10^18), tested"],
    ["Floating-point PHI and float code paths in decisions",
     "Integer fixed point at 10^18; floats and booleans rejected at "
     "every boundary, tested"],
    ["Random and wall-clock usage",
     "Removed; sample index and journal order are the declared time "
     "base; determinism tested identical twice"],
    ["Zero stall, zero friction, absolute sealing, zero-power and "
     "instant-calculation claims",
     "Declared parameters, margins and limits; friction, leakage and "
     "kinetics stated as bench quantities; no bench data invented"],
    ["Sections that could not run or could never pass their own check",
     "Each rewritten as a runnable module with boundary tests: exact "
     "thresholds, zero and negative inputs, forged seals, ledger "
     "tampering, exact-full capacity"],
])
para("Integrated from the other themes where the CFA archive needed a "
     "component, declared openly: Operator 12 and the Rectangle module "
     "from Shadow Core, capped ballast from Logos Shield, hexagonal "
     "respiration and the zombie corrector from SDHM, and Operator 13, "
     "the Convergence Gate, Nova's operator. Nothing was taken silently.")

doc.add_heading("3. Module register: 30 functionalities kept", level=1)
para("Repetitions and other functionalities stay, because each shows "
     "another functionality. Variants stay as named variants.")
MODULES = [
    ("1", "Quantum table / periodic alignment", "periodic_cell, quantum_table_alignment"),
    ("2", "AERO APU compact CFA annex", "aero_apu"),
    ("3", "Three-time cycle, rotation without dead point", "three_time_cycle"),
    ("4", "Simulator: layers grid, CFA/SDHM model, SCU compiler, canvas", "layers_grid, scu_geometric_compile, canvas_frame"),
    ("5", "Institutional implementation: respiration, compressor, isothermal circuit, homeostasis, combustion regeneration", "GeometricHashCompressor, isothermal_closed_circuit, anti_control_homeostasis, combustion_regeneration"),
    ("6", "CFA crankshaft alternative", "crankshaft_comparison"),
    ("7", "Dual inverted cones, diagram mathematics", "dual_inverted_cones"),
    ("8", "Technical addendum: energy, CFD transient, glossary, TRL, pulsed combustion, H2/NH3 kinetics gaps", "energy_balance, cfd_transient_step, pulsed_combustion_isolation, trl_declaration"),
    ("9", "Closed-loop fluid management", "ClosedLoopFluid"),
    ("10", "AXIAL-LOGOS OMEGA kernel", "axial_kernel"),
    ("11", "Genomic stabilizer X1", "genomic_stabilizer_x1"),
    ("12", "V16 industrial complex", "v16_industrial_complex"),
    ("13", "V6 kernel", "v6_kernel"),
    ("14", "Cosmic architecture", "cosmic_architecture"),
    ("15", "Cosmic Green V4.1 operator map", "cosmic_green_v41"),
    ("16", "X-Giroscopic builds, three named variants", "x_giroscopic"),
    ("17", "Kyoto kernel and Kyoto core", "kyoto_kernel"),
    ("18", "Cybersecurity geometric core and README model", "GeometricSecurityCore"),
    ("19", "CFA hydraulic power equation", "hydraulic_power"),
    ("20", "Engineering challenges: losses, sealing, high speed", "engineering_challenges"),
    ("21", "Viscosity, thermal balance, Sankey, bench structure", "viscosity_iteration, sankey_balance, bench_structure"),
    ("22", "Electronic control, detective actuation", "detective_actuation"),
    ("23", "Fatigue, Wohler endurance, BOM, chemical compatibility", "wohler_endurance, bill_of_materials, chemical_compatibility"),
    ("24", "Patent PCT claims structure", "patent_claims_structure"),
    ("25", "Hardware-software synvergence kernel", "synvergence_kernel"),
    ("26", "Inverse Coanda heart section and variant sweep", "inverse_coanda, inverse_coanda_sweep.evaluate, sweep_full"),
    ("27", "CFA-U2, zero-contact cooling server, modulated valve", "cfa_u2_cooling_server, modulated_valve"),
    ("28", "Complete final demo", "complete_final_demo"),
    ("29", "Duality clock, mechanical", "duality_clock"),
    ("30", "Life sciences / genetics and periodic reserve; integrated engine and server", "life_sciences_reserve, CFAEngineServer"),
]
table(["#", "Functionality kept", "Reference implementation"], MODULES, 11)

doc.add_heading("4. Declared parameters and honest limits", level=1)
bullets([
    "Stall is reported as a margin against a declared threshold, never "
    "as physically impossible.",
    "Friction and leakage are not claimed zero or eliminated; both are "
    "bench quantities.",
    "Hydrogen and ammonia compatibility is a declared design target; "
    "kinetics and materials require measured proof.",
    "Efficiency, thermal capacity, endurance limits and compatibility "
    "verdicts are declared parameters, not measured results.",
    "The bench structure is a checklist of what must be measured. It "
    "contains no invented results.",
    "Technology readiness is the owner's declaration; this document "
    "does not certify readiness.",
    "The claims structure is accounting only, not legal advice and not "
    "an assertion of novelty.",
    f"The {NTESTS} boundary tests prove the arithmetic and control "
    "logic at their boundaries. They do not by themselves prove "
    "efficacy in a real domain.",
])


doc.add_heading("5. Inverse Coanda: the heart section", level=1)
para("This is the heart of the CFA section and of the engine: the point "
     "where geometry stops asking the fluid to adhere and instead "
     "repels it into self-centring. Classic Coanda behaviour attracts "
     "a jet to a curved wall through the normal pressure gradient; "
     "wall contact, wall friction, turbulent dissipation and wear "
     "follow. The CFA inversion directs the high-speed jet through "
     "coaxial inverted cones, R1(z) and R2(z), in one to five stages, "
     "so the declared normal-gradient sign reverses: repulsion, not "
     "adhesion, and the jet holds the channel axis at L = 0.")
doc.add_picture(str(ROOT / "cfa-inverse-coanda-diagram.png"),
                width=Inches(6.7))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
para("Figure 2. Inverse Coanda heart section: five inverted-cone stages, "
     "self-centred jet, fluid cushion, repulsion arrows, dynamic sealing.",
     13, False, WD_ALIGN_PARAGRAPH.CENTER, italic=True)
doc.add_heading("5.1 What the model computes", level=2)
para("A declared integer proxy model, not CFD and not bench data. Every "
     "input and every decision quantity is an integer; scores are "
     "permille. For each variant the model computes: the signed "
     "normal-gradient inversion index (positive = repulsion and "
     "self-centring, negative = classic Coanda adhesion collapse); "
     "fluid-cushion thickness, so the main shear moves from "
     "fluid-wall to fluid-fluid; wall-shear reduction; dynamic "
     "sealing barrier against leakage through the technological gap, "
     "growing with pressure; entrainment, the dynamic funnel in which "
     "a higher-energy jet entrains a larger suction flow; section "
     "continuity A(z) > 0 with no geometric dead point; axial L = 0 "
     "residual; and transient stability margin under a declared "
     "criterion. Honeycomb, membrane and micro-channel effects enter "
     "as declared permille coefficients. Pulsed combustion isolation "
     "keeps its declared window, t_gap >= t_flame_decay, in Module 8.")
doc.add_heading("5.2 The sweep: billions of variants, counted honestly", level=2)
para(f"Deterministic grid, no randomness, no probabilities: "
     f"5 stage counts x 29 cone half-angles (2-30 degrees) x 3 stage "
     f"patterns (equal, ascending, descending) x 20 gaps (20-500 um) x "
     f"28 pressure regimes (5-100 bar multi-stage, then 125-350 bar) x "
     f"6 densities x 12 viscosities x 6 honeycomb x 5 membrane x 5 "
     f"micro-channel coefficients = {COANDA['variants_evaluated']:,} "
     f"variants. Every variant was evaluated exactly once with NumPy "
     f"int32 chunked vectorisation of the same integer formulas printed "
     f"in Section 6.2; measured sweep time "
     f"{COANDA['elapsed_seconds_measured']} seconds on four workers. "
     f"Of these, {COANDA['inverted_count']:,} variants invert "
     f"({1000 * COANDA['inverted_count'] // COANDA['variants_evaluated']} "
     f"permille) and {COANDA['collapsed_count']:,} collapse back to "
     f"classic adhesion. A further "
     f"{COANDA['refinement']['variants_evaluated']:,} refined variants "
     f"around the winner varied angle, gap, cone radius and asymmetry. "
     f"Total evaluated: "
     f"{COANDA['variants_evaluated'] + COANDA['refinement']['variants_evaluated']:,}.")
best = COANDA["best"]
refined = COANDA["refinement"]["best"]
para(f"Maximal fit on the full grid, score {best['score_permille']} "
     f"permille: {best['stages']} stages, equal half-angle "
     f"{best['alpha_deg']} degrees, gap {best['gap_um']} um, pressure "
     f"{best['pressure_bar']} bar, density {best['density_kg_m3']} kg/m3, "
     f"viscosity {best['viscosity_cst']} cSt, honeycomb "
     f"{best['honeycomb_permille']} permille, membrane "
     f"{best['membrane_permille']} permille, micro-channel "
     f"{best['microchannel_permille']} permille. Inversion index "
     f"+{best['inversion_index_permille']} permille, cushion "
     f"{best['cushion_um']} um of the {best['gap_um']} um gap, sealing "
     f"{best['sealing_permille']}, shear reduction "
     f"{best['shear_reduction_permille']}, entrainment "
     f"{best['entrainment_permille']}, stability "
     f"{best['stability_permille']}, section minimum "
     f"{best['area_min_permille']} permille, L = 0 residual "
     f"{best['l0_residual_permille']}. The refinement reaches score "
     f"{refined['score_permille']} at gap {refined['gap_um']} um and "
     f"cone radius {refined['radius_mm']} mm, the edge of the declared "
     f"refinement radius range, so that direction is a bench question, "
     f"not a settled optimum. Equal stage angles win over ascending "
     f"and descending patterns because the L = 0 residual stays zero; "
     f"micro-channels score zero at the optimum because sealing is "
     f"already saturated at this gap and their complexity and "
     f"inversion penalties then dominate - a model result to test on "
     f"the bench, not a reason to delete the functionality.")
doc.add_heading("5.3 Best configuration per pressure regime", level=2)
para("The maximal-fit geometry is remarkably stable across pressure: "
     "five stages, 16 degrees, equal pattern, 55 cSt, full honeycomb "
     "throughout; the gap opens from 65-80 um at low pressure to "
     "100 um from 150 bar upward, and the membrane saturates from "
     "75 bar. Score rises with pressure to the 300 bar optimum and "
     "falls at 350 bar, where transient forcing overtakes the sealing "
     "and entrainment gains.")
table(["Pressure bar", "Score", "Stages", "Alpha deg", "Gap um",
       "Viscosity cSt", "Membrane", "Sealing", "Stability"],
      [[r["pressure_bar"], r["score_permille"], r["stages"],
        r["alpha_deg"], r["gap_um"], r["viscosity_cst"],
        r["membrane_permille"], r["sealing_permille"],
        r["stability_permille"]] for r in COANDA["per_pressure"]], 11)
doc.add_heading("5.4 Pareto frontier and sensitivity", level=2)
para(f"Pareto frontier among the sweep scalarisation candidates and "
     f"per-pressure winners, on sealing, shear reduction, entrainment "
     f"and stability: {len(COANDA['pareto'])} nondominated "
     f"configurations. The frontier trades pressure against stability "
     f"and gap against entrainment; its top entries:")
table(["Score", "Sealing", "Shear", "Entrainment", "Stability",
       "Stages", "Alpha", "Gap um", "Bar"],
      [[r["score_permille"], r["sealing_permille"],
        r["shear_reduction_permille"], r["entrainment_permille"],
        r["stability_permille"], r["stages"], r["alpha_deg"],
        r["gap_um"], r["pressure_bar"]] for r in COANDA["pareto"][:12]], 11)
para("Sensitivity, one factor at a time around the winner across its "
     "declared grid, score range in permille. The channel gap is the "
     "dominant parameter, then cone angle, honeycomb and viscosity; "
     "pressure, density and micro-channels move the score least once "
     "the geometry is right. Geometry first, as the architecture says.")
table(["Parameter", "Min score", "Max score", "Range"],
      [[r["parameter"], r["min_score"], r["max_score"], r["range"]]
       for r in COANDA["sensitivity"]], 12)
doc.add_heading("5.5 Failure boundary: where inversion collapses", level=2)
para("Minimum cone half-angle that still inverts, equal pattern, "
     "reference fluid 100 bar, 850 kg/m3, 55 cSt, honeycomb 600, "
     "membrane 500, micro-channel 500 permille. Below the tabulated "
     "angle the inversion index is negative: the jet re-adheres, the "
     "cushion collapses, and classic Coanda wall friction returns. "
     "One stage needs 23 degrees at a 20 um gap; five stages invert "
     "from 5 degrees at the same gap and from 2 degrees at 350 um. "
     "Staging is what buys inversion at gentle angles and tight gaps.")
table(["Stages", "Gap 20 um", "Gap 50 um", "Gap 100 um", "Gap 200 um",
       "Gap 350 um", "Gap 500 um"],
      [[r["stages"], r["gap_20um_min_alpha_deg"],
        r["gap_50um_min_alpha_deg"], r["gap_100um_min_alpha_deg"],
        r["gap_200um_min_alpha_deg"], r["gap_350um_min_alpha_deg"],
        r["gap_500um_min_alpha_deg"]]
       for r in COANDA["failure_boundary"]], 12)
doc.add_heading("5.6 Honest limits of this section", level=2)
bullets([
    "The sweep proves the declared integer model: geometry, control "
    "thresholds, sealing accounting, section continuity and the "
    "failure boundary inside the model. It does not prove physical "
    "friction, leakage, cavitation, vortex stability in transient, "
    "material fatigue or hydrogen/ammonia combustion kinetics.",
    "Real friction, real leakage at 5-100 bar and up to the declared "
    "350 bar, cavitation onset and transient vortex behaviour require "
    "CFD and bench measurement. No bench data is invented here.",
    "Honeycomb, membrane and micro-channel coefficients are declared "
    "design coefficients. Their physical values must be measured; the "
    "sweep shows where they matter, not what they are.",
    "The optimum is maximal inside the declared grid and declared "
    "weights (sealing 300, shear 250, entrainment 200, stability 200, "
    "inversion 100, complexity and L = 0 penalties). Different "
    "weights move the winner along the Pareto frontier, by design.",
])

doc.add_heading("5.7 Self-rebalancing under fluctuating input: "
                "the roly-poly principle", level=2)
para("The input is naturally fluctuating. It does not arrive as a "
     "straight, constant line: it pushes variably, from changing "
     "angles, with intensity changing moment to moment. The system "
     "does not force an artificial straight line and does not depend "
     "on seals, gaskets or improvised adjustments. It works as a "
     "roly-poly, the hopa-mitica: however fluctuating the input, and from whichever "
     "direction it pushes, the geometry, the sealing, the fluid "
     "cushion and the fixed loops absorb the oscillation and return "
     "the system to equilibrium on its axis and its rule, L = 0. "
     "It is not a rigid system that breaks at the first oscillation, "
     "and it is not an adaptive system that changes its rules with "
     "the wind. There is no adaptive factor anywhere in this model: "
     "the rule parameters are fixed before each sequence and are "
     "proven identical after it by fingerprint. Only the state "
     "moves; the state returns. Sealing is by exact geometry with "
     "no parasitic play and no wearing seal rings: the enclosed "
     "volume and working mass stay constrained inside the geometry, "
     "and the flow is guided by form and balance.")
para("The transient model is deterministic and integer-only, built "
     "on the Inverse Coanda coefficients of Section 5.1. The "
     "fluctuating impulse follows a fixed pulse 4-6-8-9 sign and "
     "magnitude pattern, held for a declared number of ticks per "
     "step, pushing at a declared angle from the channel axis. "
     "State: lateral displacement in permille of the channel gap "
     "(1000 is wall contact and collapse back to classic adhesion), "
     "its velocity, and the coupled pressure state. Pressure "
     "conduction is inside the model, not beside it: pressure "
     "itself changes as a function of the fluctuation. The axial "
     "impulse component feeds pressure in and out; displacement "
     "narrows one side and raises the pressure target through the "
     "sealing coefficient; motion toward the wall compresses; "
     "entrainment conducts pressure back toward nominal. Pressure "
     "in turn scales the restoring stiffness and the dynamic "
     "sealing barrier, with fixed declared coefficients. Restoring "
     "stiffness comes from the inversion index and cushion; damping "
     "is fluid-fluid shear in the cushion. Each sequence applies "
     "256 ticks of fluctuating input, then releases it and watches "
     "192 ticks of return. Outcomes: RETURNS, settles in the L = 0 "
     "capture band of 5 permille and seats to exact zero; BOUNDED, "
     "never topples but still oscillates at the end; COLLAPSE, wall "
     "contact, pressure below 250 or above 2500 permille of nominal, "
     "or no inversion to begin with.")
doc.add_picture(str(ROOT / "cfa-roly-poly-diagram.png"), width=Inches(6.7))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
para("Figure 3. Roly-poly self-rebalancing: displacement and coupled "
     "pressure under fluctuating input, then release and return to "
     "L = 0 with rules unchanged.", 13, False,
     WD_ALIGN_PARAGRAPH.CENTER, italic=True)
para(f"The stability basin was swept whole: 5 stage counts x 7 cone "
     f"angles x 6 gaps x 7 pressure regimes x 22 fluctuation "
     f"amplitudes (0-210 permille of gap per tick squared) x 5 "
     f"periods (hold 1, 2, 4, 8, 16 ticks) x 6 push angles = "
     f"{ROLY['sequences']:,} fluctuating sequences, each simulated "
     f"exactly once with declared NumPy int64 vectorisation of the "
     f"same integer arithmetic printed in Section 6.3, cross-checked "
     f"against the pure-Python simulator. Result: "
     f"{ROLY['returns']:,} sequences return to L = 0 "
     f"({ROLY['returns'] * 1000 // ROLY['sequences']} permille), "
     f"{ROLY['bounded']:,} stay bounded, {ROLY['collapse']:,} "
     f"collapse. Return after release takes a median of "
     f"{ROLY['return_ticks'][1]} ticks, 90th percentile "
     f"{ROLY['return_ticks'][2]} ticks. The basin is not a straight "
     f"line: slow, sustained pushes at hold 8 and 16 topple far "
     f"more than fast fluctuation at hold 1, because a sustained "
     f"push has time to walk the jet to the wall, while fast "
     f"alternation is absorbed by the cushion. That is the "
     f"roly-poly behaviour in numbers: it is the sustained, "
     f"one-sided push that threatens, not fluctuation itself.")
table(["Hold ticks", "Sequences", "Returns", "Bounded", "Collapse"],
      [[str(r[0]), f"{r[1]:,}", f"{r[2]:,}", f"{r[3]:,}", f"{r[4]:,}"]
       for r in ROLY["by_hold"]], 12)
para("Staging widens the basin, as it widens inversion itself: "
     "returns rise from 82,048 sequences at one stage to 117,354 "
     "at five stages, and collapse falls from 99,871 to 69,117. "
     "Push angle narrows it: returns fall from 121,931 at axial "
     "push to 63,634 at 75 degrees, because the lateral component "
     "grows. Pressure regime helps mildly: returns rise from "
     "70,766 at 5 bar to 76,880 at 300 bar, then ease at 350 bar, "
     "the same optimum shape as the Section 5 sweep.")
table(["Stages", "Sequences", "Returns", "Bounded", "Collapse"],
      [[str(r[0]), f"{r[1]:,}", f"{r[2]:,}", f"{r[3]:,}", f"{r[4]:,}"]
       for r in ROLY["by_stages"]], 12)
para("At the maximal-fit configuration of Section 5.2 (5 stages, "
     "16 degrees, 100 um gap, 300 bar; stiffness 146, damping 46, "
     "conduction 129), pushed at 45 degrees: fast fluctuation at "
     "hold 1 is absorbed at every amplitude in the grid, up to "
     "210, with maximum tilt only 207 permille and pressure swing "
     "890-1232 permille of nominal. At hold 4 the boundary is "
     "amplitude 100 absorbed (tilt 993 permille, pressure "
     "946-1701) and 110 topples. At hold 8, amplitude 50 absorbed "
     "and 60 topples. At hold 16, 100 absorbed and 110 topples. "
     "The worked example in Figure 3, amplitude 80 at hold 4, "
     "tilts to 812 permille, pressure swings 967-1522 permille of "
     "nominal (a swing of 555), overshoot after release 540 "
     "permille, and it seats back to exact L = 0 191 ticks after "
     "release, rule fingerprint identical before and after. "
     "Energy accounting in declared units: 1,564,675 in, 387,205 "
     "dissipated in cushion shear, peak stored 48,132 returned "
     "through the restoring geometry.")
table(["Hold", "Max amplitude absorbed", "First collapse",
       "Tilt at max absorbed", "Pressure at max absorbed"],
      [[str(r[0]), str(r[1]), str(r[2]) if r[2] else "none in grid",
        str(r[4]), f"{r[5]}-{r[6]}"] for r in ROLY["winner_by_hold"]], 12)
para("Pressure swing across the whole basin: returning sequences "
     "swing a median of 228 permille of nominal, bounded 539, "
     "collapsing 496; the extremes reach 251-2399 permille among "
     "returns and 147-2639 among collapses, where the declared "
     "pressure floor and ceiling are themselves collapse "
     "boundaries. Pressure is therefore not a constant behind the "
     "geometry: it conducts, compresses, relieves through "
     "entrainment, stiffens the restoring force when it rises and "
     "softens it when it falls, and the sealing barrier rises and "
     "falls with it, all by fixed coefficients. The honest limit "
     "of Section 5.6 stands unchanged: this proves the declared "
     "integer transient model and its basin boundaries. Real "
     "transient vortex stability, real pressure conduction in "
     "metal and fluid, cavitation under swing and material "
     "endurance remain CFD and bench quantities. No bench data is "
     "invented here.")

doc.add_heading("6. Reference implementation", level=1)
para(f"Complete and runnable. The printed code is line-identical to the "
     f"tested code ({len(CODE.splitlines())} lines). Standard library: "
     f"hashlib, dataclasses. The Inverse Coanda sweep module follows "
     f"in Section 6.2 and the roly-poly transient module in "
     f"Section 6.3.")
doc.add_heading("6.1 CFA engine code", level=2)
for line in CODE.splitlines():
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(line if line else " ")
    r.font.name = "Consolas"; r.font.size = Pt(9)
    rPr = r._element.get_or_add_rPr()
    rf = rPr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rPr.append(rf)
    rf.set(qn("w:eastAsia"), "Consolas")


doc.add_heading("6.2 Inverse Coanda sweep code", level=2)
para(f"Complete and runnable. Printed code is line-identical to the "
     f"tested sweep module ({len(COANDA_CODE.splitlines())} lines). "
     f"Running it prints the scaled-down deterministic reproduction; "
     f"sweep_full() evaluates the full "
     f"{COANDA['variants_evaluated']:,}-variant grid with declared "
     f"NumPy int32 vectorisation.")
for line in COANDA_CODE.splitlines():
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(line if line else " ")
    r.font.name = "Consolas"; r.font.size = Pt(9)

doc.add_heading("6.3 Roly-poly transient code", level=2)
para(f"Complete and runnable after Section 6.2, which defines "
     f"evaluate(). Printed code is line-identical to the tested "
     f"module ({len(ROLY_CODE.splitlines())} lines). Running it "
     f"prints the scaled-down basin reproduction; sweep() evaluates "
     f"the full {ROLY['sequences']:,}-sequence basin with declared "
     f"NumPy int64 vectorisation.")
for line in ROLY_CODE.splitlines():
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(line if line else " ")
    r.font.name = "Consolas"; r.font.size = Pt(9)

doc.add_heading("7. Demo output, as run", level=1)
for line in demo_out.splitlines():
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(line if line else " ")
    r.font.name = "Consolas"; r.font.size = Pt(10)

for line in (f"roly-poly basin: {ROLY['sequences']:,} sequences, "
             f"{ROLY['returns']:,} return to L=0, {ROLY['bounded']:,} bounded, "
             f"{ROLY['collapse']:,} collapse",
             f"roly-poly tests: {len(roly_results)}/{len(roly_results)} passed"):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(line)
    r.font.name = "Consolas"; r.font.size = Pt(10)

doc.add_heading("8. Verification", level=1)
para(f"{NTESTS} boundary tests, all passed ({len(results)} engine + "
     f"{len(coanda_results)} Inverse Coanda + "
     f"{len(roly_results)} roly-poly transient): exact thresholds and one "
     "step beyond, zero and negative inputs, float and boolean "
     "rejection, forged seal quarantine, journal tamper detection, "
     "exact-full capacity with overflow journalled rather than deleted, "
     "and determinism identical on repeated runs. The journal is the "
     "sole memory; history is never deleted.")
para("What remains open is stated openly: bench measurement of "
     "friction, sealing, leakage, combustion kinetics for hydrogen and "
     "ammonia, thermal capacity and material endurance. Those are "
     "physical proofs no document can replace.")
for line in ATTR:
    para(line, 15, True)
para(LICENCE, 13)
out = ROOT / "cfa-logos-dual-engine.docx"
doc.save(out)
words = sum(len(p.text.split()) for p in doc.paragraphs)
print(out, "paragraphs", len(doc.paragraphs), "tables", len(doc.tables),
      "words~", words, "tests", NTESTS, "code_lines", len(CODE.splitlines()))

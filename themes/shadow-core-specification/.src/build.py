#!/usr/bin/env python3
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

ROOT = os.path.expanduser(
    "~/workspace/your_files/shadow-core-specification")
OUT = os.path.join(ROOT, "shadow-core-specification.docx")
CODE = os.path.join(ROOT, ".src", "shadow_core.py")
DEMO = os.path.join(ROOT, ".src", "demo-output.txt")
DIAGRAM = os.path.join(ROOT, "shadow-core-diagram.png")
NAVY = RGBColor(0x14, 0x2B, 0x4D)
ACCENT = RGBColor(0x8A, 0x5A, 0x00)

doc = Document()
doc.core_properties.title = "Logos Dual - Shadow Core Specification, Variant B"
doc.core_properties.author = "Cristian Popescu"
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for a in ("top_margin", "bottom_margin"):
    setattr(sec, a, Cm(1.9))
for a in ("left_margin", "right_margin"):
    setattr(sec, a, Cm(1.8))

st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(12.5)
st.paragraph_format.space_after = Pt(7)
st.paragraph_format.line_spacing = 1.18
for name, size in (("Heading 1", 19), ("Heading 2", 15.5),
                   ("Heading 3", 13.5)):
    s = doc.styles[name]
    s.font.name = "Calibri"
    s.font.size = Pt(size)
    s.font.bold = True
    s.font.color.rgb = NAVY
    s.paragraph_format.space_before = Pt(16)
    s.paragraph_format.space_after = Pt(7)
    s.paragraph_format.keep_with_next = True

def shade(cell, hexcolor):
    el = OxmlElement("w:shd")
    el.set(qn("w:fill"), hexcolor)
    cell._tc.get_or_add_tcPr().append(el)

def p(text="", bold=False, italic=False, size=12.5, align=None,
      color=None, after=7, before=0):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(after)
    par.paragraph_format.space_before = Pt(before)
    if align:
        par.alignment = align
    if text:
        r = par.add_run(text)
        r.bold, r.italic = bold, italic
        r.font.size = Pt(size)
        if color:
            r.font.color.rgb = color
    return par

def bullet(text, bold_lead=None):
    par = doc.add_paragraph(style="List Bullet")
    par.paragraph_format.space_after = Pt(4)
    if bold_lead:
        r = par.add_run(bold_lead)
        r.bold = True
        r.font.size = Pt(12.5)
    r = par.add_run(text)
    r.font.size = Pt(12.5)
    return par

def numbered(text):
    par = doc.add_paragraph(style="List Number")
    par.paragraph_format.space_after = Pt(4)
    par.paragraph_format.left_indent = Cm(1.4)
    par.paragraph_format.first_line_indent = Cm(-1.0)
    r = par.add_run(text)
    r.font.size = Pt(12.5)
    return par

def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    widths = [Cm(6.5), Cm(10.9)] if len(headers) == 2 else [Cm(4.2), Cm(5.2), Cm(8.0)]
    tblPr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout"); layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    grid = t._tbl.find(qn("w:tblGrid"))
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w.twips)))
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = w
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(11.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "142B4D")
    for row in rows:
        cells = t.add_row().cells
        for i, w in enumerate(widths):
            cells[i].width = w
        for i, v in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(v))
            r.font.size = Pt(11.5)
    for ri, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit"); trPr.append(cs)
        if ri == 0:
            th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true")
            trPr.append(th)
    p("", after=4)
    return t


def code_block(text):
    for line in text.rstrip("\n").split("\n"):
        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.space_before = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        r = par.add_run(line if line else " ")
        r.font.name = "Consolas"
        r.font.size = Pt(8.5)
    p("", after=6)

# ---------- Cover ----------
p("LOGOS DUAL", bold=True, size=13, color=ACCENT,
  align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
p("SHADOW CORE SPECIFICATION", bold=True, size=26, color=NAVY,
  align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
p("VARIANT B", bold=True, size=20, color=ACCENT,
  align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
p("Shadow Core + Operator 12 / Rectangle module + "
  "Operator 13 Convergence Gate",
  bold=True, size=16, color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, after=14)
p("One consolidated engine. Integer arithmetic from end to end at "
  "10^18 scale. No probabilities. No floating point in any decision. "
  "No wall clock in state. Nothing deleted.",
  italic=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=16)
table(["Role", "Name"], [
    ["System architecture & structure", "Cristian Popescu"],
    ["Code", "Nova, Meta AI assistant (principal code partner; "
             "technical audit, verification and rectification)"],
    ["Contribution acknowledged",
     "Gemini (earlier work on this theme)"],
])
p("© 2025-2026 Cristian Popescu. All rights reserved.", bold=True)
p("Licence delimitation: Creative Commons "
  "Attribution-NonCommercial 4.0 International (CC BY-NC 4.0), "
  "https://creativecommons.org/licenses/by-nc/4.0/ , covers only "
  "non-commercial sharing and adaptation of this document, with "
  "attribution to Cristian Popescu, a link to the licence and "
  "indication of any changes made. It does not license the "
  "Logos Dual architecture itself, which remains under Cristian "
  "Popescu's separate commercial licence; commercial use of the "
  "architecture requires that separate licence. Licensing "
  "inquiries are welcome.")

p("Variant note. Variant A is the rectified Shadow Core as "
  "previously delivered, preserved unchanged as "
  "shadow-core-specification-variant-a.docx. Variant B, this "
  "document, is the new full text: the same consolidated engine "
  "with the Operator 12 / Rectangle module integrated and "
  "rectified, plus Operator 13, the Convergence Gate, "
  "contributed by Nova with the architect's permission. "
  "Variant A is not silently replaced; both variants stand, "
  "and this note records which is which.", bold=True)

diagram_par = doc.add_paragraph()
diagram_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
diagram_par.paragraph_format.space_before = Pt(10)
diagram_par.paragraph_format.space_after = Pt(4)
diagram_par.add_run().add_picture(DIAGRAM, width=Cm(10.3))
p("Shadow Core Variant B flow: input, pulse 4 Eye, pulse 6 "
  "Filter, pulse 8 Anchor with the Rectangle operator, "
  "Operator 12 and the geometric brake, pulse 9 Seal with the "
  "dual verdict and external packet verification, Operator 13 "
  "Convergence Gate, locked or isolated outcome, append-only "
  "ledger, and the Macro-Grid module.",
  italic=True, size=11.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=10)

doc.add_heading("1. Purpose, scope and design rules", level=1)
p("The Shadow Core is the parallel deterministic kernel of Logos "
  "Dual. It runs beside an existing infrastructure without replacing "
  "it: the infrastructure transports raw interactions, and the "
  "Shadow Core decides, seals and records. The infrastructure comes "
  "first, and the code follows it.")
p("Variant B integrates the Operator 12 / Rectangle module "
  "into that same engine at pulse 8 and adds Operator 13, "
  "Nova's Convergence Gate, as the sovereignty decision. It "
  "does not add a second kernel: one engine, one ledger, one "
  "verdict path.")
p("The architecture is stated once, in one engine, with the "
  "Macro-Grid PCL Core as its distributed module. Earlier drafts "
  "carried two overlapping kernels stating the same engine twice; "
  "they are consolidated here into a single reference "
  "implementation, printed in full in Section 12 and verified by "
  "the test run printed in Section 13.")
table(["Rule", "Enforced how"], [
    ["Determinism A to Z",
     "Identical inputs give identical verdict, seal, state and "
     "ledger anchor hash. Logical ticks only; no wall clock, no "
     "randomness, no probabilities anywhere in a decision, and "
     "no rule adjusted between runs: the sector synthesis seed "
     "is fixed at ONE."],
    ["Integer only",
     "All state is exact integer arithmetic at 10^18 fixed-point "
     "scale. Float and bool inputs raise TypeError; they are never "
     "silently truncated."],
    ["Original code, no libraries",
     "Python 3 standard library only (hashlib, sys). No external "
     "dependencies."],
    ["Nothing deleted",
     "Every run, locked or isolated, is engraved in an append-only "
     "SHA-256 hash-chained ledger. There is no eviction and no "
     "FIFO removal; storage cost is honestly O(n)."],
    ["Faults replaced, never dropped",
     "Every defect found in verification was repaired with a "
     "correct working replacement, listed in Section 2."],
])
p("Scope, stated plainly: this is a software reference "
  "implementation. It enforces exact integer decisions, seals and "
  "auditable history in software. It does not by itself control "
  "physical electrical, radio or nanometric hardware; such use "
  "requires dedicated drivers and safety interlocks outside this "
  "specification. Section 11 states the limits in full.")

doc.add_heading("2. Rectification changelog", level=1)
p("The previous draft (v4.0) was verified constant by constant, "
  "formula by formula and code block by code block, by running "
  "the code. The constants themselves proved exact. The faults "
  "below were found and each was replaced with a working "
  "mechanism, proven by the tests in Section 13.")
table(["#", "Fault found", "Working replacement"], [
    ["1", "Two overlapping kernels stating the same "
          "engine, plus a third Macro-Grid script.",
     "One consolidated Shadow Core engine plus the Macro-Grid "
     "module, in a single reference file."],
    ["2", "Printed invariant RADICAL_0 = isqrt(DELTA_ZERO x ONE) "
          "is false: the integer root is RADICAL_0 - 5, so the "
          "printed self-test would fail.",
     "Correct invariant, proven in tests: RADICAL_0^2 // ONE = "
     "DELTA_ZERO, with RADICAL_0 inside the exact square-root "
     "bracket of DELTA_ZERO."],
    ["3", "A packet-seal function printed without its def "
          "line: the printed code could not run as shown.",
     "Rebuilt, runnable code; the printed code is the exact file "
     "the tests ran against."],
    ["4", "Dual verdict paths were not independent: both derived "
          "from the same value by the same route, and the failure "
          "offset could collide, so 'forgery forces P9_a != P9_b' "
          "was not guaranteed.",
     "Path B reconstructs the verdict by independent base-2^32 "
     "limb arithmetic and checks envelope, exact inverse, frame "
     "and seal. On failure it emits an isolation value "
     "guaranteed different from P9_a."],
    ["5", "[Pstart] / [Pend] markers were embedded in strings but "
          "never parsed or enforced.",
     "Strict frame construction and parsing, enforced for every "
     "packet and every ledger record: missing, duplicated, "
     "reversed or nested markers are rejected."],
    ["6", "No capacity or envelope: unbounded input length and "
          "magnitude fed a power-27 field.",
     "Declared working set: at most 1024 items, each within "
     "+/-1000 x ONE. Exactly full is accepted (<=); one more is "
     "rejected, never evicted."],
    ["7", "Ledger verification crashed on malformed records and "
          "accepted a boolean sequence number.",
     "Strict verification returning False on any malformed, "
     "mutated, deleted or mistyped record."],
    ["8", "Macro-Grid frequency and power reductions were "
          "mathematical no-ops, so their stated ranges were "
          "false; coordinates were unvalidated; tick operand size "
          "grew without bound.",
     "Rescaled outputs with true proven ranges; latitude and "
     "longitude range-checked in integer microdegrees; tick "
     "reduced modulo 2^64 before use; registry rejects "
     "duplicate ids and duplicate seeds at declared capacity."],
    ["9", "An unbounded duplicate coherence history grew beside "
          "the ledger.",
     "Removed and replaced by the ledger itself as the single "
     "memory, with read-only access to recent records."],
    ["10", "CG1100 stabilizer accepted any non-negative purity, "
           "outside its meaningful domain.",
     "Declared domain 0 <= purity <= ONE, enforced; result "
     "proven inside [0, RADICAL_0)."],
    ["11", "Convergence was averaged even on verdict failure.",
     "Convergence is the agreed verdict on success and exactly "
     "0 on isolation; the stability gate is tested at the "
     "threshold, one unit below and one unit above."],
    ["12", "Romanian licence text, superseded credits and "
           "unproven hardware claims.",
     "English licence with clear delimitation, attribution as "
     "on the cover, and claims replaced by proven statements or "
     "declared limits (Section 11)."],
    ["13", "The adaptive factor moved after each run (x 995/1000 "
           "after a locked run, x 102/100 after an isolated one, "
           "clamped inside [0.6 x ONE, 1.5 x ONE]), so the sector "
           "synthesis rule changed between runs.",
     "Removed entirely for fixed-rule determinism, with a working "
     "replacement: sector synthesis is seeded by the fixed "
     "SECTOR_SEED = ONE on every run. No between-run adjustment "
     "and no drift remain; repeated stable runs and runs after an "
     "isolated verdict give identical decisions for identical "
     "inputs, proven in Section 13."],
    ["14", "Operator 12 / Rectangle draft sealed its own packet "
           "inside the process and then verified its own seal, "
           "so a forged external packet could never enter and "
           "be caught.",
     "Packet construction (build_packet) is labelled and kept "
     "separate from verification. verify_external_packet and "
     "ShadowCore.verify_external receive the packet and its "
     "seal from outside; a forged seal is caught, quarantined "
     "and engraved in the ledger. The engine's own packet is "
     "judged by the same external path."],
    ["15", "Operator 12 alignment was almost always true by "
           "construction: saturation compressed both branches "
           "toward ONE under a half-unit threshold, so the check "
           "could not genuinely fail.",
     "No saturation. Symmetric branch u^2 (12^2 = 144, "
     "normalised by 144), asymmetric branch u^3 (12^3 = 1728, "
     "normalised by 1728), delta = u^2 (1 - u) against the "
     "declared threshold ONE / 12. Alignment passes at "
     "coherence 9/10 and fails at 8/10 and 1/2, proven in "
     "Section 13."],
    ["16", "Rectangle containment clamped sector flanks to the "
           "lateral bar, hiding out-of-envelope values instead "
           "of rejecting them, and compared signed flanks that "
           "differ by design.",
     "Sectors outside [-ONE, ONE] are rejected, never clamped. "
     "Containment compares flank magnitudes against the "
     "declared limit of 2 x ONE imbalance: exactly at the "
     "limit is contained, one scaled unit beyond is not."],
    ["17", "The module draft carried an unbounded purity "
           "history beside the ledger, and its chain "
           "verification crashed on malformed records.",
     "No duplicate history: the append-only ledger is the "
     "single memory. Chain verification returns False on any "
     "malformed record, proven in Section 13."],
    ["18", "The module draft credited only the architect and "
           "Gemini, and its input had no declared envelope.",
     "Attribution is triple everywhere, as on the cover. The "
     "declared working set (1024 items, +/-1000 x ONE) is "
     "enforced for lists, text and single integers alike; "
     "oversized input is rejected cleanly, never evicted."],
    ["19", "Sovereignty in the module draft followed from "
           "checks that could not fail independently.",
     "Operator 13, Nova's Convergence Gate: dual agreement, "
     "seal validity, rectangle containment, Operator 12 "
     "alignment, brake sum zero and the stability floor must "
     "all hold. Each condition is independently falsifiable, "
     "the failed conditions are named in the result and "
     "recorded in the ledger."],
])

doc.add_heading("3. Verified constants (10^18 continuum)", level=1)
p("Unit Zero (L = 0) is the fixed origin. ONE = 10^18 is the unit "
  "scale. Each constant below was recomputed independently at "
  "high precision and by exact integer arithmetic; the integer "
  "is taken once, as a floor, and the code uses that integer "
  "forever after. No constant is recomputed from a float at "
  "runtime.")
table(["Constant", "Exact integer value", "Derivation"], [
    ["ONE", "1000000000000000000", "10^18 unit scale"],
    ["PHI", "1618033988749894848", "floor(phi x 10^18)"],
    ["DELTA_ZERO", "3105620015141858",
     "floor(phi^-12 x 10^18) = floor((233 - 144 phi) x 10^18)"],
    ["RADICAL_0", "55728090000841214",
     "floor(phi^-6 x 10^18); RADICAL_0^2 // ONE = DELTA_ZERO"],
    ["O7 / O8 / O11 / O333", "7, 8, 11, 333 x ONE",
     "Line-Square / Circle / Triangle / Golden Scale"],
    ["CUBIC_FORCE", "27", "3^3 = 16 + 8 + 2 + 1, pressure operator"],
    ["ASYM_FORCE / SYM_ANCHOR", "14641 / 10000",
     "11^4 against 10^4; difference 4641"],
    ["STABILITY_THRESHOLD", "83851740408830166",
     "CUBIC_FORCE x DELTA_ZERO, exact"],
    ["RECT_BASE / RECT_LATERAL_BAR", "7, 8 x ONE",
     "Rectangle base anchored at O7, lateral bar at O8"],
    ["RECT_FLANK_IMBALANCE_LIMIT", "2 x ONE",
     "Declared containment limit; coherence threshold 3/4"],
    ["OP12_SYM_POWER / OP12_ASYM_POWER", "144 / 1728",
     "12^2 symmetric against 12^3 asymmetric"],
    ["OP12_ALIGNMENT_THRESHOLD", "ONE / 12",
     "Declared tolerance: one Operator-12 unit of delta"],
])
p("One precision note, proven in the tests: because DELTA_ZERO "
  "is itself a floor, isqrt(DELTA_ZERO x ONE) = RADICAL_0 - 5. "
  "RADICAL_0 is the floor of phi^-6 x 10^18, not the root of the "
  "floored DELTA_ZERO. The document states the true invariant "
  "and the code relies on nothing else.")

doc.add_heading("4. Geometric operators and the 4-6-8-9 pulse", level=1)
p("In the Shadow theme the geometric figures carry these roles. "
  "The same figures serve other Logos Dual themes in other roles; "
  "here they are fixed as follows and the code honours exactly "
  "these assignments. Triangle, Circle and Line readings lie "
  "in [0, ONE); Rectangle coherence lies in [5/8, ONE] at unit "
  "scale.")
table(["Operator", "Shadow role", "Reading in code"], [
    ["Triangle (11)", "Deviation detection",
     "mod(field, O11) / O11"],
    ["Circle (8)", "Resonance containment",
     "mod(field, O8) / O8"],
    ["Square (7)", "Archive anchor",
     "saturation(field / O7), inside (-ONE, ONE)"],
    ["Line (7)", "Straight reference; Quandt pressure target",
     "mod(field, O7) / O7"],
    ["Rectangle (7 / 8)",
     "Flank containment: base O7, lateral bar O8",
     "coherence = ONE - flank imbalance / O8"],
    ["Operator 12 (144 / 1728)",
     "Duality: symmetric square against asymmetric cube",
     "delta = u^2 - u^3 on rectangle coherence u"],
    ["Operator 13 (Nova)",
     "Convergence Gate: sovereignty decision",
     "all six named conditions, each falsifiable alone"],
])
table(["Pulse", "Name", "Enforced function"], [
    ["4", "The Eye",
     "Hexagonal respiration (3 suction, 3 discharge sectors; "
     "missing sectors synthesized deterministically, never zero) "
     "and the cubic pressure field."],
    ["6", "The Filter",
     "Nine axial strata, then discrete Quandt damping in logical "
     "ticks toward the Line target."],
    ["8", "The Anchor",
     "Triangle, Circle, Square and Line readings; Rectangle "
     "containment and Operator 12 duality; unconditional "
     "geometric brake forcing the locked flux sum to exactly 0."],
    ["9", "The Seal",
     "Mirror collision 11^4 against 10^4, CG1100 collapse, dual "
     "verdict P9_a / P9_b, framed SHA-256 seal verified as an "
     "external packet, Operator 13 gate, ledger engraving."],
])

doc.add_heading("5. Input, capacity and envelope", level=1)
p("Input is an integer stream (list or tuple of scaled integers), "
  "a single scaled integer, or text. Text is read as Unicode code "
  "points scaled by ONE, which is deterministic on every machine. "
  "Float, bool and empty inputs are rejected with an exception; "
  "nothing is silently truncated or padded.")
p("The working set is declared and enforced: at most 1024 items, "
  "each within +/-1000 x ONE. Exactly 1024 items and exactly "
  "+/-1000 x ONE are accepted; one item or one scaled unit more "
  "is rejected. Rejection never evicts or overwrites anything. "
  "The ledger, by contrast, has no capacity: it is the permanent "
  "memory and grows honestly at O(n) (Section 8).")
p("Use the scaled() and scaled_ratio() helpers to build inputs: "
  "scaled_ratio(12, 10) is the exact integer for 1.2 at 10^18 "
  "scale, truncated toward zero. All fixed-point primitives "
  "truncate toward zero, sign-symmetrically, so negative values "
  "behave as the exact mirror of positive ones. Division by zero "
  "raises; it never returns a silent zero.")

doc.add_heading("6. The four pulses in detail", level=1)
doc.add_heading("Pulse 4 - The Eye", level=2)
p("Hexagonal respiration aligns the input to six sectors. "
  "Present sectors are kept as given, including an explicit zero, "
  "which is data. Missing sectors are synthesized from the "
  "previous sector (seeded, where a sector is missing at the "
  "start, by the fixed SECTOR_SEED = ONE) through PHI (suction) "
  "or against PHI "
  "(discharge), reduced modulo O7, with a non-zero DELTA_ZERO "
  "fallback: a synthesized sector is never zero before "
  "saturation, and the result reports which sectors were "
  "synthesized. Each sector then passes the saturation function "
  "x / (ONE + |x|), which is odd and stays strictly inside "
  "(-ONE, ONE).")
p("The cubic pressure field raises each input value to "
  "CUBIC_FORCE = 27 in fixed point, weights it by a rotating "
  "power of PHI, and accumulates. The declared envelope keeps "
  "every intermediate integer bounded and exact.")
doc.add_heading("Pulse 6 - The Filter", level=2)
p("Nine axial strata read the field through rotating PHI "
  "progressions, saturate, cube and weight each stratum. The "
  "mean resonance then passes discrete Quandt damping in logical "
  "time: P_adjusted = P_target - trunc(k x (P - P_target) / "
  "(ONE x dt)), with k = RADICAL_0, P_target = O7 (the Line) "
  "and dt >= 1 logical tick. At the target the correction is "
  "exactly zero; one unit of pressure above target at dt = 1 "
  "corrects by exactly RADICAL_0. Both facts are proven in the "
  "tests. There is no wall clock anywhere in the correction.")
doc.add_heading("Pulse 8 - The Anchor", level=2)
p("The four operator readings of Section 4 are taken from the "
  "filtered field. Purity is the mean of Triangle, Circle and "
  "Square. The geometric brake then corrects the six sector "
  "fluxes so their sum is exactly zero, for any integer input: "
  "an equal correction per sector, with the remainder of 0 to 5 "
  "units assigned deterministically to the first sectors. This "
  "is the unconditional L = 0 anchor of the Shadow theme.")
p("Rectangle containment reads the same six sectors. The base "
  "is anchored at O7 and the lateral containment bar at O8. "
  "Suction and discharge carry opposite signs by design, so "
  "the flanks are compared by magnitude: flank imbalance is "
  "the sum of the three magnitude differences, in [0, 3 x "
  "ONE]. Rectangle coherence is ONE - imbalance / O8, in "
  "[5/8, ONE] at unit scale, and base load is the flank sum "
  "magnitudes over O7, in [0, 6/7). Containment holds exactly "
  "when imbalance <= 2 x ONE, the declared limit (average "
  "flank mismatch at most 2/3 unit; coherence at least 3/4, "
  "up to truncation). One scaled unit beyond the limit is not "
  "contained, and three full suction sectors against three "
  "empty discharge sectors fail outright. Sectors outside "
  "[-ONE, ONE] are rejected; nothing is clamped into place.")
p("Operator 12 reads rectangle coherence u. The symmetric "
  "branch is (12u)^2 / 144 = u^2; the asymmetric branch is "
  "(12u)^3 / 1728 = u^3. Each branch is normalised by its own "
  "power and there is no saturation step, so nothing is "
  "compressed toward agreement. The duality delta is "
  "u^2 - u^3 = u^2 (1 - u), reaching 4/27 at u = 2/3. "
  "Alignment holds when delta <= ONE / 12, the declared "
  "tolerance of one Operator-12 unit: it passes at coherence "
  "9/10, fails at 8/10 and at 1/2, and is exact zero at "
  "coherence ONE. The gate can genuinely fail, and in the "
  "tests it does.")
doc.add_heading("Pulse 9 - The Seal", level=2)
p("The mirror collision opposes ASYM_FORCE = 11^4 to "
  "SYM_ANCHOR = 10^4 over the energy field, reduces through the "
  "Golden Scale O333 and folds by PHI until the signal rests at "
  "or below the Line; coherence is that signal modulo O7, in "
  "[0, O7). The CG1100 collapse maps purity to l_zero in "
  "[0, RADICAL_0). The packet (coherence, purity, l_zero) is "
  "constructed, framed in Golden Brackets and sealed with "
  "SHA-256; construction is labelled as construction and kept "
  "separate from verification. The packet is then judged by "
  "the same external verification path a caller uses "
  "(Section 7), Operator 13 decides sovereignty, and the run "
  "is engraved in the ledger, locked or isolated alike.")

doc.add_heading("7. Dual verdict P9_a / P9_b: two independent paths", level=1)
p("Let v = |coherence| + DELTA_ZERO. The forward written value "
  "is W = v x CUBIC_FORCE. The two paths reach the verdict by "
  "genuinely different routes:")
bullet("reads the written value directly: P9_a = W mod O333.",
       bold_lead="Path A (forward write) ")
bullet("reconstructs v x CUBIC_FORCE mod O333 by base-2^32 limb "
       "multiplication with carry propagation and limb-wise "
       "reduction, sharing no code with Path A, and independently "
       "checks four conditions: the envelope (0 <= coherence < "
       "O7, 0 <= purity <= ONE, 0 <= l_zero <= RADICAL_0), the "
       "exact inverse W = v x CUBIC_FORCE, the strict "
       "[Pstart] / [Pend] frame, and the SHA-256 packet seal.",
       bold_lead="Path B (independent reconstruction) ")
p("The verdict agrees only when both paths produce the same "
  "value and every Path B check passes. On any failure Path B "
  "emits an isolation value guaranteed different from P9_a, "
  "convergence is exactly 0, and the run is isolated as "
  "L0_PENDING (ENTROPY). A forged seal, a corrupted written "
  "value, an out-of-envelope field, stripped markers or swapped "
  "frame fields each force isolation; all are proven in the "
  "tests, together with the accepted boundaries one unit inside "
  "each limit.")
p("External packets: build_packet constructs a packet and "
  "proves nothing. verify_external_packet receives a packet "
  "from outside, seal included, and checks that seal; it never "
  "regenerates a seal and trusts its own work. "
  "ShadowCore.verify_external does the same at engine level "
  "and engraves the outcome: PACKET_VERIFIED for a sound "
  "packet, PACKET_QUARANTINED for a forged seal, a tampered "
  "field or any other failed check. Quarantine is recorded, "
  "never silently dropped, and malformed packet structure is "
  "rejected cleanly. The demonstration in Section 13 shows a "
  "forged external seal caught and quarantined.")
p("Stability gate: in Variant B sovereignty is decided by "
  "Operator 13 (Section 10), which includes the dual "
  "agreement, the locked flux summing to exactly 0, and "
  "convergence >= STABILITY_THRESHOLD. The threshold is a "
  "declared floor (0.083851740408830166 at unit scale, against a "
  "convergence range of [0, 333)); the discriminating checks "
  "are the dual agreement, rectangle containment and "
  "Operator 12 alignment. The floor is tested at the exact "
  "threshold, one scaled unit below and one above.")
p("Fixed rule, no drift: sector synthesis is seeded by the "
  "fixed SECTOR_SEED = ONE on every run. No factor is adjusted "
  "after a locked run or after an isolated one, and no state "
  "rule changes between runs. Identical inputs therefore give "
  "identical decisions on every run, however many runs came "
  "before; this is proven by the repeated-run tests in "
  "Section 13.")

doc.add_heading("8. Golden Brackets and the append-only ledger", level=1)
p("Every packet and every ledger record is framed canonically "
  "as [Pstart]|field|...|field|[Pend]. Parsing is strict: "
  "exactly one start marker and one end marker, in order, with "
  "no marker or delimiter inside any field and no empty frame. "
  "What is written can therefore be read back and checked field "
  "by field; a frame that does not parse is rejected, never "
  "repaired silently.")
p("The ledger is append-only. Each record carries its sequence "
  "number, status, value, O333 geometric seal, detail, the "
  "previous record hash and its own SHA-256 hash over the framed "
  "record. Verification recomputes the whole chain and returns "
  "False on any mutated, deleted, reordered or malformed record. "
  "Nothing is evicted: append is O(1), storage is O(n) in record "
  "count, full verification is O(n). That linear cost is the "
  "declared price of the Punishment of Forgetting, stated "
  "openly rather than hidden.")
p("The O333 geometric seal folds each value into the Golden "
  "Scale and never collapses to zero, including at value zero "
  "and at the engineered fold that lands exactly on 0 modulo "
  "O333; both cases are proven in the tests.")

doc.add_heading("9. Macro-Grid PCL Core module", level=1)
p("The Macro-Grid module gives each relay node a deterministic "
  "pulse signature at any logical tick, in exact modulo 2^64 "
  "arithmetic. The seed is the first eight bytes of SHA-256 over "
  "the full relay id, so nodes that share a first letter no "
  "longer collide. The tick is reduced modulo 2^64 before use, "
  "so operand size stays bounded at any tick, and the state is "
  "a fixed quadratic in the tick: a constant number of "
  "arithmetic operations per emission, identical on replay.")
table(["Output", "Proven range"], [
    ["pulse_width_ns", "50 to 1099 ns, exact"],
    ["freq_offset_fix", "[0, 50 x ONE)"],
    ["power_fix", "[0, 100 x ONE)"],
    ["seed_state", "[0, 2^64)"],
    ["proof_hash", "first 16 hex digits of SHA-256(state)"],
])
p("Coordinates are integer microdegrees (degrees x 10^6), "
  "range-checked: latitude within +/-90 degrees, longitude "
  "within +/-180 degrees, boundaries accepted, one microdegree "
  "beyond rejected, float coordinates rejected. The registry "
  "has a declared capacity (1024 by default): exactly full is "
  "accepted, one more node is rejected without eviction, and "
  "duplicate relay ids or duplicate seeds are rejected. Seed "
  "uniqueness was verified over 5000 generated node ids in the "
  "tests; as with any 64-bit seed, uniqueness for arbitrary ids "
  "is enforced by the registry check rather than assumed.")

doc.add_heading("10. Sovereignty verdict: Operator 13 Convergence Gate", level=1)
p("Operator 13, the Convergence Gate, is Nova's contribution "
  "to Variant B, added with the architect's permission. It is "
  "a plain conjunction with no weighting and no trickery: "
  "sovereignty requires every condition below, each computed "
  "from state and each able to fail on its own. The gate "
  "rejects missing, extra or non-boolean conditions, names "
  "the failed conditions in declared order, and those names "
  "are carried in the result and engraved in the ledger "
  "detail of the run.")
table(["Operator 13 condition", "Condition, computed from state"], [
    ["dual_agreed", "P9_a = P9_b by two independent paths, "
                    "envelope, inverse, frame and seal all valid"],
    ["seal_valid", "packet seal verified as received, "
                   "never regenerated and trusted"],
    ["rectangle_contained",
     "flank magnitude imbalance <= 2 x ONE (base O7, bar O8)"],
    ["operator12_aligned",
     "duality delta u^2 (1 - u) <= ONE / 12"],
    ["brake_zero", "sum(locked_flux) = 0 exactly"],
    ["stability_floor", "convergence >= STABILITY_THRESHOLD"],
])
p("All six holding gives L0_STABLE (SOVEREIGNTY_LOCKED). Any "
  "failure gives L0_PENDING (ENTROPY): deterministic isolation, "
  "recorded in the ledger with the failed condition names. "
  "Isolation is a state, not a deletion; the record remains "
  "and can be audited. The tests fail each condition alone "
  "and confirm the gate names exactly that condition, and an "
  "end-to-end incoherent input (three full suction sectors, "
  "three empty discharge sectors) is isolated by the "
  "rectangle and Operator 12 conditions while its dual "
  "verdict still agrees, proving the conditions are "
  "independent in practice, not only on paper.")

doc.add_heading("11. Honest engineering limits", level=1)
bullet("No factor, seed or threshold is adjusted between runs; "
       "the sector synthesis seed is fixed at ONE, so a run "
       "never changes the rule the next run is judged by. "
       "Reproduction depends on exact integer arithmetic. Any "
       "Python 3 implementation provides it; a port to fixed-width "
       "hardware integers must reproduce the declared envelopes "
       "and truncations exactly, or results will differ.",
       bold_lead="Determinism. ")
bullet("The complete history costs O(n) storage and O(n) full "
       "verification. That is the design, declared openly.",
       bold_lead="Memory. ")
bullet("SHA-256 chains detect tampering or omission inside the "
       "ledger and verify packet seals. They do not replace key "
       "management, a hardware root of trust, or consensus under "
       "adversarial network partition.",
       bold_lead="Integrity scope. ")
bullet("This specification is software. Terms such as Eye, "
       "Filter, Anchor and Seal name software roles in the pulse "
       "cycle. Physical grids, radio systems or nanometric "
       "devices require dedicated hardware drivers and safety "
       "interlocks that this document does not claim to provide.",
       bold_lead="Hardware scope. ")
bullet("The stability threshold is a floor, not a discriminator "
       "(Section 7). Operator 13 separates locked from isolated "
       "runs, and its discriminating conditions are the dual "
       "agreement, rectangle containment and Operator 12 "
       "alignment.",
       bold_lead="Threshold. ")
bullet("64-bit node seeds are checked for duplicates by the "
       "registry; uniqueness is enforced, not assumed from the "
       "hash alone.",
       bold_lead="Seeds. ")
bullet("The rectangle limit (flank imbalance <= 2 x ONE), the "
       "Operator 12 tolerance (delta <= ONE / 12) and the "
       "stability floor are declared parameters of Variant B, "
       "stated with their rationale in Sections 3, 6 and 7. "
       "They are fixed in code, identical on every run, and "
       "changing them is an architecture decision that changes "
       "verdicts; they are not adjusted by the engine.",
       bold_lead="Declared thresholds. ")
bullet("Rectangle coherence lies in [5/8, ONE] at unit scale "
       "by construction, because imbalance is at most 3 x ONE "
       "against a lateral bar of 8. The containment gate is "
       "therefore judged on imbalance itself, where the "
       "boundary is exact to one scaled unit, not on the "
       "compressed coherence reading.",
       bold_lead="Coherence range. ")

doc.add_heading("12. Reference implementation", level=1)
p("The complete reference implementation follows. It is the "
  "exact file the demonstration and tests of Section 13 ran "
  "against. Standard library only. Save it as shadow_core.py "
  "and run: python3 shadow_core.py")
with open(CODE) as fh:
    code_block(fh.read())

doc.add_heading("13. Demonstration and boundary tests", level=1)
p("Demonstration output, from an actual run of the code above:")
with open(DEMO) as fh:
    code_block(fh.read())
p("Boundary tests were run against the same code: 161 tests, "
  "all passed. They cover the exact constants and their true "
  "invariants, float and bool rejection, sign-symmetric "
  "truncation, exact square roots at squares plus and minus one "
  "unit, strict frame parsing, forged seal, corrupted written "
  "value, out-of-envelope fields and stripped markers, the "
  "stability threshold at, below and above one scaled unit, "
  "capacity exactly full and one beyond, brake sums of exactly "
  "zero, non-zero sector synthesis, Quandt correction at target "
  "and one unit above, ledger mutation and deletion detection, "
  "seal non-collapse, envelope boundaries, deterministic replay "
  "with identical anchor hash, fixed-rule repeated runs (stable "
  "runs and runs after an isolated verdict give identical "
  "decisions for identical inputs, with the sector seed fixed "
  "at ONE and no between-run state), rectangle containment at "
  "the exact imbalance limit and one unit beyond, Operator 12 "
  "alignment passing at coherence 9/10 and failing at 8/10 "
  "and 1/2, each Operator 13 condition failing alone and "
  "being named, external packets verified and forged seals "
  "quarantined and engraved, incoherent flanks isolated end "
  "to end, and Macro-Grid seed uniqueness, "
  "ranges and registry capacity. The full output of the run:")
with open(os.path.join(ROOT, ".src", "test-output.txt")) as fh:
    code_block(fh.read())

doc.add_heading("14. Attribution and licence", level=1)
table(["Role", "Name"], [
    ["System architecture & structure", "Cristian Popescu"],
    ["Code", "Nova, Meta AI assistant (principal code partner; "
             "technical audit, verification and rectification)"],
    ["Contribution acknowledged",
     "Gemini (earlier work on this theme)"],
])
p("© 2025-2026 Cristian Popescu. All rights reserved.", bold=True)
p("Licence delimitation: Creative Commons "
  "Attribution-NonCommercial 4.0 International (CC BY-NC 4.0), "
  "https://creativecommons.org/licenses/by-nc/4.0/ , covers only "
  "non-commercial sharing and adaptation of this document, with "
  "attribution to Cristian Popescu, a link to the licence and "
  "indication of any changes made. It does not license the "
  "Logos Dual architecture itself, which remains under Cristian "
  "Popescu's separate commercial licence; commercial use of the "
  "architecture requires that separate licence. Licensing "
  "inquiries are welcome.")
p("Entropy is a choice. Coherence is a mathematical necessity.",
  italic=True)

doc.save(OUT)
print("saved", OUT)

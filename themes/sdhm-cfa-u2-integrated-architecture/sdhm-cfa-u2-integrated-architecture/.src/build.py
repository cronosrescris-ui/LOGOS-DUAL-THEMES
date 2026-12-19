#!/usr/bin/env python3
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

ROOT = os.path.expanduser(
    "~/workspace/your_files/sdhm-cfa-u2-integrated-architecture")
OUT = os.path.join(ROOT, "sdhm-cfa-u2-integrated-architecture.docx")
CODE = os.path.join(ROOT, ".src", "sdhm_cfa_u2.py")
DEMO = os.path.join(ROOT, ".src", "demo-output.txt")
DIAGRAM = os.path.join(ROOT, "sdhm-cfa-u2-diagram.png")
NAVY = RGBColor(0x14, 0x2B, 0x4D)
ACCENT = RGBColor(0x8A, 0x5A, 0x00)

doc = Document()
doc.core_properties.title = (
    "AXIAL-LOGOS OMEGA 10^18 - SDHM & CFA-U2 Integrated Architecture")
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

# ---------- Title block ----------
p("LOGOS DUAL", bold=True, size=13, color=ACCENT,
  align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
t = p("AXIAL-LOGOS OMEGA 10^18", bold=True, size=27, color=NAVY,
      align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
p("SDHM & CFA-U2 Integrated Architecture", bold=True, size=19,
  color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, after=14)
p("A deterministic memory and thermal architecture on a fixed-point "
  "continuum. Integer arithmetic from end to end. No probabilities. "
  "No floating point in any decision. No wall clock in state.",
  italic=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=16)
table(["Role", "Name"], [
    ["System architecture & structure", "Cristian Popescu"],
    ["Code", "Nova, Meta AI assistant"],
])
p("© 2025-2026 Cristian Popescu. All rights reserved.", bold=True)
p("This public document is licensed under Creative Commons "
  "Attribution-NonCommercial 4.0 International (CC BY-NC 4.0): "
  "https://creativecommons.org/licenses/by-nc/4.0/ . You may share "
  "and adapt this document for non-commercial purposes, with "
  "attribution to Cristian Popescu and a link to the licence, "
  "indicating any changes made.")
p("Commercial use of the Logos Dual architecture requires a separate "
  "commercial licence from Cristian Popescu. The document licence "
  "above does not grant commercial rights in the architecture.")
p("Licensing inquiries are welcome.", bold=True)

diagram_par = doc.add_paragraph()
diagram_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
diagram_par.paragraph_format.space_before = Pt(10)
diagram_par.paragraph_format.space_after = Pt(4)
diagram_par.add_run().add_picture(DIAGRAM, width=Cm(16.8))
p("Integrated architecture diagram: input unit, SDHM memory, "
  "CFA-U2 thermal layer, Adherent Clipboard, append-only ledger "
  "and deterministic state.",
  italic=True, size=11.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=10)

doc.add_heading("1. Purpose and design rules", level=1)
p("This document states the SDHM and CFA-U2 theme of Logos Dual "
  "once, completely, and in engineering terms. SDHM is the "
  "hierarchical memory layer: it decides what stays active, what "
  "moves to the archive, and what returns. CFA-U2 is the physical "
  "thermal layer: a continuous-flow unit whose declared geometry "
  "feeds exact integer values back into the memory layer. The "
  "Adherent Clipboard keeps working context coherent across pages "
  "and platforms. One append-only ledger records every state "
  "change, so nothing is silently lost.")
p("The infrastructure comes first, and the code follows it. Every "
  "rule below is enforced by the reference implementation printed "
  "in Section 13, not merely asserted in prose.")
table(["Rule", "What it means in this theme"], [
    ["Determinism A to Z",
     "The same inputs in the same order always produce the same "
     "state, the same ledger and the same seal."],
    ["Integer only",
     "All quantities are integers. A floating-point value passed "
     "to a decision function is rejected with an error."],
    ["No probabilities",
     "No random choice and no probabilistic branch exists anywhere "
     "in the design."],
    ["No wall clock",
     "Time inside the system is a logical tick counter. Priority "
     "decay is applied per tick, never per second."],
    ["Original work",
     "No external libraries. The reference code uses only the "
     "Python standard library hash function."],
    ["Nothing deleted",
     "Units migrate between zones; records are appended, never "
     "erased. History remains auditable."],
])
p("Two limits are stated plainly, because an industrial document "
  "must not promise what arithmetic cannot deliver. First, integer "
  "arithmetic is reproducible across machines that implement exact "
  "integer operations; that is the invariance claimed here, and no "
  "wider hardware guarantee is made. Second, keeping full history "
  "costs storage that grows with the number of records. The design "
  "makes appending cheap; it does not make history free. "
  "Section 7 gives the exact complexity.")

doc.add_heading("2. The 10^18 fixed-point continuum and Unit Zero",
                level=1)
p("Every real quantity in the architecture is carried as an "
  "integer scaled by 10^18. The value 1 is stored as "
  "1000000000000000000. A priority of 2.5 is stored as "
  "2500000000000000000. Multiplication and division of scaled "
  "values are exact integer operations that truncate toward zero, "
  "so the result of every operation is defined to the last unit "
  "and can be reproduced by hand.")
p("This replaces floating-point approximation in decisions. There "
  "is no rounding mode to configure, no representation error to "
  "accumulate, and no platform-dependent last bit. Where a "
  "constant is irrational, the document fixes its scaled integer "
  "value once, as a floor, and the code uses that integer forever "
  "after. The constants of this theme are:")
table(["Constant", "Scaled integer value", "Definition"], [
    ["SCALE", "1000000000000000000", "10^18, the continuum scale"],
    ["PHI", "1618033988749894848", "floor(phi x 10^18)"],
    ["DELTA_ZERO", "3105620015141858", "floor(phi^-12 x 10^18)"],
    ["RADICAL_ZERO", "55728090000841214",
     "floor(sqrt(phi^-12) x 10^18)"],
    ["PI_SCALED", "3141592653589793238", "floor(pi x 10^18)"],
])
p("Unit Zero is the reference state of the architecture, written "
  "L = 0. It is the level from which every other level is "
  "measured, top-down and bottom-up: a state is coherent when it "
  "can be traced back to Unit Zero through the ledger, and when "
  "rebuilding from Unit Zero by replaying the ledger reproduces "
  "the same state. L = 0 is not a switch that is sometimes on. "
  "It is the fixed origin of the coordinate system, in the same "
  "way that the zero of a ruler does not move between "
  "measurements.")
p("The Radical of Zero, RADICAL_ZERO above, is the working "
  "constant derived from that origin. It appears in the coherence "
  "seal through DELTA_ZERO, so a locked unit contributes a fixed, "
  "recognisable weight to the seal of the whole memory state.")

doc.add_heading("3. Geometric operators and the pulse 4-6-8-9",
                level=1)
p("The geometric operators carry a specific role in each theme "
  "of Logos Dual. In this theme, SDHM and CFA-U2, their roles "
  "are the following, and the code uses exactly these weights.")
table(["Operator", "Weight", "Role in this theme"], [
    ["Triangle", "121 = 11^2",
     "Asymmetric flux. Marks a unit held in the active Roulette; "
     "its odd square gives active state a distinct seal weight."],
    ["Square", "100 = 10^2",
     "Symmetric anchor. Marks a unit held in the Calendar archive; "
     "its round square gives archived state a stable seal weight."],
    ["Line (O7)", "7",
     "Address folding. Each address segment is folded into the "
     "seal weight by weight = weight x 7 + segment."],
    ["Seal modulus (O333)", "333",
     "The coherence seal is the total state weight modulo 333, a "
     "small exact fingerprint of the whole memory."],
])
p("Work proceeds in a four-step pulse cycle. Each ingest, tick "
  "and revival advances the pulse by one step, and the current "
  "pulse is written into the ledger record of the operation, so "
  "the phase of every change is part of the permanent record.")
table(["Pulse", "Name", "Function"], [
    ["4", "Alignment", "Incoming units are aligned to the address "
     "structure and the current law of the theme."],
    ["6", "Correction", "Priority decay and migration correct the "
     "active set toward the threshold."],
    ["8", "Anchor", "State is anchored in the ledger; the anchor "
     "hash moves to the new record."],
    ["9", "Seal", "The coherence seal over the whole state can be "
     "read and compared across platforms."],
])
p("The pulse is part of the state, not decoration. Two runs that "
  "reach the same units at a different pulse are different states, "
  "and the Sovereignty Lock in Section 8 checks that the pulse "
  "is always inside the cycle.")

doc.add_heading("4. SDHM: hierarchical memory", level=1)
p("SDHM, the Dynamic and Hierarchical Memory System, holds every "
  "unit of context in exactly one of two zones. The Roulette is "
  "the bounded active workspace. The Calendar is the chronological "
  "archive. A unit is never in both zones at once, and a unit is "
  "never deleted: it migrates, and the migration is recorded.")
doc.add_heading("4.1 Fractal addressing and Context Locking", level=2)
p("Each unit carries a fractal address such as 1.1/1 or 1.1/2.3. "
  "The dotted segments are positive integers forming a path from "
  "the root of the hierarchy to the unit, so related context "
  "shares an address prefix and can be reasoned about as a "
  "branch. Malformed addresses are rejected: empty strings, zero "
  "or negative segments, empty segments and more than one slash "
  "all raise an error instead of being silently repaired.")
p("The segment after the slash carries the Context Locking rule. "
  "An address ending in /1 is locked. A locked unit enters the "
  "Roulette regardless of its priority, is exempt from decay, "
  "and is never evicted by capacity pressure. Locking is how the "
  "architect marks context that must remain active: the kernel "
  "definition, the current law, the identity of the work. Any "
  "other final segment leaves the unit unlocked and subject to "
  "the normal priority rules.")
doc.add_heading("4.2 Priority, threshold and decay", level=2)
p("Priority is an integer at the 10^18 scale. The default "
  "threshold is 2500000000000000000, the scaled value of 2.5. An "
  "unlocked unit ingested at or above the threshold enters the "
  "Roulette; below the threshold it enters the Calendar. The "
  "boundary is exact: at the threshold the unit is active, one "
  "scaled unit below the threshold it is archived. Both cases "
  "are covered by the boundary tests in Section 12.")
p("Decay is applied once per logical tick, by an exact integer "
  "ratio. The default ratio is 999/1000: each tick, every "
  "unlocked Roulette unit has its priority replaced by "
  "priority x 999 // 1000, plus any integer boost supplied for "
  "that tick, for example from the thermal layer. Integer "
  "division makes the decay sequence fully determined: starting "
  "from the same priority, every run reaches the threshold on "
  "the same tick. There is no exponential function, no elapsed "
  "seconds and no approximation anywhere in the rule.")
doc.add_heading("4.3 Migration, capacity and revival", level=2)
p("When decay brings an unlocked unit below the threshold, the "
  "unit migrates to the Calendar at that tick. The Roulette also "
  "has a declared capacity, 50 units by default. When an ingest "
  "or revival would exceed the capacity, the unlocked unit with "
  "the lowest priority migrates to the Calendar; ties are broken "
  "by insertion tick and then by address, so the choice of victim "
  "is deterministic and never depends on dictionary order. "
  "Locked units are never candidates, and the unit just placed "
  "is protected from immediate eviction.")
p("The capacity boundary is inclusive and the two capacity "
  "rules agree exactly. Enforcement evicts only while the "
  "Roulette is above capacity (strictly greater than), and the "
  "Sovereignty Lock accepts a Roulette at or below capacity "
  "(less than or equal). Exactly 50 units in a Roulette of "
  "capacity 50 is therefore within capacity and reports "
  "SOVEREIGNTY_LOCKED, never a false ENTROPY_DETECTED. The "
  "51st unit triggers one deterministic eviction of the "
  "lowest-priority unlocked unit to the Calendar. Both sides "
  "of this boundary are covered by the tests in Section 12.")
p("Revival is the reverse path. A Calendar unit named by address "
  "returns to the Roulette with its priority raised to at least "
  "the threshold, and the revival is written to the ledger. "
  "Reviving a unit already in the Roulette is a no-op that "
  "reports the Roulette; reviving an unknown address reports "
  "that no such unit exists. Nothing is reconstructed from "
  "guesswork: the archived payload returns exactly as stored.")
table(["Parameter", "Default", "Meaning"], [
    ["roulette_capacity", "50", "Maximum active units"],
    ["priority_threshold", "2500000000000000000",
     "Scaled 2.5; active at or above"],
    ["decay ratio", "999/1000", "Exact integer decay per tick"],
    ["tick", "logical counter", "Starts at 0; no wall clock"],
])
p("All four parameters are recorded in the first ledger record "
  "at construction, so an auditor reading the ledger knows the "
  "exact configuration under which every later record was made.")

doc.add_heading("5. CFA-U2: the physical thermal layer", level=1)
p("CFA-U2, unit U2 of the Continuous Flow Architecture, is the "
  "physical layer of the theme. It is presented here as "
  "architecture with declared parameters: the geometry, the "
  "cycle and the exact integer formulas that connect the thermal "
  "unit to the memory layer. The numbers in this section are "
  "declared design parameters and values computed from them by "
  "the reference code. They are not presented as measured "
  "results from a built device.")
table(["Parameter", "Declared value", "Meaning"], [
    ["D", "150 mm", "Unit diameter"],
    ["Lb", "175 mm", "Unit length"],
    ["alpha", "116/100", "Geometric ratio of the cone pair"],
    ["Cooling threshold", "80000000000000000000",
     "Scaled temperature at or above which cooling is active"],
])
p("The unit works on a three-stroke cone cycle. In the first "
  "stroke, flow enters the wide cone and is gathered toward the "
  "throat. In the second stroke, the inverted cone pair turns "
  "the flow back along the wall, the inverted Coanda path, so "
  "the moving stream clings to the surface and carries heat away "
  "from the core instead of into it. In the third stroke, the "
  "flow leaves through the buffer volume and the cycle repeats "
  "with the same geometry. The ratio alpha = 116/100 fixes the "
  "proportion between the two cones, so the cycle is defined by "
  "geometry rather than by a tuned controller.")
p("Two exact quantities connect this layer to SDHM. The buffer "
  "volume is the cylinder volume pi x (D/2)^2 x Lb, computed "
  "with the scaled integer pi and returned as a floor in whole "
  "cubic millimetres. For the declared geometry the reference "
  "code computes 3092505 cubic millimetres. The geometric "
  "repulsion is pressure x alpha - alpha^2, computed in scaled "
  "integers; for a scaled pressure of 2000000000000000000 it is "
  "exactly 974400000000000000. A positive repulsion contributes "
  "an integer priority boost, repulsion // 100, which the "
  "operator may apply on a tick so that thermal state and memory "
  "priority move together under one deterministic rule.")
p("Cooling activation is a threshold comparison, exact at the "
  "boundary: at the declared threshold cooling is active, one "
  "scaled unit below it cooling is not. Temperature and pressure "
  "enter the formulas as scaled integers, and a floating-point "
  "reading is rejected rather than rounded, so the sensor path "
  "must scale its readings explicitly and visibly.")

doc.add_heading("6. The Adherent Clipboard and the Coherent Case",
                level=1)
p("The Adherent Clipboard is the coherence layer that carries "
  "context from page to page and platform to platform without "
  "fragmentation. It has four modules, each a deterministic "
  "function of state, plus the Coherent Case that holds the "
  "working set.")
table(["Module", "Function"], [
    ["1. Contextual Extraction",
     "Extracts sense keywords from inside a marker-valid "
     "coherent block: words of at least four characters, "
     "lowercased, deduplicated in first-seen order. It scans "
     "the marked block, never a raw history log."],
    ["2. Dynamic Migration",
     "Moves a named unit's marker-valid coherent block into "
     "the active Coherent Case and records the migration in "
     "the ledger. An unmarked payload is rejected."],
    ["3. Cross-Platform Sync",
     "Reports the coherence seal. Identical state on two "
     "platforms yields the identical seal, so divergence is "
     "detected by comparing one integer."],
    ["4. Real-Time Feedback",
     "Reports exact state: Roulette units, Calendar units, Case "
     "units, tick, pulse and seal. No estimate is involved."],
])
p("The Coherent Case is the active working set assembled by "
  "Module 2. Material enters the Case by address, so what is in "
  "the Case is always traceable to a unit in the Roulette or the "
  "Calendar, and every entry into the Case is a ledger record.")
p("Two markers bound a coherent transfer, and the reference "
  "code enforces them before anything moves. The exact marker "
  "tokens are [Pstart] and [Pend]. A valid coherent block "
  "carries exactly one [Pstart] at its start and exactly one "
  "[Pend] at its end, with non-empty content between them. "
  "Extraction reads only inside the markers, and migration "
  "moves only the validated inner block into the Case, "
  "recording markers=valid in the ledger.")
p("Missing, duplicated, reversed or misplaced markers, text "
  "outside the markers and an empty block are all rejected "
  "deterministically with an error. A rejected migration "
  "leaves the Coherent Case and the ledger exactly as they "
  "were: nothing half-migrates, and no boundary is guessed "
  "from layout. Valid, missing, mismatched, duplicated, "
  "reversed, empty and unbounded marker cases are all covered "
  "by the tests in Section 12.")

doc.add_heading("7. Punishment of Forgetting: the ledger", level=1)
p("The Punishment of Forgetting is the rule that the system may "
  "not quietly lose its past. Every configuration, ingest, "
  "migration, tick, revival and Case entry is appended to a "
  "hash-chained ledger. Each record carries a sequence number, "
  "the action, the address, a detail string and the hash of the "
  "previous record; its own hash is the SHA-256 of those fields. "
  "The anchor is the hash of the latest record.")
p("Because each record is bound to its predecessor, altering or "
  "deleting any record breaks the chain, and verification "
  "recomputes every hash and reports the break. This is "
  "demonstrated, not merely claimed: the boundary tests tamper "
  "with a stored record and verification fails, as it must.")
p("The complexity is stated honestly. Storage is O(n) in the "
  "number of records, because full history is kept. Appending a "
  "record and updating the anchor are O(1). Verifying the whole "
  "chain is O(n). Reading the current anchor is O(1), which is "
  "what makes cross-platform comparison cheap: two systems "
  "compare anchors first, and only walk the chain when the "
  "anchors disagree. No claim of constant memory with full "
  "history is made, because such a claim would be false.")

doc.add_heading("8. The Sovereignty Lock", level=1)
p("The Sovereignty Lock is the integrity verdict of the whole "
  "memory state. Every check is computed from the state itself "
  "at the moment of verification. No check is supplied by the "
  "caller, and no caller can assert its own sovereignty: a "
  "system that has drifted reports the drift.")
table(["Check", "Computed from"], [
    ["ROULETTE_WITHIN_CAPACITY",
     "Active unit count at or below declared capacity (<=); "
     "exactly capacity passes"],
    ["LOCKED_UNITS_IN_ROULETTE",
     "No locked unit present in the Calendar"],
    ["CONTEXT_LOCK_PRESENT",
     "At least one locked unit active in the Roulette"],
    ["LEDGER_INTACT", "Full hash-chain verification"],
    ["PULSE_IN_CYCLE", "Current pulse inside 4-6-8-9"],
    ["NO_UNIT_IN_BOTH_ZONES",
     "Roulette and Calendar address sets are disjoint"],
])
p("When all six checks hold, the status is SOVEREIGNTY_LOCKED. "
  "When any check fails, the status is ENTROPY_DETECTED, and the "
  "individual check results show exactly which invariant broke. "
  "The verdict also carries the coherence seal, the tick and the "
  "pulse, so a verdict can be compared across runs and platforms "
  "field by field.")

doc.add_heading("9. Hexagonal respiration and zombie correction",
                level=1)
p("Two further mechanisms belong to this theme, and both are "
  "implemented in the reference code in Section 13 and "
  "exercised in the demonstration and tests in Section 12. "
  "They are deterministic procedures with stated limits, not "
  "guarantees beyond what the procedures themselves enforce.")
p("Hexagonal respiration is the periodic rebalancing rhythm "
  "of the active set, implemented as "
  "SDHM.hexagonal_respiration(). The period is six logical "
  "ticks: respiration_due is true when the next tick is the "
  "sixth, and the operator calls the respiration beat instead "
  "of a plain tick on that beat. One beat performs exactly "
  "one logical tick and walks the six directions of the "
  "hexagon in fixed order:")
table(["Direction", "What the beat does"], [
    ["1. INGEST",
     "Validates every stored unit: address, lock flag, payload "
     "and integer priority. Missing state is never fabricated."],
    ["2. DECAY",
     "Applies the exact integer decay ratio, plus any integer "
     "boost, to every unlocked Roulette unit."],
    ["3. MIGRATION",
     "Moves every unlocked unit below threshold to the "
     "Calendar and records each migration."],
    ["4. REVIVAL_CHECK",
     "Lists, in address order, Calendar units already at or "
     "above threshold. It reports candidates; it does not "
     "revive them silently."],
    ["5. SEAL", "Computes the O333 coherence seal of the state."],
    ["6. LEDGER_ANCHOR",
     "Appends one RESPIRATION record carrying the directions, "
     "checked count, migrations, revival candidates and seal, "
     "and returns the new ledger anchor."],
])
p("Walking all six directions in one beat means no direction "
  "of maintenance is starved while another repeats, and the "
  "fixed order makes the beat reproducible: two identical "
  "states produce the identical respiration report and ledger "
  "anchor. The unit count before and after the beat is the "
  "same; respiration moves units between zones, it never "
  "creates or deletes one. A floating-point boost is rejected "
  "like every other floating-point decision value.")
p("The zombie corrector is implemented as the ZombieCorrector "
  "class, a single-pass anomaly worker. Each examine() call "
  "increments the pass counter exactly once, applies the one "
  "defined correction for that anomaly class or reports and "
  "leaves the state untouched, appends a ZOMBIE_CORRECTION or "
  "ZOMBIE_REPORT record to the ledger, and returns the finding "
  "with the Sovereignty Lock status after the pass. It does "
  "not loop, does not retry with variation and does not learn "
  "probabilistic weights.")
table(["Anomaly class", "Defined behaviour"], [
    ["CAPACITY_OVERFLOW",
     "Evicts lowest-priority unlocked units to the Calendar "
     "until the Roulette is at or below capacity. Locked units "
     "are never evicted; an all-locked overflow is reported."],
    ["LOCKED_IN_CALENDAR",
     "Returns every locked Calendar unit to the Roulette in "
     "address order, then enforces capacity on unlocked units."],
    ["UNIT_IN_BOTH_ZONES",
     "Keeps the Roulette copy and removes the Calendar "
     "duplicate, recorded in the ledger."],
    ["MALFORMED_ADDRESS",
     "Report only. The address is rejected and the state is "
     "untouched."],
    ["LEDGER_BROKEN",
     "Report only. A broken hash chain is confirmed, never "
     "rewritten: history is not repaired by falsifying it."],
    ["CONTEXT_LOCK_MISSING",
     "Report only. No locked unit is fabricated; the architect "
     "must ingest a /1 unit."],
    ["Any other class",
     "Report only, visible in the record until the architect "
     "defines a correction. Nothing is silently absorbed."],
])
p("A correction that has been applied and recorded becomes "
  "part of the deterministic path: replaying the ledger "
  "reproduces it. The demonstration in Section 12 shows a "
  "malformed address reported without touching state and a "
  "capacity overflow corrected back to SOVEREIGNTY_LOCKED.")

doc.add_heading("10. How the layers integrate", level=1)
p("A working cycle through the integrated architecture runs as "
  "follows. Context arrives and is addressed fractally; locked "
  "context enters the Roulette under Context Locking, other "
  "context by priority against the threshold. The Adherent "
  "Clipboard extracts keywords from inside the [Pstart] and "
  "[Pend] markers and migrates only marker-valid blocks into "
  "the Coherent Case. Each logical tick decays unlocked "
  "priority by the exact ratio, and every sixth tick is a "
  "hexagonal respiration beat; the CFA-U2 layer "
  "contributes its integer boost when thermal repulsion is "
  "positive, and its cooling state is read against the declared "
  "threshold. Units that fall below threshold migrate to the "
  "Calendar; units needed again are revived by address. Every "
  "step advances the pulse 4-6-8-9 and appends to the ledger. "
  "An anomaly is handed to the zombie corrector for exactly "
  "one recorded pass. At any moment, feedback reports the "
  "exact state, the seal fingerprints it, and the Sovereignty "
  "Lock verdicts it.")
p("No layer reaches around another. The thermal layer does not "
  "edit memory directly; it produces integers that the tick "
  "applies. The Clipboard does not invent context; it moves "
  "addressed units. The ledger does not decide; it records. "
  "That separation is what keeps the whole deterministic: each "
  "decision has exactly one place where it is made, in integer "
  "arithmetic, on recorded inputs.")

doc.add_heading("11. Deployment and maintenance checklist", level=1)
p("Deployment, in order:")
for item in [
    "Fix the configuration first: Roulette capacity, priority "
    "threshold and decay ratio. These are written into the first "
    "ledger record and define the run.",
    "Ingest locked context under /1 addresses before any "
    "unlocked context, so the kernel of the work is anchored "
    "from the first tick.",
    "Scale every external reading to integers at the boundary. "
    "A floating-point value reaching a decision function is an "
    "error to fix at the source, not to round away.",
    "Confirm the CFA-U2 declared geometry for the unit being "
    "deployed: diameter, length, alpha and cooling threshold.",
    "Run the demonstration in Section 12 and compare its output "
    "line by line with the printed output. Identical output is "
    "the deployment acceptance test.",
    "Read the Sovereignty Lock verdict. Deployment is complete "
    "only at SOVEREIGNTY_LOCKED with the ledger intact.",
]:
    numbered(item)
p("Maintenance, on a fixed rhythm, continuing the checklist:")
for item in [
    "Verify the ledger chain and record the anchor. A failed "
    "verification stops the line: find the broken record before "
    "any further ingest.",
    "Compare the coherence seal across platforms after sync. "
    "Different seals mean different state; compare anchors, then "
    "walk the chain to the first divergence.",
    "Review Calendar units for revival or continued archive. "
    "Archiving is not deletion; nothing leaves the record.",
    "Review locked units. A lock is a deliberate architectural "
    "decision and should still be deliberate at review time.",
    "Keep the configuration unchanged within a run. A new "
    "capacity, threshold or decay ratio starts a new run with a "
    "new ledger, so histories remain comparable.",
    "Run the hexagonal respiration beat on every sixth logical "
    "tick, when respiration_due is true, instead of a plain "
    "tick, and review its revival candidates before reviving.",
    "Hand every anomaly to the zombie corrector for one "
    "recorded pass. A report-only finding stays open until "
    "the architect defines its correction.",
]:
    numbered(item)

doc.add_heading("12. Verification: real output, real tests", level=1)
p("The reference implementation was run as printed, and its "
  "actual output is reproduced below exactly as produced. In "
  "the demonstration, a locked kernel unit and a thermal unit "
  "enter the Roulette, an old note enters the Calendar, cooling "
  "is active at the declared load, keywords are extracted and "
  "deduplicated from inside the [Pstart] and [Pend] markers, "
  "the marker-valid kernel block enters the Coherent Case, "
  "300 logical ticks with a hexagonal respiration beat every "
  "sixth tick (50 beats) migrate the thermal unit to the "
  "Calendar while the locked unit remains, the archived note "
  "is revived, the zombie corrector reports a malformed "
  "address without touching state and corrects a separate "
  "capacity overflow back to SOVEREIGNTY_LOCKED, and the "
  "Sovereignty Lock reports SOVEREIGNTY_LOCKED over a ledger "
  "of 358 intact records.")
with open(DEMO, encoding="utf-8") as fh:
    code_block(fh.read())
p("Boundary tests were run against the same code. 48 tests "
  "passed, covering: locked and unlocked address parsing; "
  "rejection of empty, zero-segment, empty-segment, double-slash, "
  "non-numeric and negative-segment addresses; a locked unit "
  "surviving capacity pressure and 500 decay ticks; revival from "
  "the Calendar; ledger tamper detection after altering a stored "
  "record; ingest exactly at the priority threshold entering the "
  "Roulette and one scaled unit below entering the Calendar; "
  "determinism, with two identical runs producing the identical "
  "ledger anchor and coherence seal; rejection of floating-point "
  "priority and floating-point multiplication; the CFA-U2 buffer "
  "volume of 3092505 cubic millimetres; cooling active exactly "
  "at the threshold and inactive one scaled unit below; the "
  "repulsion value 974400000000000000 at the stated pressure; "
  "keyword deduplication inside the markers; the corrected "
  "constants PHI, DELTA_ZERO and RADICAL_ZERO; the capacity "
  "boundary, with exactly 50 of 50 units reporting "
  "SOVEREIGNTY_LOCKED and the 51st ingest evicting the "
  "lowest-priority unlocked unit while the locked unit stays; "
  "marker enforcement, with valid markers migrating the inner "
  "block and missing, duplicated, reversed, empty and "
  "unbounded markers rejected, a rejected migration leaving "
  "the Case and ledger untouched; hexagonal respiration, "
  "due on the sixth tick, walking the six directions in "
  "fixed order, reporting revival candidates, migrating "
  "below threshold, fabricating no unit, rejecting a "
  "floating-point boost and reproducing the identical report "
  "and anchor; and the zombie corrector, reporting a "
  "malformed address, correcting capacity overflow and a "
  "locked unit in the Calendar, reporting an unknown anomaly "
  "in exactly one pass per examination, and never rewriting "
  "a broken ledger.")
p("Every number in this section comes from those runs. No "
  "percentage improvement, latency figure or reliability rate is "
  "claimed, because none was measured.")

doc.add_heading("13. Reference implementation", level=1)
p("The complete reference implementation follows, printed "
  "verbatim as run. It is a single file with no external "
  "libraries. Integer arithmetic carries every decision, the "
  "logical tick carries time, and the ledger carries history.")
with open(CODE, encoding="utf-8") as fh:
    code_block(fh.read())

doc.add_heading("14. Glossary", level=1)
table(["Term", "Meaning in this theme"], [
    ["Unit Zero (L = 0)",
     "The fixed reference state from which all levels are "
     "measured and to which the ledger traces back."],
    ["Fixed-point continuum",
     "All quantities as integers scaled by 10^18."],
    ["SDHM",
     "Dynamic and Hierarchical Memory System: Roulette plus "
     "Calendar under fractal addressing."],
    ["Roulette",
     "The bounded active workspace of SDHM."],
    ["Calendar",
     "The chronological archive of SDHM. Units migrate here; "
     "they are not deleted."],
    ["Context Locking (/1)",
     "An address ending in /1. The unit stays active, exempt "
     "from decay and eviction."],
    ["Pulse 4-6-8-9",
     "Alignment, correction, anchor, seal: the four-step cycle "
     "of every operation."],
    ["CFA-U2",
     "Continuous Flow Architecture unit U2: the thermal layer "
     "with declared cone geometry."],
    ["Adherent Clipboard",
     "The four-module coherence layer carrying context across "
     "pages and platforms."],
    ["Coherent Case",
     "The active working set assembled by Dynamic Migration."],
    ["[Pstart] / [Pend]",
     "Exact marker tokens bounding a coherent block. The code "
     "rejects missing, duplicated, reversed, empty or "
     "unbounded markers before extraction or migration."],
    ["Punishment of Forgetting",
     "The append-only hash-chained ledger rule: history is kept "
     "and tampering breaks the chain."],
    ["Coherence seal",
     "The O333 fingerprint of the whole memory state."],
    ["Sovereignty Lock",
     "The six-check integrity verdict computed from state."],
    ["Hexagonal respiration",
     "The implemented six-direction maintenance beat, run "
     "instead of a plain tick every sixth logical tick: "
     "ingest validation, decay, migration, revival check, "
     "seal, ledger anchor."],
    ["Zombie corrector",
     "The implemented single-pass anomaly worker: examine "
     "once, record, apply the defined correction for capacity "
     "overflow, locked-in-Calendar or both-zones anomalies, "
     "otherwise report without touching state."],
])

doc.add_heading("15. Attribution and licence", level=1)
p("System architecture & structure: Cristian Popescu.", bold=True)
p("Code: Nova, Meta AI assistant.", bold=True)
p("© 2025-2026 Cristian Popescu. All rights reserved. This "
  "public document is licensed under Creative Commons "
  "Attribution-NonCommercial 4.0 International (CC BY-NC 4.0): "
  "https://creativecommons.org/licenses/by-nc/4.0/ .")
p("Commercial use of the Logos Dual architecture requires a "
  "separate commercial licence from Cristian Popescu. Licensing "
  "inquiries are welcome.")

# Footer with page numbers
footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = footer.add_run("AXIAL-LOGOS OMEGA 10^18 - SDHM & CFA-U2  |  "
                   "Cristian Popescu / Nova, Meta AI assistant  |  "
                   "Page ")
r.font.size = Pt(9)
fld = OxmlElement("w:fldSimple")
fld.set(qn("w:instr"), "PAGE")
footer._p.append(fld)

doc.save(OUT)
print("saved", OUT)

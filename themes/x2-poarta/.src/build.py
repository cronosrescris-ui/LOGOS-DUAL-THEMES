#!/usr/bin/env python3
"""Build the X2 gate document. Structure preserved from the existing
document "Reguli de poartă — PACHET COMPLET DE IMPLEMENTARE — POARTĂ
OBLIGATORIE X2". Printed code is read from the theme files themselves,
so it is identical to the code that runs.

Architecture: Cristian Popescu. Code: Nova, Meta AI assistant.
"""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE = "/home/hatch/workspace/your_files/x2-poarta"
doc = Document()
for s in doc.sections:
    s.top_margin = s.bottom_margin = Inches(0.7)
    s.left_margin = s.right_margin = Inches(0.8)
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11.5)


def h(text, level=1):
    p = doc.add_heading(text, level=level)
    for r in p.runs:
        r.font.color.rgb = RGBColor(0x0A, 0x1E, 0x4A)
    return p


def para(text, bold=False, italic=False, size=11.5):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold, r.italic, r.font.size = bold, italic, Pt(size)
    return p


def bullets(items):
    for it in items:
        doc.add_paragraph(it, style="List Bullet")


def table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    for i, x in enumerate(headers):
        t.rows[0].cells[i].text = x
    for row in rows:
        cells = t.add_row().cells
        for i, x in enumerate(row):
            cells[i].text = x
    doc.add_paragraph()


def code_block(path):
    text = open(path, encoding="utf-8").read()
    for line in text.split("\n"):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        r = p.add_run(line if line else " ")
        r.font.name = "Consolas"
        r.font.size = Pt(7.5)


title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("X2 Gate — Mandatory Gate\nLogos Dual Systems AI")
r.bold, r.font.size = True, Pt(24)
r.font.color.rgb = RGBColor(0x0A, 0x1E, 0x4A)
para("Gate rules — complete implementation package — mandatory X2 gate: "
     "the working discipline taken into account before entering a debate "
     "or a project, and before any publication or delivery.", italic=True)
para("System architecture and structure: Cristian Popescu", bold=True)
para("Code: Nova, Meta AI assistant", bold=True)
para("Reference: the author's document “Reguli de poartă — PACHET COMPLET "
     "DE IMPLEMENTARE — POARTĂ OBLIGATORIE X2”. Cost: zero — no card, no "
     "paid API keys, no billing activated. Supreme rule: the existing "
     "invitations (Lounge and the access/payment pages), the structure of "
     "the 20 pages and their numbering, the established buttons, the "
     "ambient music and the language/scale switches are not touched, not "
     "deleted and not rewritten. The public form of the gate is a gate "
     "card and checklist, never a blocking overlay in front of visitors.")
doc.add_picture(f"{BASE}/x2-poarta-diagram.png", width=Inches(6.2))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
para("Figure 1 — The X2 gate: what is agreed before execution, the gate "
     "operator, PASS_X2 against the named refusal, the append-only "
     "journal and the four control states.", italic=True, size=10)

h("1. Gate discipline for Nova — platform, licensing and repository")
para("The gate is positioned before any entry into the work flow: before "
     "interaction and construction, before licensing, and before any "
     "publication, export or commit, so that nothing passes without "
     "passing the gate. The platform is not rewritten from zero and the "
     "established sections are not modified; the gate is implemented as "
     "working discipline, as a visible gate card and checklist at the "
     "entrance of the work flows and in the licensing conditions, and as "
     "deterministic code in this package.")

h("1.1. Gate rules — mandatory before any action or publication", 2)
bullets([
    "Entity/lot reference, not a global average: every theme, package, "
    "file or licence has its own identifier and an explicit version.",
    "Append-only history: no deletion, no silent overwrite, no rewriting "
    "over old versions, including at external repositories.",
    "Explicit refusal and quarantine: on a name or permanent-number "
    "collision, missing proof, unauthorised modification or threshold "
    "deviation, the flow stops, the refusal/quarantine is marked "
    "explicitly and journalled.",
    "Maturity levels M0–M4 kept separate: a simulation or a draft is "
    "never presented as a certified result or a laboratory bulletin.",
    "Zero unauthorised commercial or promotional content in technical "
    "archives, documents or licence packages.",
    "Venue specifications read first: the destination's own rules are "
    "read in full before anything is published, sent or uploaded there. "
    "Nothing is pushed to an external archive without the gate.",
    "Target, intangibles and register rule agreed before execution. A "
    "conflict with a marked zone means stop and a short confirmation. "
    "The work closes with a short exit confirmation.",
])

h("1.2. The zero-cost rule", 2)
bullets([
    "No API keys with billing or card, and no second parallel assistant "
    "risking quota errors or blocking the interface.",
    "Verification uses free components only: local deterministic checks "
    "in this package, standard library only.",
    "Any secret key stands exclusively in server-side environment "
    "variables, never in the front end or in code exposed to visitors.",
])

h("1.3. What is implemented", 2)
bullets([
    "A gate card and checklist visible at the entrance of the work flows "
    "and in the licensing conditions: what is checked, what is refused, "
    "what M0–M4 means.",
    "A pre-publication rule in the documentation, the repository and the "
    "delivery flow: uniqueness/version check, SHA-256 digest, zero "
    "advertising, explicit approval of the architect before push/upload.",
    "The clear mapping of the four control states — target/validated, "
    "secondary/derived, rework loop with a cycle limit, "
    "quarantine/inert — for licences and deliveries.",
    "The licensing clause: “Any delivery or republication without "
    "passing the uniqueness/version gate and without the explicit "
    "approval of the holder is void / in quarantine.”",
])

h("1.4. What is not touched", 2)
bullets([
    "The existing invitation links and codes (Lounge and the "
    "access/payment pages).",
    "The 20-page structure, the established buttons and the ambient "
    "music.",
    "No automatic publication to external accounts without explicit "
    "confirmation.",
])

h("1.5. The deliverable", 2)
para("A short summary of the files and sections touched, only the "
     "differences. Every blockage or lack — missing digest, version or "
     "approval — is marked explicitly as REFUSED / IN QUARANTINE, never "
     "repaired silently.")

h("2. The gate operator")
para("In code the gate is an operator with a measurable effect in the "
     "chain. A submission carries its identifier, explicit version, "
     "permanent number, action, target, register, maturity, presentation "
     "claim, payload, venue and approval. The checks run in the declared "
     "order below; the first refusal holds the submission with its name, "
     "the registry is not written and the downstream step is never "
     "called — on a hold, nothing downstream is touched, and the refusal "
     "itself is journalled. Only PASS_X2 writes the registry and lets "
     "the downstream step run.")
table(["Order", "Check", "Refusal code"],
      [["1", "Identifier, version, maturity, payload present",
        "REJECT_MISSING_FIELDS"],
       ["2", "Venue specifications read first (external actions)",
        "REJECT_VENUE_SPECS_UNREAD"],
       ["3", "Target and register agreed before execution",
        "REJECT_TARGET_UNDECLARED"],
       ["4", "Marked zones (intangibles) untouched or confirmed",
        "REJECT_INTANGIBLE_CONFLICT"],
       ["5", "Maturity M0–M4 presented honestly",
        "REJECT_MATURITY_OVERCLAIM"],
       ["6", "Zero promotional terms in the technical register, "
             "on the declared term list", "REJECT_UNAUTHORIZED_PROMO"],
       ["7", "Technical/commercial registers kept separate",
        "REJECT_REGISTER_MIX"],
       ["8", "Declared SHA-256 digest matches the content",
        "REJECT_DIGEST_MISMATCH"],
       ["9", "Uniqueness of (entity, version)",
        "REJECT_DUP_COLLISION"],
       ["10", "Permanent number bound to one entity only",
        "REJECT_DUP_COLLISION"],
       ["11", "Explicit approval of the holder (external actions)",
        "REJECT_MISSING_APPROVAL"],
       ["—", "All checks passed", "PASS_X2"]])
para("The refusal codes REJECT_MISSING_FIELDS, REJECT_DUP_COLLISION, "
     "REJECT_DIGEST_MISMATCH, REJECT_UNAUTHORIZED_PROMO, "
     "REJECT_MISSING_APPROVAL and PASS_X2 are the author's. Where the "
     "author's document names the condition without a code — venue "
     "specifications unread, target/register undeclared, intangible "
     "conflict, register mixing, maturity overclaim — the code name is "
     "declared in the code as Nova's naming of the author's condition.")

h("Maturity M0–M4, presented honestly", 2)
table(["Level", "Meaning", "Strongest honest claim"],
      [["M0", "Specification", "specification / hypothesis"],
       ["M1", "Formal/Code", "code"],
       ["M2", "Coupled model", "simulation"],
       ["M3", "Measured bench", "measured; certified only with "
        "accredited proof"],
       ["M4", "Hypothesis", "specification / hypothesis"]])
para("A simulation at M2 presented as certified is refused with "
     "REJECT_MATURITY_OVERCLAIM. The certified claim stands only on a "
     "measured bench with accredited proof.")

h("The four control states", 2)
table(["State", "When it stands"],
      [["TARGET_VALIDATED", "Passed the gate as the target piece."],
       ["SECONDARY_DERIVED", "Passed the gate as a derived piece."],
       ["REWORK_LOOP", "Held on a reworkable refusal, inside the "
        "declared cycle limit."],
       ["QUARANTINE_INERT", "Held on a quarantine refusal, or the "
        "rework cycle limit is reached. Nothing downstream is touched."]])
para("The journal is append-only and hash-chained: every pass and every "
     "refusal is appended with the previous entry's hash, there is no "
     "delete and no overwrite, and a silent rewrite breaks the chain "
     "and is detected. Each decision closes with a short exit "
     "confirmation, for example “X2 PASS x2-poarta@v1.0.0 "
     "state=TARGET_VALIDATED digest=…” or “X2 HELD x2-poarta@v1.0.0 "
     "code=REJECT_MISSING_APPROVAL state=QUARANTINE_INERT "
     "touched=nothing”.")

h("3. The code, printed identical to the theme files")
para("The proof is the separate code files, run as they stand: "
     "x2_gate.py carries 41 conformance checks executed and "
     "test_x2_gate.py carries 15 falsification checks executed, in "
     "which removing any single gate check flips the decision from "
     "held to PASS_X2. Standard library only, deterministic, no "
     "probabilities. The printed code below is read from those files "
     "at build time, identical line for line.")
h("3.1. x2_gate.py", 2)
code_block(f"{BASE}/x2_gate.py")
h("3.2. test_x2_gate.py — the falsification suite", 2)
code_block(f"{BASE}/test_x2_gate.py")

h("4. Verification checklist — accept / reject")
table(["Case", "Gate answer"],
      [["Work flow opened without fields or confirmation",
        "HELD — REJECT_MISSING_FIELDS"],
       ["Duplicate attempted (same name, permanent number or version)",
        "REJECT_DUP_COLLISION + quarantine"],
       ["Content modified without the digest updated",
        "REJECT_DIGEST_MISMATCH + quarantine"],
       ["Promotional content in a technical package",
        "REJECT_UNAUTHORIZED_PROMO + quarantine"],
       ["External publication without explicit approval",
        "REJECT_MISSING_APPROVAL"],
       ["Venue specifications not read before publishing",
        "REJECT_VENUE_SPECS_UNREAD"],
       ["Marked zone touched without a short confirmation",
        "REJECT_INTANGIBLE_CONFLICT + quarantine"],
       ["Simulation presented as a certified result",
        "REJECT_MATURITY_OVERCLAIM"],
       ["Journal and digest chain", "Intact, append-only; a rewrite "
        "is detected"],
       ["Lounge invitations, access/payment pages, 20 pages, audio",
        "Unmodified and functional"]])
para("Executed in this package, counted only as executed: 41 "
     "conformance checks and 15 falsification checks, all passed in "
     "Nova's own run. Run them from the separate files: "
     "python3 x2_gate.py and python3 test_x2_gate.py, expecting "
     "SUMMARY executed=41 passed=41 failed=0 and SUMMARY executed=15 "
     "passed=15 failed=0.")

h("5. Licensing clause and signatures")
para("Any delivery or republication without passing the "
     "uniqueness/version gate and without the explicit approval of the "
     "holder is void / in quarantine. The X2 gate architecture, its "
     "operators and modules, is licensed by agreement directly with "
     "Cristian Popescu. Licensing inquiries are welcome in writing.")
para("System architecture and structure: Cristian Popescu", bold=True)
para("Code: Nova, Meta AI assistant", bold=True)

doc.save(f"{BASE}/x2-poarta.docx")
print("saved x2-poarta.docx")

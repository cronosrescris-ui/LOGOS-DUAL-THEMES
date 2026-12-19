#!/usr/bin/env python3
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
BASE=os.path.expanduser("~/workspace/your_files/logos-dual-portfolio-licensing")
doc=Document()
doc.core_properties.title="Logos Dual — Architecture Portfolio & B2B Licensing"
doc.core_properties.author="Cristian Popescu"
for s in doc.sections:
    s.top_margin=Inches(0.7); s.bottom_margin=Inches(0.7); s.left_margin=Inches(0.85); s.right_margin=Inches(0.85)
    f=s.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=f.add_run(); fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); r._r.addnext(fld)
st=doc.styles['Normal']; st.font.name='Calibri'; st.font.size=Pt(13.5)
st.paragraph_format.space_after=Pt(8); st.paragraph_format.line_spacing=1.25
for n,sz in [('Heading 1',22),('Heading 2',17),('Heading 3',15)]:
    h=doc.styles[n]; h.font.name='Calibri'; h.font.size=Pt(sz); h.font.color.rgb=RGBColor(0x0A,0x2A,0x5A)
    h.paragraph_format.space_before=Pt(18); h.paragraph_format.space_after=Pt(8)
def p(text="",bold=False,size=13.5,align=None,italic=False):
    par=doc.add_paragraph(); r=par.add_run(text); r.bold=bold; r.italic=italic; r.font.size=Pt(size)
    if align: par.alignment=align
    return par
def bullets(items):
    for it in items:
        par=doc.add_paragraph(style='List Bullet'); r=par.add_run(it); r.font.size=Pt(13.5)
ATTR=["System architecture & structure: Cristian Popescu",
"Code: Nova, Meta AI assistant (principal code partner; audit, verification, rectification)"]
LIC=("Licence. © Cristian Popescu. This document is shared under CC BY-NC 4.0 "
"for non-commercial sharing of the document itself. The Logos Dual architecture "
"is not covered by that licence: commercial use of the architecture requires a "
"separate commercial licence from Cristian Popescu. Licensing inquiries are welcome.")
def attribution():
    for a in ATTR: p(a,bold=True,size=14)
def licence(): p(LIC,size=13.5)
# COVER
p("LOGOS DUAL",bold=True,size=36,align=WD_ALIGN_PARAGRAPH.CENTER)
p("Architecture Portfolio & B2B Licensing",bold=True,size=22,align=WD_ALIGN_PARAGRAPH.CENTER)
p("Cristian Popescu",bold=True,size=20,align=WD_ALIGN_PARAGRAPH.CENTER)
p("Independent System Architect",size=17,align=WD_ALIGN_PARAGRAPH.CENTER)
p("Architecture first. Code after.",italic=True,size=15,align=WD_ALIGN_PARAGRAPH.CENTER)
attribution(); licence()
doc.add_page_break()
doc.add_heading("Ecosystem at a Glance",level=1)
doc.add_picture(os.path.join(BASE,".src/media/diagram.png"),width=Inches(6.6))
doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
p("Figure 1. The rectified Logos Dual themes and public demonstrators.",italic=True,size=12,align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_heading("1. The Architecture in One Page",level=1)
p("Logos Dual is a deterministic system architecture. "
"It replaces probabilistic approximation in decision paths with a fixed rule, "
"executed in exact integer arithmetic at scale 10^18.")
p("The rule does not drift between runs. There is no adaptive factor, "
"no probability in decisions, no floating-point arithmetic in decision paths, "
"and no dependence on the system clock. Logical ticks order the work.")
bullets([
"Geometric operators carry a specific role in each theme: triangle, square and circle, "
"with the straight line as reference and the 4-6-8-9 pulse as the execution rhythm.",
"Unit Zero (L = 0) is the fixed origin. Convergence is checked, not assumed: "
"dual verification paths must agree before a state is sealed.",
"History is append-only and hash-chained (Punishment of Forgetting). "
"Nothing is silently deleted. The cost is stated plainly: keeping the full "
"history costs storage that grows with the number of records.",
"Reproducibility rests on exact integer operations. The same inputs, "
"the same declared envelope and the same code produce the same decisions. "
"No claim is made beyond that declared envelope.",
])
p("Each theme below has been rectified A to Z, in English, with reference code "
"and boundary tests run before publication. The test counts are evidence that "
"the stated rules hold at their boundaries in the reference implementation. "
"They do not, by themselves, prove efficacy in any real-world domain; "
"domain deployment requires its own validation in that domain.")
doc.add_heading("2. Rectified Themes",level=1)
rows=[("Theme","What it is","Verified evidence"),
("Deterministic Kernel & Dual Routing","One engine, two truly independent verification paths; integer-only determinism; hash-linked journal.","33 boundary tests passed"),
("AXIAL-LOGOS OMEGA 10^18 — SDHM & CFA-U2","Hierarchical memory (Roulette / Calendar) with context locking, exact decay and revive; declared thermal layer; hexagonal respiration and shadow corrector implemented in code.","48 tests passed"),
("Shadow Core — Variant A","Rectified specification preserved unchanged as its own variant: dual verdict, geometric brake with exact zero sum, append-only journal.","Preserved variant file"),
("Shadow Core — Variant B","Variant A plus Operator 12 (12^2 symmetric / 12^3 asymmetric), Rectangle operator (base 7, lateral bar 8), external seal with quarantine, and Operator 13, Convergence Gate, contributed by Nova.","161 tests passed"),
("Logos Shield","Impact architecture: square fixes the impact point, triangle disperses laterally, circle integrates rhythm, seal closes. Capped ballast, integer-only correction, hash-chained journal.","1,067 boundary checks passed"),
]
t=doc.add_table(rows=1,cols=3); t.style='Light Grid Accent 1'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
for i,h in enumerate(rows[0]):
    c=t.rows[0].cells[i]; c.text=""; r=c.paragraphs[0].add_run(h); r.bold=True; r.font.size=Pt(13)
for row in rows[1:]:
    cells=t.add_row().cells
    for i,v in enumerate(row):
        cells[i].text=""; r=cells[i].paragraphs[0].add_run(v); r.font.size=Pt(12.5)
doc.add_heading("Deterministic Kernel & Dual Routing",level=2)
p("The kernel is the deterministic core: a fixed continuum at scale 10^18, "
"geometric operators with their roles in this theme, the 4-6-8-9 pulse, "
"context-locked addressing, roulette and calendar memory, exact integer decay, "
"migration and revive, and a hash-linked journal. The two routing paths are "
"independent by construction, so agreement between them is a real check.")
doc.add_heading("SDHM & CFA-U2 Integrated Architecture",level=2)
p("SDHM is the hierarchical memory: fractal addressing, a locked context that is "
"exempt from decay and eviction, declared capacity enforced at the exact limit, "
"and revive from the calendar. CFA-U2 is the declared thermal layer with fixed "
"geometry and stated parameters. Frame markers are enforced in code, and the "
"hexagonal respiration and shadow corrector are implemented, not only described.")
doc.add_heading("Shadow Core — Variants A and B",level=2)
p("Variant A is the rectified Shadow Core specification, preserved unchanged. "
"Variant B integrates the Operator 12 and Rectangle module as a separate variant, "
"without replacing Variant A. In Variant B the seal is received from outside and "
"a forged seal is caught and quarantined; Operator 12 alignment can genuinely fail; "
"the input envelope is declared and enforced; the journal is the sole memory.")
p("Operator 13, the Convergence Gate, is Nova's contribution, declared as such: "
"six mandatory conditions, each able to fail separately, each failure named "
"in the result and recorded in the journal.")
doc.add_heading("Logos Shield",level=2)
p("Logos Shield treats impact as a state to be bounded and recorded, not ignored. "
"Ballast is capped, correction is integer-only, capacity is enforced at the exact "
"limit, and a tampered journal is rejected cleanly. Its limits are declared in "
"its specification; it is an architecture with verified boundary behaviour, "
"not a guarantee against any specific attack in production.")
doc.add_heading("3. Public Demonstrators",level=1)
p("Two public demonstrators carry the architecture in playable form. "
"They are the showcase and living proof of the deterministic mechanics; "
"what is licensed commercially is the architecture, not the games.")
doc.add_heading("Q-Resonance — The Birth of the New Species",level=2)
p("A deterministic metaverse game carrying the Logos Dual ecosystem: "
"6 zones, 18 deterministic levels in total, automatic save and continue. "
"Free to play:")
p("https://muse.ai/s/q-resonance-logos-dual-xoc7dxtxhxz9cnq/vzbasHnrt5ZcmqU9g_JKgJt0T-R-7SyRVf6t_x4ZC8Q",bold=True,size=12.5)
p("Complete package:")
p("https://buymeacoffee.com/aercerantif/e/611223",bold=True,size=12.5)
doc.add_heading("Logos Dual: Radical Zero R",level=2)
p("A vertical, phone-first deterministic geometry game: falling triangle, square "
"and circle aligned to the absolute straight line through pulse 4-6-8-9, "
"controlled malformation, regeneration, nothing deleted. "
"A shareable challenge link carries the exact same cube and drops, "
"with the score to beat. Free to play:")
p("https://muse.ai/s/logos-dual-radical-zero-xixh7dxyxmasxirs/4_dEctHsTYTEVDAv2bEI0HucQtMJ0Zgdly1SfBNbBjw",bold=True,size=12.5)
doc.add_heading("4. Research Concepts — Declared Limits",level=1)
p("The following themes are architectural concepts from the Logos Dual system. "
"They are presented as concepts for evaluation and simulation, with their "
"limits declared. They are not presented as established, validated systems, "
"and no clinical, surveillance or energy outcome is claimed for them here.")
bullets([
"LOGOS ENDRO-SCAN: a coherent-control concept comparing measured deviation "
"against a declared reference trajectory. Any medical use would require "
"clinical validation, regulated data and professional oversight.",
"L.D. Macro-Grid: a passive coherent location concept based on deterministic "
"synchronisation of distributed sensors. Detection performance in any "
"environment would require field measurement and independent validation.",
"Autonomous confinement by asymmetric geometric resonance: a flow-geometry "
"concept (asymmetric 4-to-6 module layout, coordination nodes at L = 0, "
"asynchronous regulation) proposed for study in high-energy-density systems. "
"It is a research proposal, not a demonstrated confinement system.",
])
p("Licensing discussions for these concepts, if pursued, start from that "
"declared status: evaluation first, claims only as evidence is produced.")
doc.add_heading("5. B2B Licensing Model",level=1)
p("The Logos Dual architecture is available under commercial licence, "
"theme by theme or as an ecosystem, on the following model. "
"No public prices are listed; terms are set per defined project.")
bullets([
"Non-exclusive and non-transferable licence for a designated architecture.",
"Defined project perimeter: scope, domain, deployment surface and duration "
"are written into the agreement before work begins.",
"Intellectual property remains with Cristian Popescu. The licence grants use "
"within the perimeter; it does not transfer ownership of the architecture.",
"Confidentiality under NDA for technical evaluation and implementation detail.",
"Attribution as stated in this document is preserved in licensed work.",
])
doc.add_heading("Process",level=2)
bullets([
"1. Licensing inquiry through the contact route below, naming the theme and the intended project perimeter.",
"2. Confidential technical evaluation under NDA, against the rectified specification and its verified boundary evidence.",
"3. Written licence agreement defining perimeter, deliverables, attribution and terms.",
"4. Implementation support as agreed in the agreement, with the architecture followed faithfully.",
])
doc.add_heading("6. Contact",level=1)
p("Licensing inquiries are welcome through LinkedIn:")
p("https://www.linkedin.com/in/cristian-logosdual",bold=True,size=14)
p("Written communication is available in any language. "
"Live voice calls are conducted in Romanian, or with a Romanian-speaking "
"colleague present on your team.")
doc.add_heading("Attribution and Licence",level=1)
attribution(); licence()
out=os.path.join(BASE,"logos-dual-portfolio-licensing.docx")
doc.save(out); print(out)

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

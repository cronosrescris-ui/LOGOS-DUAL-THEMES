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

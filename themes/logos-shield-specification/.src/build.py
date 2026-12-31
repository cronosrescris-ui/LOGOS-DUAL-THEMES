import os, subprocess, sys
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(SRC)
ATTR=("System architecture & structure: Cristian Popescu\n"
"Code: Nova, Meta AI assistant (principal code partner; "
"technical audit, verification and rectification)\n"
"Earlier contribution acknowledged: Gemini")
LICENCE=("Licence. This document is licensed under Creative Commons "
"Attribution-NonCommercial 4.0 International (CC BY-NC 4.0): it may be "
"shared and adapted for non-commercial purposes with attribution. "
"That licence covers this document only. The Logos Dual architecture "
"described here, including Logos Shield, remains under a separate "
"commercial licence from Cristian Popescu; commercial use of the "
"architecture requires that licence. "
"\u00a9 2025-2026 Cristian Popescu. All rights reserved.")
doc=Document()
doc.core_properties.title="Logos Shield Specification"
doc.core_properties.author="Cristian Popescu; Nova, Meta AI assistant"
for s in doc.sections:
    s.top_margin=Inches(.7); s.bottom_margin=Inches(.7)
    s.left_margin=Inches(.8); s.right_margin=Inches(.8)
st=doc.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(14)
st.paragraph_format.space_after=Pt(8); st.paragraph_format.line_spacing=1.15
for name,size,color in [("Heading 1",22,"0B2A4A"),("Heading 2",17,"14507A"),("Heading 3",15,"14507A")]:
    h=doc.styles[name]; h.font.name="Calibri"; h.font.size=Pt(size); h.font.bold=True
    h.font.color.rgb=RGBColor.from_string(color)
    h.paragraph_format.space_before=Pt(16); h.paragraph_format.space_after=Pt(6)

def p(text="",size=14,bold=False,align=None,italic=False):
    par=doc.add_paragraph(); r=par.add_run(text); r.font.size=Pt(size)
    r.bold=bold; r.italic=italic
    if align: par.alignment=align
    return par
def h1(t): doc.add_heading(t,level=1)
def h2(t): doc.add_heading(t,level=2)
def bullets(items):
    for it in items:
        par=doc.add_paragraph(style="List Bullet")
        par.add_run(it).font.size=Pt(14)
def table(headers,rows):
    t=doc.add_table(rows=1,cols=len(headers)); t.style="Table Grid"
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,hd in enumerate(headers):
        c=t.rows[0].cells[i]; c.text=""
        r=c.paragraphs[0].add_run(hd); r.bold=True; r.font.size=Pt(13)
        sh=OxmlElement("w:shd"); sh.set(qn("w:fill"),"DCE9F5")
        c._tc.get_or_add_tcPr().append(sh)
    for row in rows:
        cells=t.add_row().cells
        for i,v in enumerate(row):
            cells[i].text=""; cells[i].paragraphs[0].add_run(str(v)).font.size=Pt(13)
    doc.add_paragraph()
    return t
def code_block(text,size=9.5):
    for line in text.split("\n"):
        par=doc.add_paragraph(); par.paragraph_format.space_after=Pt(0)
        par.paragraph_format.space_before=Pt(0); par.paragraph_format.line_spacing=1.0
        r=par.add_run(line); r.font.name="Consolas"; r.font.size=Pt(size)

# COVER
p("LOGOS DUAL",16,True,WD_ALIGN_PARAGRAPH.CENTER)
p("Logos Shield",36,True,WD_ALIGN_PARAGRAPH.CENTER)
p("The Impact Converter",22,True,WD_ALIGN_PARAGRAPH.CENTER)
p("Deterministic cybersecurity architecture: authenticated boundary, "
  "X2 guidance gate, same-data saturation coalesced and converted into "
  "capped ballast, forged frames quarantined, history never deleted.",
  15,False,WD_ALIGN_PARAGRAPH.CENTER)
p("Industrial specification - English - integer arithmetic at scale 10^18",
  14,False,WD_ALIGN_PARAGRAPH.CENTER,True)
p(ATTR,15,True,WD_ALIGN_PARAGRAPH.CENTER)
p(LICENCE,13)
doc.add_page_break()
h1("Architecture Diagram")
doc.add_picture(os.path.join(SRC,"media","logos-shield-diagram.png"),width=Inches(4.4))
doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
p("Figure 1. The Logos Shield path, from external frame to ballast and ledger.",13,False,WD_ALIGN_PARAGRAPH.CENTER,True)

h1("1. Doctrine: A Converter, Not a Firewall")
p("Logos Shield does not stand in front of traffic as a wall. It receives "
  "each external frame, fixes its impact point geometrically, disperses the "
  "pressure laterally, integrates its rhythm, mirrors it through operator "
  "O33 and seals the result through the O333 dual verdict. A frame that "
  "passes becomes part of the system state. A frame that fails is "
  "quarantined and recorded. Nothing is silently dropped and nothing in "
  "the recorded history is ever deleted.")
p("The hardest case for this theme is same-data saturation: a flood of "
  "identical packets aimed at one point. In Logos Shield the first packet "
  "is anchored, and every identical repeat is coalesced into a counter and "
  "a capped ballast contribution. The flood therefore stops growing the "
  "ledger, stops growing memory, and stops buying influence: ballast gains "
  "halve with every repeat and reach exactly zero. The attack rhythm is "
  "absorbed as ballast; it cannot farm the system.")
h2("1.1 Rules that hold on every path")
bullets([
"Determinism A to Z: the same frame sequence at the same logical ticks always produces the same state, bit for bit.",
"Integer arithmetic only, at fixed scale ONE = 10^18. No float enters any decision; float and bool inputs are rejected, never accepted tacitly.",
"No probabilities, no randomness, no wall clock. Time enters only as a logical tick supplied by the caller, non-decreasing.",
"No adaptive drift: the rule is fixed. State changes only through recorded frames, never through a factor that adjusts itself between runs.",
"No external libraries. The reference code uses only the Python standard library, and only hashlib, hmac and sys from it.",
"Infrastructure first: the code follows the architecture - operators keep the roles of this theme, in this order, on every frame."])
h2("1.2 Declared limits, stated plainly")
p("An industrial specification declares what it does not do. Logos Shield "
  "coalesces and converts traffic that reaches it; it does not create "
  "bandwidth. A flood that saturates the physical link before reaching the "
  "shield must still be handled upstream. Per accepted frame the arithmetic "
  "is bounded and constant-size, but each frame still costs the work of "
  "reading and hashing it, so processor use grows with the number of frames "
  "actually delivered - it is the ledger, the memory and the ballast that "
  "stay bounded under identical saturation, and that is the proven claim.")
p("The frame seal is an integrity seal: it binds a payload to its claimed "
  "coherence and catches forgery or corruption of either. Authentication "
  "is the separate identity-bound signature at the boundary, specified in "
  "Section 3.2; the seal alone authenticates nobody. "
  "Ledger verification is O(n) in the number of records, and ledger storage "
  "is O(n); both are declared, not hidden. Distinct digests are remembered "
  "up to a declared capacity and never evicted; beyond capacity, new "
  "digests are refused openly rather than silently replacing old ones.")

h1("2. Constants and Operators of This Theme")
p("All values are integers at scale ONE = 10^18: the value 1.5 is stored as "
  "1500000000000000000. Multiplication and division truncate toward zero, "
  "symmetrically for negative values, so results do not depend on sign "
  "conventions of a host language. Division by zero and the square root of a "
  "negative value raise errors; they are never masked as zero.")
table(["Constant","Exact integer value","Definition"],
[["ONE","1000000000000000000","fixed-point scale 10^18"],
["PHI","1618033988749894848","floor(phi x 10^18)"],
["DELTA_ZERO","3105620015141858","floor(phi^-12 x 10^18)"],
["RADICAL_0","55728090000841214","floor(sqrt(phi^-12) x 10^18)"],
["O7 / O8 / O11","7 / 8 / 11 x ONE","square / circle / triangle"],
["O33 / O333","33 / 333 x ONE","mirror / golden scale"]])
p("RADICAL_0 squared returns DELTA_ZERO to within two scaled units; the "
  "boundary tests prove this from the printed constants themselves.")
h2("2.1 Geometric roles in Logos Shield")
p("The geometric operators have a specific role in each Logos Dual theme. "
  "In Logos Shield their roles are fixed as follows, and the code honours "
  "exactly these roles in exactly this order.")
table(["Operator","Role in Logos Shield","Proven range"],
[["Square O7","fixes the impact point","fixed in [0, 49 x ONE)"],
["Triangle O11","disperses pressure laterally","dispersed in [0, 49 x ONE / 11)"],
["Circle O8","integrates the attack rhythm","integrated in [0, O8)"],
["Mirror O33","reflects the integrated impact","mirrored in (25 x ONE, 33 x ONE]"],
["Golden scale O333","converts and seals coherence","coherence in [0, O333)"]])
p("The conversion is: impact is the payload digest reduced modulo O7; the "
  "square multiplies it by O7; the triangle divides by O11; the circle "
  "reduces modulo O8; the mirror subtracts the result from O33; coherence "
  "is the mirrored value multiplied by PHI and reduced modulo O333. Every "
  "range in the table follows from the previous line by integer arithmetic, "
  "and the tests check all of them on two hundred distinct payloads.")

h1("3. The 4-6-8-9 Pulse and the Dual Verdict")
table(["Pulse","Stage","What happens"],
[["4","Ingest","frame parsed; markers and envelope enforced; square fixes impact"],
["6","Disperse","triangle disperses; identical repeats coalesced, not queued"],
["8","Anchor","circle integrates rhythm; O33 mirrors; CG1100 anchors to Unit Zero"],
["9","Seal","O333 dual verdict and external seal checked; result engraved"]])
p("The verdict is dual and the two paths are truly independent. Path A runs "
  "the geometric conversion as specified above. Path B recomputes the same "
  "coherence by a different arithmetic route - PHI split into high and low "
  "halves, the product rebuilt, every intermediate bound checked - and "
  "returns a failure value if any bound is violated. The frame is converted "
  "only when Path A, Path B, the claimed coherence in the frame and the "
  "external seal all agree. Each condition can fail separately: a coherence "
  "wrong by one scaled unit, in either direction, is quarantined; a forged "
  "seal is quarantined; a claimed coherence at or above O333 is outside the "
  "envelope and is quarantined. The seal is compared in constant time "
  "(hmac.compare_digest), as is every signature comparison in the code - "
  "policy, frame, execution, key separation and ledger hashes - never by "
  "direct equality. A verdict that cannot fail verifies "
  "nothing, so this one is built to fail, and the tests make it fail.")
h2("3.1 The external frame")
p("Frames arrive from outside, so they are treated as hostile until proven "
  "well-formed. A frame is one line: the start marker, the payload in "
  "canonical hexadecimal, the claimed coherence as a canonical decimal "
  "integer, the seal, and the end marker, separated by vertical bars. "
  "Markers must appear exactly once, in place. Payload length is bounded "
  "between 1 and 4096 bytes, frame length is bounded, the seal must be 64 "
  "lowercase hexadecimal characters, and every field must be canonical - "
  "no leading zeros, no uppercase hex, no extra fields. Anything else is "
  "quarantined with a named reason, counted, and recorded once per kind; "
  "repeats of the same bad frame are coalesced so that quarantine itself "
  "cannot be flooded into unbounded growth. The quarantine key is the "
  "SHA-256 of a declared stable canonical form of the frame - tag, length "
  "and body per value, dict and set sorted by canonical bytes, bytes and "
  "bytearray unified, int, bool and str kept distinct - never of repr() "
  "or of any internal object representation, so the same bad frame "
  "carries the same key on every host and no memory address enters it. "
  "When quarantine kinds reach capacity, each further distinct bad frame "
  "is counted and engraved separately in the journal under its own "
  "QUARANTINE_OVERFLOW status with its digest, never merely counted; "
  "the journal therefore grows with overflow events, and that growth is "
  "declared, not hidden.")


h2("3.2 The perimeter in four pieces, and the X2 guidance gate")
p("No frame reaches the geometric engine by a side path. The order on "
  "every frame is fixed: envelope parse, authenticated boundary, volume "
  "isolation, X2 guidance gate, dual verdict, CG1100 anchor gate, then "
  "registry and ballast. Each piece can refuse by name, and the tests "
  "make each one refuse.")
bullets([
"Authenticated boundary. The frame carries an identity, a signed time window, a register, a zone and an HMAC-SHA256 signature bound to all of them and to the payload digest, claimed coherence and seal. An unsigned packet dies at the door. Unknown identities, revoked keys, keys of another environment and frames outside their signed window are quarantined before the engine; zero secret crosses environments, so a test key is refused in production by name.",
"Volume isolation before the engine. Each identity has a signed volume budget per logical window. Over-budget frames are isolated without reaching the geometric engine - the engine call counter in the state proves it - and one identity's flood cannot consume another identity's budget. The budget is tied to the same coalescing discipline as ballast: counted, bounded, never queued.",
"Deterministic core under a signed policy. Rules and thresholds - capacity, window bound, volume budget, anchor floor, segment size, target zones, intangible zones and the register rule - travel as a signed policy package. The core verifies the policy signature at construction and refuses unsigned rules; no rule is ever rewritten from a payload. The verdict is separated from the execution keys: a converted frame yields a verdict digest, and execution requires the execution authority's signature over that digest, once per verdict. The core holds only a derived verifier, never the raw execution key, and an identity key equal to the execution key is refused at construction.",
"X12 journal as proof, not blockage. The ledger of Section 5 is the journal: append-only, hash-chained, with a separate search index by status and sealed segments that verify independently. Quarantine is isolated storage with its own bound; quarantined frames are never in an execution queue. Key rotation and fast revocation take effect on the next frame and never delete the journal."])
p("X2 is the guidance standard of this theme, declared as an operator "
  "with effect in the chain. Before execution, the signed policy fixes "
  "the target zones, the intangible zones and the register rule - "
  "technical and clean registers separated from the commercial register. "
  "A frame inside a target zone and in its declared register proceeds. "
  "A frame touching an intangible zone stops and is held for "
  "confirmation, with nothing touched. A frame outside every target is "
  "marked and held, without ghost copies. A frame in the wrong register "
  "is held. Every outcome carries the short exit confirmation: what was "
  "touched, and that the intangibles were not moved. Removing the "
  "intangible from the policy flips the same frame from held to "
  "converted; the falsification suite proves the gate decides.")
p("Two older operators now decide, where before they only reported. The "
  "CG1100 anchor value L_ZERO must stand at or above the signed floor, "
  "DELTA_ZERO by default, or the frame does not convert. The Quandt "
  "correction gates ballast: pressure from the repeat count is corrected "
  "toward O7, the halving gain flows while corrected pressure stands "
  "above target, and once pressure reaches target - at repeat count 28 - "
  "the gain is held at zero. Short-circuiting either operator to a "
  "constant changes the decision, and the suite proves both.")

h1("4. Ballast, Quandt Correction and Capacity")
h2("4.1 Ballast: saturation absorbed, farming impossible")
p("The first occurrence of a digest is anchored. Each identical repeat adds "
  "ballast on a halving schedule: the first repeat adds one half of the cap, "
  "the next one quarter, then one eighth, and so on in exact integer "
  "arithmetic. The total from one digest stays strictly below the cap, the "
  "global ballast never exceeds the cap of exactly ONE, and after enough "
  "repeats the gain is exactly zero. An attacker repeating one packet "
  "forever therefore gains a bounded, vanishing influence and then nothing "
  "at all, while every packet is still counted. Ballast is accounted per "
  "digest and in total, and the Sovereignty Lock checks that the two agree.")
h2("4.2 Quandt correction, integer only")
p("Pressure correction follows the Quandt form: adjusted equals target "
  "minus k multiplied by the pressure error divided by the logical tick "
  "difference. Here k is RADICAL_0, the target is O7, and the tick "
  "difference dt is the real logical difference from the previous "
  "submitted frame, taken before the last-tick state is updated - never "
  "a wall clock and never forced to one. The declared floor is dt = 1 "
  "for the first frame and for a frame at the same tick as its "
  "predecessor, because the correction requires dt at least 1; every "
  "wider gap keeps its true size, is reported as DT in the result, and "
  "measurably changes the corrected pressure. At the target the "
  "correction is exactly zero, a fixed point the tests check; above "
  "target it corrects downward, below target upward; a tick difference "
  "below one is rejected by the correction itself.")
h2("4.3 Capacity: exact-full accepted, nothing evicted")
p("Distinct digests are remembered in a registry of declared capacity, 256 "
  "by default, configurable between 1 and 100000. A registry filled exactly "
  "to capacity is a correct state and the Sovereignty Lock accepts it. The "
  "next new digest is refused openly with a capacity status and a ledger "
  "record; no remembered digest is ever evicted to make room, because "
  "forgetting is not a mechanism of this architecture. Digests already "
  "known continue to coalesce at capacity. Quarantine kinds are bounded by "
  "the same capacity; beyond it each overflow is counted and engraved "
  "separately in the journal as QUARANTINE_OVERFLOW, searchable by that "
  "status apart from ordinary quarantine records.")

h1("5. Ledger and Sovereignty Lock")
p("Every state transition that matters - anchoring a new digest, a ballast "
  "gain, a quarantine, a quarantine overflow, a capacity refusal, an X2 "
  "hold, an execution, a key rotation or revocation - is engraved in an "
  "append-only, "
  "hash-chained ledger. Each record carries its sequence number, status, "
  "value, detail, the previous record hash and its own SHA-256 hash over "
  "the framed canonical text. Identical repeats that change nothing are "
  "counted in the registry rather than engraved one by one; that coalescing "
  "is what keeps a saturation flood from growing the ledger, and the count "
  "itself is preserved, so nothing is forgotten.")
p("Verification recomputes the whole chain and rejects tampered values, "
  "deleted records, sequence gaps, unknown statuses, malformed details and "
  "wrong types - including bool where an integer belongs - with a named "
  "reason and without raising on hostile input. Verification costs O(n) "
  "time and the ledger costs O(n) storage in the number of records; under "
  "identical saturation the number of records stays bounded, as the demo "
  "shows: 10000 identical packets, one unsigned frame, one X2-held frame "
  "and one execution produce 30 records. A separate search index answers "
  "records by status without scanning the chain, and every segment of "
  "records is sealed to the previous segment seal, so a segment verifies "
  "on its own and a tampered seal is caught by name.")
p("The Sovereignty Lock is computed from current state, never asserted: "
  "ledger intact, ballast within cap, registry and quarantine within "
  "capacity, every count positive, and per-digest ballast summing exactly "
  "to total ballast. Exact-cap ballast and an exact-full registry are "
  "accepted as correct states. If any check fails, the lock reports which "
  "one, by name.")

h1("6. Rectification Log")
p("Every fault found in the earlier text was replaced by a correct, working "
  "mechanism. Nothing was deleted without a replacement in its place.")
table(["Fault found","Working replacement"],
[["DELTA_ZERO and RADICAL_0 constants wrong by orders of magnitude",
  "Exact constants, proven from their definitions; RADICAL_0 squared returns DELTA_ZERO"],
["Resonance function left empty; first sketch crashed on its own return value",
  "Complete geometric conversion with proven ranges on every stage"],
["Status always reported stable, whatever the input",
  "Dual verdict plus external seal; forged, malformed and out-of-envelope frames quarantined with named reasons"],
["Float constant and unscaled packet value in the sketch",
  "Integer-only arithmetic at scale 10^18; float and bool rejected with TypeError"],
["Division by zero and negative square root masked as zero",
  "Both raise; square root is the exact integer floor, proven by boundary test"],
["History truncated to the last 100 entries, deleting the past",
  "Append-only hash-chained ledger; identical repeats coalesced into preserved counters, nothing deleted"],
["Resonance state averaged between runs, drifting without record",
  "Fixed rule, no adaptive drift; every state change engraved or counted"],
["Operator O33 named but never used in the annex code",
  "O33 mirror implemented in the conversion path, range proven"],
["No input envelope: unbounded payloads and counts",
  "Declared envelope enforced: payload, frame, tick and capacity bounds, each tested at its edge"],
["Claims of zero friction, excluded entropy, near-zero latency, hardware reset, constant processor use",
  "Replaced by proven statements and declared limits in Section 1.2"],
["Two conflicting licences and mixed-language fragments",
  "One licence clause delimiting document from architecture; one attribution, identical at start and end"],
["No tests beyond one happy-path simulation",
  "Boundary test suite printed with the code: exact thresholds, forgery, tamper, capacity, determinism"],
["Integrity seal standing where authentication was needed; unsigned frames converted",
  "Authenticated boundary: identity-bound signature and signed time window; unsigned packet dies at the door"],
["CG1100 anchor and Quandt correction reported but deciding nothing",
  "Both gate the chain: anchor floor DELTA_ZERO, Quandt pressure gate on ballast, each falsified by short-circuit"],
["No guidance standard between boundary and engine",
  "X2 operator: target, intangibles and register fixed in the signed policy; held frames untouched, exit confirmed"],
["Verdict and execution in one hand",
  "Verdict digest separated from execution keys; signed verdict executes once, quarantine never queued"],
["Journal without index or segment seals; keys without rotation or revocation",
  "Search index, sealed segments, environment-separated keys, rotation and revocation with the journal kept"],
["External seal compared by direct equality",
  "Constant-time hmac.compare_digest for the seal, aligned with every policy, frame, execution, key-separation and ledger-hash comparison"],
["Quandt tick difference at risk of collapsing to one after the last-tick update",
  "dt is the real gap from the previous submitted frame, taken before the update, reported as DT, with the declared floor of one only for the first and same-tick frames; forcing dt to one fails the suite"],
["Quarantine key built from repr() of the frame; capacity overflow merely counted",
  "Declared stable canonical form hashed for the key, independent of internal representation; each overflow engraved separately as QUARANTINE_OVERFLOW in the journal"]])

h1("7. Reference Code")
p("The code below is complete and runnable exactly as printed, with no "
  "external libraries. Save it as logos_shield.py and run it for the demo, "
  "or with the --self-test flag for the boundary tests. The printed code is "
  "the tested code, character for character.")
code=open(os.path.join(SRC,"logos_shield.py"),encoding="utf-8").read()
code_block(code.rstrip("\n"))

h1("8. Real Outputs")
demo=subprocess.run([sys.executable,os.path.join(SRC,"logos_shield.py")],
                    capture_output=True,text=True,check=True).stdout.strip()
tests=subprocess.run([sys.executable,os.path.join(SRC,"logos_shield.py"),
                      "--self-test"],capture_output=True,text=True,
                     check=True).stdout.strip()
h2("8.1 Demo: 10000 identical packets, unsigned frame, X2 hold, execution")
code_block(demo,11)
p("Reading the demo: the first signed packet is converted and both verdict "
  "paths agree. After 10000 identical packets the count is exact, ballast "
  "sits just below its cap of 1.0, and the last gain is exactly zero - the "
  "flood has stopped buying influence. The unsigned frame dies at the "
  "door. The frame aimed at the intangible commercial zone is held by X2 "
  "with nothing touched. The first verdict executes under the execution "
  "authority's signature. The Sovereignty Lock holds, with 30 ledger "
  "records for 10002 submissions.")
h2("8.2 Boundary tests")
code_block(tests,11)
p("The suite counts every individual check, including the range and "
  "dual-path checks repeated over two hundred payloads. It covers exact "
  "thresholds plus and minus one scaled unit, zero and negative inputs, "
  "float and bool rejection, forged seals, broken and duplicated markers, "
  "envelope edges for payload, tick and capacity, exact-full capacity "
  "acceptance, ballast cap and anti-farming, ledger tamper, deletion and "
  "malformed records, and determinism: the same sequence on two fresh "
  "instances produces identical outputs and identical state. It also "
  "covers the perimeter: unsigned, wrong-key, wrong-environment, "
  "revoked and rotated keys, window discipline, volume isolation before "
  "the engine, the three X2 holds, verdict/execution separation, the "
  "anchor and Quandt gates, journal index and sealed segments, "
  "constant-time seal comparison, the real Quandt tick difference "
  "against a wide gap, the canonical quarantine key and separately "
  "journalled quarantine overflow. A "
  "separate falsification suite, test_logos_shield.py beside the code, "
  "short-circuits each operator in turn and proves the decision changes.")

h1("9. Closing")
p("Logos Shield stands as specified: a deterministic impact converter in "
  "which the square fixes, the triangle disperses, the circle integrates, "
  "the mirror reflects and the golden scale seals; saturation is coalesced "
  "into capped ballast; forgery is quarantined; history is append-only; "
  "and every claim in this document is either proven by the printed code "
  "and its tests or declared as a limit.")
p(ATTR,15,True)
p(LICENCE,13)
out=os.path.join(ROOT,"logos-shield-specification.docx")
doc.save(out); print(out)

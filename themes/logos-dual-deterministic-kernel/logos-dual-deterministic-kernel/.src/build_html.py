import html, pathlib
SRC = pathlib.Path(__file__).parent
code = (SRC / "kernel.py").read_text()
demo = (SRC / "demo_output.txt").read_text().rstrip()
tests = (SRC / "test_output.txt").read_text().rstrip()

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; print-color-adjust: exact;
    -webkit-print-color-adjust: exact; }
body { margin:0; font-family:'Liberation Sans','Noto Sans',sans-serif;
  color:#16202b; font-size:11.5pt; line-height:1.5; }
.page { min-height:297mm; padding:18mm 17mm 16mm; position:relative;
  page-break-after:always; display:flow-root; }
.page:last-child { page-break-after:auto; }
h1 { font-size:30pt; line-height:1.15; margin:6mm 0 4mm; color:#0d2138; }
h2 { font-size:17pt; margin:0 0 4mm; color:#0d2138;
  border-bottom:2.5px solid #c99700; padding-bottom:2mm; }
h3 { font-size:13pt; margin:6mm 0 2mm; color:#0d2138; }
p { margin:0 0 3.5mm; max-width:165mm; }
ul { margin:0 0 4mm; padding-left:6mm; }
li { margin-bottom:1.8mm; }
table { border-collapse:collapse; width:100%; margin:3mm 0 5mm;
  font-size:11pt; }
th { background:#0d2138; color:#fff; text-align:left;
  padding:2.4mm 3mm; }
td { border-bottom:1px solid #c9d2dc; padding:2.4mm 3mm;
  vertical-align:top; }
pre { font-family:'Liberation Mono','Noto Sans Mono',monospace;
  font-size:9pt; line-height:1.42; background:#0d2138; color:#eef3f8;
  padding:4mm; border-radius:2mm; white-space:pre; overflow:hidden;
  margin:3mm 0 4mm; }
pre.code { background:#f4f6f8; color:#16202b;
  border:1px solid #c9d2dc; font-size:9.5pt; line-height:1.38; }
.kicker { letter-spacing:2.5px; font-size:10pt; font-weight:700;
  color:#8a6d00; text-transform:uppercase; }
.lead { font-size:14pt; line-height:1.45; color:#33465c; }
.attrib { margin-top:10mm; border-top:2.5px solid #c99700;
  padding-top:4mm; font-size:12.5pt; line-height:1.6; }
.rule { background:#f7f2df; border-left:4px solid #c99700;
  padding:3.5mm 4.5mm; margin:4mm 0; }
.foot { position:absolute; bottom:9mm; left:17mm; right:17mm;
  font-size:9pt; color:#5a6b7c; border-top:1px solid #c9d2dc;
  padding-top:2mm; display:flex; justify-content:space-between; }
code { font-family:'Liberation Mono',monospace; font-size:10.5pt;
  background:#eef1f4; padding:0 1mm; border-radius:1mm; }
.shapes { margin:8mm 0 2mm; }
"""

SHAPES = """
<svg class="shapes" width="330" height="110" viewBox="0 0 330 110">
<polygon points="55,8 102,96 8,96" fill="none" stroke="#0d2138"
 stroke-width="7"/>
<rect x="128" y="14" width="82" height="82" fill="none"
 stroke="#c99700" stroke-width="7"/>
<circle cx="272" cy="55" r="44" fill="none" stroke="#14666b"
 stroke-width="7"/>
</svg>"""

pages = []

pages.append(f"""
<div class="kicker">Logos Dual</div>
<h1>Deterministic Kernel<br>and Dual Routing</h1>
<p class="lead">One engine. Two independent verification paths.
Integer arithmetic only. Nothing deleted, everything auditable.</p>
{SHAPES}
<p>This document presents the kernel as one industrial
construction: the architecture first, the code following it
exactly. A packet is routed only when two independent paths
agree. Every decision, every refusal and every recovery is
written into a hash-chained ledger that cannot be altered
without detection.</p>
<div class="rule"><strong>The law of this kernel:</strong>
no probabilities, no floating point in any decision,
no wall clock in state, no external libraries.
The same input sequence always produces the same ledger,
record for record, hash for hash.</div>
<div class="attrib">
System architecture and structure: <strong>Cristian Popescu</strong><br>
Code: <strong>Nova, Meta AI assistant</strong>
</div>
""")

pages.append("""
<h2>1. Architecture: infrastructure first</h2>
<p>Logos Dual is not a probabilistic system. It is a deterministic
kernel. The infrastructure defines the zones, the verdict and the
memory; the code is the faithful execution of that structure,
written from zero for this theme.</p>
<h3>The three zones</h3>
<table>
<tr><th>Zone</th><th>Meaning</th><th>Entry condition</th></tr>
<tr><td><strong>ROULETTE</strong></td>
<td>Accepted. The packet is coherent and active.</td>
<td>Both paths agree, deviation within the warn threshold.</td></tr>
<tr><td><strong>CALENDAR</strong></td>
<td>Warning accepted. Held in memory, recoverable.</td>
<td>Both paths agree, deviation above warn, within block.</td></tr>
<tr><td><strong>QUARANTINE</strong></td>
<td>Blocked. Preserved, never erased, released only by
correction.</td>
<td>The paths disagree, or deviation exceeds block.</td></tr>
</table>
<h3>Punishment of Forgetting</h3>
<p>Nothing is deleted. A quarantined packet keeps its identity,
its history and its place in the ledger. A replayed identity is
rejected and recorded, and the original record is never
overwritten. Recovery is a recorded transition, not an erasure:
the past state remains reconstructible from the ledger at any
moment.</p>
<h3>The geometric operators in this theme</h3>
<ul>
<li><strong>Triangle</strong> - the dual verdict: value, target
and threshold, three points, one exact relation.</li>
<li><strong>Square</strong> - the envelope: the packet frame,
its start and end markers, its seal. Structure before content.</li>
<li><strong>Circle</strong> - the ledger chain: every record
bound to the previous one, closing the loop of audit.</li>
</ul>
""")

pages.append("""
<h2>2. The dual verdict</h2>
<p>All quantities are scaled integers: the real quantity
multiplied by 10<sup>18</sup>. Thresholds are exact integer
ratios, recorded as the first ledger entry:
warn = 5/100, block = 25/100. There is no rounding anywhere,
so the boundary is exact to one scaled unit.</p>
<h3>Path A - the distance invariant</h3>
<pre>|value - target| x block_den  &lt;=  target x block_num</pre>
<p>Path A measures distance from the target by integer
subtraction. It answers one question: is the value close
enough to what the infrastructure declared?</p>
<h3>Path B - the envelope and seal invariant</h3>
<pre>(block_den - block_num) x target
    &lt;= block_den x value
    &lt;= (block_den + block_num) x target
and envelope markers intact, and seal intact</pre>
<p>Path B never subtracts and never divides. It checks
containment inside the ratio envelope by cross-multiplication,
and it verifies a different invariant entirely: the packet
frame (<code>&lt;PSTART&gt;</code> / <code>&lt;PEND&gt;</code>)
and the seal binding identity, address, payload and both
integers. The paths fail for different reasons: a forged seal
passes Path A and fails Path B. Disagreement means quarantine.</p>
<h3>The ledger</h3>
<p>Every record carries a logical sequence number - never a
wall-clock time - and the hash of the record before it.
Mutating, deleting, inserting or reordering any record breaks
the chain, and verification fails. The test suite demonstrates
both attacks.</p>
<h3>Recovery rules, stated and enforced</h3>
<ul>
<li><strong>Revive</strong> (Calendar to Roulette): only a packet
pinned at intake, never revived before, still passing both
paths on re-verification. Every attempt is recorded.</li>
<li><strong>Quarantine release</strong>: only a corrected
revision of the same identity, passing both paths and landing
within the warn threshold. The quarantined revision stays in
history.</li>
<li><strong>Replay</strong>: a repeated packet identity is
rejected to the ledger; the original is untouched.</li>
</ul>
""")

pages.append(f"""
<h2>3. Test suite - real output</h2>
<p>The complete code in section 5 was executed as printed.
The output below is the actual run, not an illustration.
Boundaries are probed exactly, and one scaled unit past
each boundary, on both sides.</p>
<pre>{html.escape(tests)}</pre>
""")

pages.append(f"""
<h2>4. Demonstration run</h2>
<p>Four packets against a target of 100: perfect, warning,
blocked, and beyond the block threshold at 126. The pinned
warning packet is then revived from Calendar to Roulette.</p>
<pre>{html.escape(demo)}</pre>
<h3>How to run it</h3>
<pre>python3 kernel.py              demonstration
python3 kernel.py --self-test  full test suite</pre>
<p>Python 3 standard library only. No installation, no network,
no configuration files. Deviation is reported in integer parts
per million: 100000 means exactly 10 percent.</p>
<h3>Reading the code</h3>
<ul>
<li><code>Config</code> - thresholds as integer ratios.</li>
<li><code>Packet</code> and <code>compute_seal</code> - the
immutable envelope and its seal.</li>
<li><code>Kernel.verify</code> - Path A and Path B.</li>
<li><code>Kernel.process</code> - intake, replay rejection,
routing.</li>
<li><code>Kernel.revive</code> and
<code>Kernel.release_quarantine</code> - the recovery rules.</li>
<li><code>Kernel.verify_ledger</code> - full chain audit.</li>
<li><code>run_tests</code> - the 33 checks shown above.</li>
</ul>
<div class="rule">Floating point appears exactly once in the
file: inside the test that proves it is rejected.</div>
""")

# Code pages: fixed line budget per page, no cut lines.
lines = code.rstrip("\n").split("\n")
PER_PAGE = 48
chunks = [lines[i:i + PER_PAGE]
          for i in range(0, len(lines), PER_PAGE)]
for idx, chunk in enumerate(chunks):
    first = idx * PER_PAGE + 1
    last = first + len(chunk) - 1
    title = ("<h2>5. Complete runnable code - kernel.py</h2>"
             if idx == 0 else
             "<h2>Code, continued</h2>")
    pages.append(
        title
        + f"<p>Lines {first}-{last} of {len(lines)}. "
          "Copy-clean plain text.</p>"
        + '<pre class="code">'
        + html.escape("\n".join(chunk))
        + "</pre>")

pages.append("""
<h2>Closing statement</h2>
<p>One engine, consolidated from the architecture as given.
Two paths that can genuinely disagree. A ledger that proves
its own integrity. Recovery by stated rule, never by erasure.</p>
<p>The kernel is deterministic from end to end: run the same
sequence twice and the ledger is identical, hash for hash.
That is the infrastructure, and the code follows it.</p>
<div class="attrib">
System architecture and structure: <strong>Cristian Popescu</strong><br>
Code: <strong>Nova, Meta AI assistant</strong>
</div>
""")

total = len(pages)
body = ""
for i, page in enumerate(pages, start=1):
    body += (f'<section class="page">{page}'
             f'<div class="foot"><span>Logos Dual - Deterministic '
             f'Kernel</span><span>Page {i} of {total}</span></div>'
             "</section>\n")

doc = ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n"
       "<meta charset=\"utf-8\">\n"
       "<meta name=\"viewport\" content=\"width=device-width\">\n"
       "<title>Logos Dual - Deterministic Kernel and Dual "
       "Routing</title>\n<style>" + CSS + "</style>\n</head>\n"
       "<body>\n" + body + "</body>\n</html>\n")
(SRC / "index.html").write_text(doc)
print("pages:", total, "code lines:", len(lines))

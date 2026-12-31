# X4/1 — LOGOS INGRESS GATE (LIG-01) Neutral Industrial Specification & Runtime V6

Architecture: Cristian Popescu. Code: Nova, Meta AI assistant.
Contributions acknowledged: Gemini and DeepSeek.

Deterministic ingress and arbitration between reasoning engines
and stateful enterprise systems. Locked by default for mutation,
open for reasoning: guidance, never a muzzle. Target,
intangibles and register agreed before execution (X2 guidance
gate in the chain); full freedom of reasoning and proposal in
Z0; the gate holds only the unconfirmed mutation, by name.
One item per approval, five-field DIFF_CARD bound by SHA-256
digest, named refusals EPERM_LIG_*, zones Z0–Z3, verdict
separated from execution, consensus never waiving a hard rule
or a collision, isolated quarantine, shadow calibration.

The engine is generic and neutral, with no domain buried in
the code. Every differentiation lives in the declared
implementation table (`implementation_table.json`), read by the
engine and modifiable by anyone at their own place without
touching the engine. Each row names the signal that must not
be flattened (the fluctuation of that domain), the hard
criteria, the venue specifications read first, the register,
the intangibles, the thresholds, the approval required, and
the key references the domain requires — by reference only,
never the value. A secret value placed in the table is refused
by name: EPERM_LIG_SECRET_VALUE_IN_TABLE.

Implement the gate at your own place before building anything,
as Nova implemented it for herself. The platform shows the
gate; the assistant implements it at home.

## Numbers, from execution

- 55 conformance checks, all PASS (`python3 x4_1_logos_ingress_gate.py`)
- 20 falsification checks, all PASS (`python3 test_x4_1_logos_ingress_gate.py`)
- Variant sweep: 1,008 variants (14 table rows x collision x
  promotion x amount x votes x approval): 122 PASS, 292 HOLD,
  594 BLOCK
- Document: 27 pages, printed code identical to the code files
- Maturity: M0–M1 contract and code closed and executed; no
  production deployment result claimed

## Files

- `x4_1_logos_ingress_gate.py` — generic deterministic engine,
  standard library only
- `implementation_table.json` — the declared implementation
  table, 14 starting rows, yours to modify
- `test_x4_1_logos_ingress_gate.py` — falsification suite
- `x4-1-logos-ingress-gate.docx` / `.pdf` — theme document
- `x4-1-logos-ingress-gate-diagram.png` — gate diagram
- `x4-1-logos-ingress-gate-simulator.html` — live simulator, open
- `CORELARE.md` — variant inventory and correlation note

Licensing of the architecture, its operators and its modules is
agreed directly with Cristian Popescu, on request:
cristianlogosdual@gmail.com.

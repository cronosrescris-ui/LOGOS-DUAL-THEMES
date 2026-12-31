# X3/2 — Pulsed Infrared Thermography on Aluminum (Al 1050) — A1 Reverse-Return-to-Null

Architecture: Cristian Popescu. Code: Nova, Meta AI assistant.

Deterministic pulsed infrared thermography on commercially pure aluminum
(EN AW-1050A / Al 1050) under the A1 Reverse-Return-to-Null contract:
every measurement is a closed transaction — X2 gate, null baseline,
forward pulse (4, 6, 8, 9), reverse return, closure at L = 0 — with
exact integer arithmetic at scale ONE = 10^18, a non-deleting anomaly
basket, and named refusals instead of silent repair.

The normalised cooling curve cancels multiplicative surface emissivity;
phase lag reads defect depth; a surface change during the pulse window
breaks closure and is isolated in one step.

## Numbers, from execution

- 39 conformance checks, all PASS (`python3 x3_2_pulsed_ir_aluminum.py`)
- 12 falsification checks, all PASS (`python3 test_x3_2_pulsed_ir_aluminum.py`)
- Variant sweep: 63,840 variants (frequency x depth x emissivity x
  defect), 33,030 coherent (51.7%), 11,010 surface-film isolations
- Document: 24 pages, with M3 bench dossier section 8.2 and bench partner letter appendix C, printed code identical to the code files
- Maturity: M0/M1 contract and code closed, M2 coupled model,
  M3 bench protocol ready to execute, no bench results claimed

## Files

- `x3_2_pulsed_ir_aluminum.py` — deterministic integer reference engine,
  standard library only
- `test_x3_2_pulsed_ir_aluminum.py` — falsification suite
- `x3-2-pulsed-ir-aluminum.docx` — theme document
- `x3-2-pulsed-ir-aluminum-diagram.png` — cycle diagram
- `x3-2-pulsed-ir-aluminum-simulator.html` — live simulator, open
- `CORELARE.md` — correlation note

Licensing of the architecture, its operators and its modules is agreed
directly with Cristian Popescu, on request.
- `x3-2-bench-dossier.md` — M3 bench dossier, two tiers, raw data return
- `x3-2-bench-partner-letter.md` — neutral bench partner letter, English
  ready to send and Romanian, sent only at Cristian Popescu's word

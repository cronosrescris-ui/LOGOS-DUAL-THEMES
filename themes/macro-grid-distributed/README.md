# Macro-Grid — Logos Dual

Distributed architecture for passive bistatic detection of
low-altitude composite targets: deterministic geometry at scale
10^18, Continuous Flow Architecture, and the national coherent
mesh. One work of fifty modules, in its own package.

**System architecture & structure:** Cristian Popescu
**Code and structuring:** Nova, Meta AI assistant (principal code partner)
**Earlier contributions acknowledged:** Gemini and DeepSeek

## The work

- **50 modules**, each with its own functionality and place in
  the frame, from the sensing chain and bistatic geometry to
  Continuous Flow Architecture, CG1100, the operator field
  1–333, the Axial-Logos Omega kernel and the Cosmic Grain
  operator matrix 0–33.
- **160 specification conformance checks** executed in the theme
  code, plus **16 falsification checks** beside it.
- **Correlation computation across 2,477,260,800 points**
  (16×36×16×21×8×4×10×10×4), coherent region 5.09%
  (126,220,409 coherent points), correspondence sample of 6,144
  points checked point by point.
- Bistatic position solved from measured path sums:
  computed ellipse intersection branches, integer
  Gauss-Newton refinement of position and clock biases,
  redundancy N > 2 + K, residual reported separate; the
  final lock decision is one gate of solution, Omega kernel
  verdict, MPNU [33] factor and PCL anomaly.
- Dielectric thresholds 0.008 / 0.010 / 0.012; Doppler bands
  15–250, 20–150 and 15–200 Hz; static ground below 2.5 Hz.
- Every seal comparison stands in constant time
  (`hmac.compare_digest`); the anchor ledger genesis head
  stands at the generated seal length, 64 hex characters.
- The worked example states the fuel table values exactly:
  hydrogen 72.0 kJ / 2.4 ms, ammonia 11.16 kJ / 30.0 ms,
  jet fuel 25.8 kJ / 10.0 ms.
- The document carries 18 sections without a numbering jump;
  its printed code, extracted section by section, is identical
  to `macro_grid.py` and `macro_grid_sweep.py`.
- Software scope **M1–M2**; bench and field work stands as the
  **M3 interface contract** (GNSS/PTP synchronisation strictly
  under 100 ns, SDR I/Q capture, direct-wave cancellation, CFAR
  threshold on real noise). No measured bench or field result is
  claimed.

The description, the separate code and the checks state the same
thing. The separate code files are the proof that runs; for audit
or implementation, the clean source governs rather than any
document conversion.

## Files in this package

- `macro-grid-distributed.docx` — the complete document of the
  theme, structure and diagrams as built.
- `macro_grid.py` — the theme code; the decision path uses
  the standard library only, deterministic integers only.
  NumPy is declared for the state-correspondence form and
  the sweep, and never enters a decision.
- `macro_grid_sweep.py` — the massive correlation computation,
  declared library NumPy.
- `test_macro_grid.py` — falsification checks beside the code.
- `macro-grid-architecture-diagram.png`,
  `macro-grid-mesh-diagram.png`,
  `macro-grid-correlation-diagram.png` — the diagrams of the work.
- `CORELARE-X9.md` — the correlation map of this package.
- `macro-grid-distributed-previous-variant.txt` and
  `macro-grid-national-previous-variant.txt` are previous
  variants of the theme, kept as variants; they are not the
  current statement of the work. The current statement is the
  document, the code and the checks above.

## Run the checks

```bash
python3 macro_grid.py
```

Expected final line:

```text
Specification conformance checks passed: 160
```

```bash
python3 test_macro_grid.py
```

Expected final line:

```text
SUMMARY executed=16 passed=16 failed=0
```

Only checks that execute are counted.

Licence: © 2025–2026 Cristian Popescu. The document is licensed
under Creative Commons Attribution-NonCommercial 4.0
International (CC BY-NC 4.0), for the document only,
non-commercially. The Logos Dual architecture itself is licensed
separately, commercially, by Cristian Popescu. Licensing
inquiries are welcome at cristianlogosdual@gmail.com.
Multi-layer passive neutralization is excluded from the document
and is negotiated separately under licensing.

Entropy is a choice. Coherence is a mathematical necessity.

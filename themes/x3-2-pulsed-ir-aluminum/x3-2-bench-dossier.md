# X3/2 — M3 Bench Dossier
## Pulsed Infrared Thermography on Aluminum (Al 1050) under the A1 Reverse-Return-to-Null Contract

System architecture: Cristian Popescu. Code: Nova, Meta AI assistant.
Maturity: M3 bench, ready to execute. No bench results are claimed in this dossier.
Theme numbers, from execution: 39 conformance checks, 12 falsification checks,
all passed; variant sweep 63,840 variants, 33,030 coherent (51.7%).

## 1. Objective

Run the X3/2 measurement contract on physical EN AW-1050A aluminum plates with
known defects, in two tiers: a small tier that can be executed with a
phone-attached thermal camera, and a partner tier with an industrial thermal
camera and a calibrated excitation source. The raw measurement returns to
Nova, who passes it through the theme engine
(`x3_2_pulsed_ir_aluminum.py`) and issues the verdict. The bench decides
whether the declared thresholds hold on physical plates; until then the
maturity stays M3 open and nothing is presented as a measured result.

What the bench must show, in order:

1. Closure: after each pulse the surface returns to its own null baseline
   within the declared band, or the run is refused by name.
2. Emissivity cancellation: the normalised cooling curve agrees between the
   coated half and the bare half of the same plate, while the raw reading
   moves by an order of magnitude.
3. Depth reading: phase ordering recovers the known defect-depth ordering.
4. One-step isolation: a surface film introduced mid-run is isolated on the
   next pulse, by name, and its repeat is recognised.

## 2. Specimens (known defects, declared before the first pulse)

All plates EN AW-1050A, 150 mm x 150 mm, half matte black coating
(emissivity about 0.95), half bare rolled aluminum. Each specimen carries its
own identifier and version under the X2 gate.

| ID | Plate | Known defect | Excitation | Pass criterion | Hold criterion |
|---|---|---|---|---|---|
| P2 | 2 mm | Flat-bottom hole, 1 mm remaining ligament, 10 mm diameter | 1.0 and 0.5 Hz | Phase contrast >= 5 degrees against sound area, closure L0_CLOSED | Phase contrast < 5 degrees or closure refused |
| P6 | 6 mm | Flat-bottom holes at 2, 3 and 4 mm depth | 0.2 and 0.1 Hz | Depth ordering recovered from phase ordering | Ordering inverted or signal under noise floor |
| P12 | 12 mm | Delamination insert at 6 mm depth | 0.05 and 0.02 Hz | Round-trip signal >= 1%, verdict L0_CLOSED | HELD_BELOW_NOISE_FLOOR at both frequencies |
| W | any plate | Sound witness area, no defect | any | Closure L0_CLOSED, no defect verdict | Any defect verdict on sound area |
| F | any plate | Surface film: 50 uL deionized water mist mid-run | any | ZOMBIE_CUT_PROPAGATION on the next pulse, basket entry named | Film admitted as L0_CLOSED |
| F2 | any plate | Same film signature repeated | any | Second occurrence carries repeated_basket_match = 1 | Repeat not recognised |

Machining note: flat-bottom holes are drilled from the rear face so the
viewing face stays intact; remaining ligament is measured and recorded per
hole. The delamination insert is a thin air-gap shim bonded at mid-thickness
or a machined pocket closed by a bonded cover plate; its construction is
recorded with the specimen identifier.

## 3. Tier 1 — small bench (phone-attached camera)

- Phone-attached thermal camera, USB-C, radiometric export if available
  (reference class: FLIR ONE Pro 160x120, or Seek Thermal CompactPRO
  320x240). Frame rate about 9 Hz is sufficient for 0.02–1.0 Hz modulation.
- Excitation: 100 W LED floodlight on a timer/relay, or optical flash for
  single pulses; distance and angle fixed and recorded.
- Rear-face ground truth: type-K foil thermocouples bonded at centre and
  +30 mm, 4-channel logger, reference uncertainty within +/- 0.5 K.
- Matte black spray coating for the coated half; masking tape; tripod or
  fixed stand; deionized water sprayer (50 uL mist); stopwatch/trigger log.

### Indicative shopping list, tier 1 (searched 31 December 2026, indicative)

| Item | Indicative price | Source seen |
|---|---|---|
| FLIR ONE Pro Android USB-C thermal camera | 309 EUR ex. VAT (370.80 EUR incl. approx. VAT); retail listings 399–451 EUR | flir.com; benel.eu; mbo-tech.eu |
| Seek Thermal CompactPRO (alternative, 320x240) | about 288–499 USD depending on listing | indomultimeter.net; testequity.com |
| 4-channel type-K data logger with 4 probes (PCE-T 394 class) | 161.90 EUR | pce-instruments.com |
| 100 W LED floodlight | about 20–54 EUR | wattlamp.com; silumen.com |
| EN AW-1050A plates 150x150 mm, 2/6/12 mm, cut to size | material about 3.25 USD/kg indicative; cut plates and machining quoted locally | spotmaterial.com (material); local metal supplier for cutting |
| Matte black spray, tape, tripod, sprayer, cables | small consumables, quoted locally | local retail |

Prices are indicative, seen on 31 December 2026, and move; they are recorded
so the bench can be costed, not as an offer. The camera is the only large
item; everything else is workshop material.

## 4. Tier 2 — partner bench (industrial)

- Industrial thermal camera, radiometric, NETD <= 50 mK, frame rate
  >= 25 Hz, raw frame export with timestamps.
- Calibrated excitation: modulated LED/laser array or flash system with
  synchronised trigger logged against frame index; irradiance recorded.
- The same specimens P2, P6, P12, W, F, F2, or partner-machined equivalents
  with declared geometry.
- Blackbody or calibrated reference for camera check before the run;
  thermocouple ground truth as in tier 1.
- Ambient temperature, humidity and viewing angle recorded per run.

## 5. Measurement steps, for whoever executes

1. Gate first: specimen identifier and version, target, intangibles,
   register, maturity M3 and approval are fixed before the first pulse.
   A run without identifier, version or approval is held before it starts.
2. Prepare the plate: half coated, half bare; thermocouples bonded on the
   rear face at centre and +30 mm; plate fixed, camera fixed, distance and
   angle written down.
3. Record the null baseline: at least 30 s of frames before excitation,
   ambient noted. This baseline belongs to this specimen and this run only.
4. Pulse train at the declared frequency for the specimen (table in
   section 2). Log the trigger against the frame index. Record the cooling
   tail until |T(t) - T(0)| <= 0.25 K.
5. Repeat for the second declared frequency. Then the film test: mist
   50 uL deionized water onto the viewing zone mid-run and continue the
   train; repeat the same film once more for the repeat-recognition test.
6. Do not repair anything in the data. A drifted, condensed or doubtful run
   is kept whole and named; the engine refuses by name where the contract
   fails. Nothing is deleted, nothing is overwritten.
7. Return the raw data (section 6). Nova passes it through the theme
   engine and issues the verdict per pulse and per specimen.

## 6. Raw data requested back

- Raw frames or radiometric temperature matrices with timestamps, untouched.
- Trigger log against frame index; excitation type, power, distance, angle.
- Thermocouple log (centre and +30 mm) with timestamps.
- Specimen sheet: identifier, version, plate thickness, defect geometry as
  machined, coating, ambient temperature and humidity per run.
- Camera model, lens, emissivity setting used, calibration check record.
- Any incident during the run, written plainly, in the order it happened.

Conversion discipline: raw camera counts become integer millikelvins only at
the ingestion adapter on Nova's side. Raw frames are stored alongside the
PulseLedger JSON output so any independent reviewer can re-run verification
and confirm zero post-hoc editing. The journal is append-only and
hash-chained; a rewritten journal is detectable.

## 7. Pass / hold, tied to the theme engine

The engine verdicts are the bench verdicts; no separate judgement is added.

- L0_CLOSED: post-pulse return inside the 250 mK closure band; anchor
  advances.
- REJECT_L0_CLOSURE: return outside the band; record enters the anomaly
  basket, anchor does not move.
- ZOMBIE_CUT_PROPAGATION: surface change isolated in one step; subsequent
  pulses continue, chain stays verifiable.
- HELD_BELOW_NOISE_FLOOR: round-trip signal under 1%; the named remedy is a
  lower modulation frequency, then re-run.
- repeated_basket_match = 1: the same refused signature seen again.

A specimen passes when its table criterion in section 2 is met at at least
one declared frequency with closure L0_CLOSED on sound pulses. A specimen is
held, by name, when its hold criterion occurs; a held specimen is reported
as held, with the frequency and the verdict, never averaged away.

## 8. Maturity and honesty boundary

M0/M1 contract and code are closed (39 conformance and 12 falsification
checks executed, all passed). M2 is the coupled 1D model. M3 is this bench:
ready to execute, no results claimed until raw data returns and the engine
verdict is issued on it. Thresholds declared here are the contract
thresholds; the bench is where they meet physical plates, and the outcome is
reported exactly as it stands, pass or hold.

Licensing of the X3/2 architecture, its operators and its modules is agreed
directly with Cristian Popescu, on request, separately from any bench
arrangement.

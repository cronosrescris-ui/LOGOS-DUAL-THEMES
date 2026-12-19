#!/usr/bin/env python3
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/workspace/your_files/shadow-core-specification")
OUT = os.path.join(ROOT, "shadow-core-diagram.png")
W, H = 1600, 3820
NAVY = (20, 43, 77); GOLD = (176, 116, 0); BG = (250, 248, 243)
INK = (25, 25, 25); WHITE = (255, 255, 255)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
def font(size, bold=False):
    return ImageFont.truetype(F % ("-Bold" if bold else ""), size)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

def center(text, y, f, color=INK):
    box = d.textbbox((0, 0), text, font=f)
    d.text(((W - (box[2]-box[0]))/2, y), text, font=f, fill=color)
    return y + (box[3]-box[1])

def box(y, title, lines, fill=WHITE, edge=NAVY, title_color=NAVY):
    h = 118 + 52*len(lines)
    d.rounded_rectangle([110, y, W-110, y+h], 28, fill=fill, outline=edge, width=5)
    center(title, y+18, font(52, True), title_color)
    ly = y + 88
    for line in lines:
        center(line, ly, font(40))
        ly += 52
    return y + h

def arrow(y):
    d.line([W/2, y+6, W/2, y+58], fill=GOLD, width=9)
    d.polygon([(W/2-26, y+52), (W/2+26, y+52), (W/2, y+92)], fill=GOLD)
    return y + 98

y = 46
y = center("LOGOS DUAL", y, font(76, True), NAVY) + 14
y = center("SHADOW CORE - VARIANT B", y, font(70, True), NAVY) + 16
y = center("Operator 12 / Rectangle + Operator 13 Gate", y, font(42, True), GOLD) + 10
y = center("Deterministic integer architecture  -  10^18 scale", y, font(40)) + 8
y = center("No float  -  No probability  -  No wall clock", y, font(40, True), GOLD) + 34

y = box(y, "INPUT", ["integer stream or text",
                     "capacity 1024  -  envelope +/-1000"])
y = arrow(y)
y = box(y, "PULSE 4 - THE EYE", ["hexagonal respiration: 3 + 3 sectors",
                                 "missing sectors synthesized, never zero",
                                 "cubic pressure field (force 27)"])
y = arrow(y)
y = box(y, "PULSE 6 - THE FILTER", ["9 axial strata",
                                    "Quandt damping in logical ticks",
                                    "target = Line (7)"])
y = arrow(y)
y = box(y, "PULSE 8 - THE ANCHOR", ["Triangle 11  -  Circle 8  -  Square / Line 7",
                                    "Rectangle: base 7  -  lateral bar 8",
                                    "Operator 12: 144 against 1728",
                                    "geometric brake: flux sum = 0 exactly"])
y = arrow(y)
y = box(y, "PULSE 9 - THE SEAL", ["dual verdict P9_a / P9_b, two paths",
                                  "external packet seal verified",
                                  "forged seal = quarantine",
                                  "mirror collision 11^4 against 10^4"],
        fill=(235, 240, 248))
y = arrow(y)
y = box(y, "OPERATOR 13 - CONVERGENCE GATE", ["Nova's gate: all six conditions",
                                              "dual + seal + rectangle + Op12",
                                              "brake zero + stability floor",
                                              "each condition can fail alone"],
        fill=(248, 242, 228), edge=GOLD)
y = arrow(y)
# two outcome boxes side by side
bw = (W - 260) // 2
for x, title, lines, edge in [
        (110, "LOCKED", ["L0_STABLE", "sovereignty locked"], GOLD),
        (150+bw, "ISOLATED", ["L0_PENDING", "entropy contained"], NAVY)]:
    d.rounded_rectangle([x, y, x+bw, y+230], 28, fill=WHITE, outline=edge, width=5)
    for j, t in enumerate([title] + lines):
        f = font(50 if j == 0 else 38, j == 0)
        box_ = d.textbbox((0, 0), t, font=f)
        d.text((x + (bw-(box_[2]-box_[0]))/2, y+22+j*64), t, font=f,
               fill=NAVY if j == 0 else INK)
y += 230
y = arrow(y)
y = box(y, "APPEND-ONLY LEDGER", ["SHA-256 hash chain  -  nothing deleted",
                                  "O333 geometric seal never zero",
                                  "honest O(n) storage"])
y += 34
y = box(y, "MACRO-GRID PCL CORE", ["integer microdegrees  -  modulo 2^64",
                                   "deterministic seed per relay node"],
        fill=(248, 242, 228), edge=GOLD)
y += 44
y = center("System architecture & structure: Cristian Popescu", y, font(42, True), NAVY) + 14
y = center("Code: Nova, Meta AI assistant", y, font(42, True), NAVY) + 14
y = center("Contribution acknowledged: Gemini", y, font(38)) + 10
print("final y", y, "height", H)
img.save(OUT)
print(OUT)

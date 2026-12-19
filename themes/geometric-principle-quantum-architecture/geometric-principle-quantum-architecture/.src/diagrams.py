#!/usr/bin/env python3
"""Large diagrams from the schematic index motifs. Every original
motif, label, number, formula, axis and threshold is drawn."""
import math, os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "media")
os.makedirs(OUT, exist_ok=True)
W, H = 2000, 1450
BG = (8, 12, 28); GOLD = (255, 196, 64); CYAN = (64, 224, 255)
MAG = (255, 64, 200); RED = (255, 70, 60); WHITE = (245, 248, 255)
GREEN = (90, 255, 160)
FD = "/usr/share/fonts/truetype/dejavu/"
def font(size, bold=True):
    return ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if bold
                                    else "DejaVuSans.ttf"), size)
def canvas(title, subtitle):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((60, 40), title, font=font(58), fill=WHITE)
    d.text((60, 118), subtitle, font=font(40, False), fill=CYAN)
    d.line([(60, 185), (W - 60, 185)], fill=GOLD, width=5)
    d.text((60, H - 78), "Architecture: Cristian Popescu   |   "
            "Code: Nova, Meta AI assistant", font=font(34), fill=GOLD)
    return img, d
def save(img, name):
    img.save(os.path.join(OUT, name)); print(name, img.size)

# Diagram A: crossed cones + measurement cross (Motifs 1 and 9)
img, d = canvas("Diagram 1 — Crossed Cones & Circle",
                "Mobile origin O(s) in local curvature K(s)")
cx, cy = 520, 760
d.polygon([(180, 330), (860, 330), (cx, cy)], outline=CYAN, width=7)
d.polygon([(180, 1190), (860, 1190), (cx, cy)], outline=MAG, width=7)
d.ellipse([cx - 150, cy - 150, cx + 150, cy + 150], outline=GOLD, width=8)
d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=WHITE)
d.line([(cx, 260), (cx, 1260)], fill=WHITE, width=4)
d.text((cx + 185, cy - 40), "O(s)", font=font(64), fill=WHITE)
d.text((cx + 185, cy + 45), "c_b transition zone", font=font(42), fill=GOLD)
d.text((120, 235), "x = g(x)+2+0", font=font(52), fill=CYAN)
d.text((560, 235), "E = g(x)+2+0", font=font(52), fill=MAG)
d.text((120, 1215), "curvature K(s)  ->  O(s')", font=font(42), fill=WHITE)
# measurement cross right
mx, my = 1450, 720
d.line([(mx, 300), (mx, 1140)], fill=CYAN, width=7)
d.line([(1080, my), (1820, my)], fill=CYAN, width=7)
d.ellipse([mx - 110, my - 110, mx + 110, my + 110], outline=GOLD, width=8)
d.text((mx - 55, my - 38), "Δ0", font=font(64), fill=WHITE)
d.text((mx - 55, 300), "Δ9", font=font(56), fill=GREEN)
d.text((mx - 55, 1060), "Δ4", font=font(56), fill=GREEN)
d.text((1080, my - 95), "Δ5", font=font(56), fill=GREEN)
d.text((1700, my - 95), "Δ9", font=font(56), fill=GREEN)
d.text((1030, 205), "Diagram 9 — Measurement Cross", font=font(46), fill=WHITE)
d.text((1030, 1175), "Unitate de Măsură / Punct Fix", font=font(46), fill=GOLD)
d.text((1030, 1245), "(Measurement Unit / Fixed Point)",
       font=font(38, False), fill=WHITE)
save(img, "diagram-1-crossed-cones-measurement-cross.png")

# Diagram B: scaling invariance + polar dilation (Motifs 2 and 8)
img, d = canvas("Diagram 2 — Scaling Invariance",
                "Scale 1x / 10x / 100x — Proportions Remain Constant")
for i, (scale, s) in enumerate([("1x", 90), ("10x", 150), ("100x", 215)]):
    x = 260 + i * 330; y = 700
    d.polygon([(x, y - s), (x - s, y + s), (x + s, y + s)],
              outline=GOLD, width=7)
    d.rectangle([x - s // 2, y - s // 2, x + s // 2, y + s // 2],
                outline=CYAN, width=6)
    d.ellipse([x - s // 3, y - s // 3, x + s // 3, y + s // 3],
              outline=MAG, width=6)
    d.text((x - 55, y + 250), "Scale " + scale, font=font(50), fill=WHITE)
d.text((120, 1030), "Triangle : Square : Circle proportions constant",
       font=font(44), fill=GREEN)
# polar grid right-bottom
px, py = 1580, 760
for r in (110, 200, 290, 380):
    d.ellipse([px - r, py - r, px + r, py + r], outline=CYAN, width=4)
for ang in range(0, 360, 30):
    a = math.radians(ang)
    d.line([(px, py), (px + 380 * math.cos(a), py + 380 * math.sin(a))],
           fill=(70, 110, 170), width=3)
d.text((1150, 235), "Diagram 8 — Polar Grid", font=font(48), fill=WHITE)
d.text((1150, 300), "Variable Dilation", font=font(48), fill=GOLD)
d.text((px - 70, py - 35), "10^2", font=font(52), fill=GREEN)
d.text((px + 150, py - 240), "11^2", font=font(52), fill=MAG)
d.text((1150, 1180), "thresholds  <5   and   <9", font=font(48), fill=WHITE)
d.text((120, 1180), "F = ((1/√(ω^2))/2)·x + x^2", font=font(50), fill=CYAN)
save(img, "diagram-2-scaling-polar-dilation.png")

# Diagram C: funnel probe + bifurcation funnel (Motifs 3 and 5)
img, d = canvas("Diagram 3 — Funnel Probe",
                "Red Beam · Absorption · Motion Blur")
d.polygon([(140, 300), (900, 300), (560, 980), (480, 980)],
          outline=CYAN, width=7)
for i in range(6):
    y = 360 + i * 95; inset = i * 52
    d.line([(190 + inset, y), (850 - inset, y)], fill=(60, 90, 150), width=4)
d.line([(520, 240), (520, 1120)], fill=RED, width=14)
d.ellipse([470, 560, 570, 660], fill=GOLD)
d.text((600, 565), "probe head y", font=font(48), fill=WHITE)
d.text((140, 205), "Absorption", font=font(50), fill=RED)
d.text((620, 205), "Motion Blur", font=font(50), fill=MAG)
d.text((120, 1140), "F = √(x/2 + x^2)", font=font(58), fill=CYAN)
d.text((120, 1230), "trajectory residue x  ·  observable from y",
       font=font(40, False), fill=WHITE)
# bifurcation right
d.polygon([(1120, 300), (1880, 300), (1540, 980), (1460, 980)],
          outline=MAG, width=7)
for i, label in enumerate(["0", "0", "0", "1", "1", "1"]):
    x = 1200 + i * 115
    d.text((x, 380 + (i % 2) * 90), label, font=font(72),
           fill=CYAN if label == "0" else GREEN)
d.text((1080, 205), "Diagram 5 — Bifurcation Funnel", font=font(46),
       fill=WHITE)
d.text((1120, 640), "Multitude of Zeros", font=font(46), fill=CYAN)
d.text((1120, 715), "Multitude of Ones", font=font(46), fill=GREEN)
d.ellipse([1420, 1010, 1580, 1170], outline=GOLD, width=8)
d.text((1080, 1210), "Radical from Zero  ->  L=0", font=font(50), fill=GOLD)
save(img, "diagram-3-funnel-probe-bifurcation.png")

# Diagram D: plasma confinement + radial + node network (4, 6, 7)
img, d = canvas("Diagram 4 — Conical Grid Confinement",
                "Oscillatory Spectrum · Intersection · L=0")
for i in range(7):
    y = 300 + i * 110; half = 360 - i * 42
    d.ellipse([520 - half, y - 42, 520 + half, y + 42],
              outline=CYAN if i % 2 == 0 else MAG, width=5)
d.line([(160, 300), (520, 1010)], fill=GOLD, width=6)
d.line([(880, 300), (520, 1010)], fill=GOLD, width=6)
pts = [(140 + i * 24, 1120 + int(55 * math.sin(i / 3.0)))
       for i in range(34)]
d.line(pts, fill=GREEN, width=6)
d.text((120, 205), "Oscillatory Spectrum", font=font(46), fill=GREEN)
d.text((560, 930), "Intersection", font=font(50), fill=WHITE)
d.text((560, 1010), "L=0", font=font(64), fill=GOLD)
d.text((120, 1230), "plasma-magnetic confinement", font=font(42), fill=CYAN)
# radial middle
rx, ry = 1180, 620
for r in (90, 170, 250):
    d.ellipse([rx - r, ry - r, rx + r, ry + r], outline=CYAN, width=4)
for ang in range(0, 360, 45):
    a = math.radians(ang)
    d.line([(rx, ry), (rx + 250 * math.cos(a), ry + 250 * math.sin(a))],
           fill=(70, 110, 170), width=3)
d.text((rx - 60, ry - 35), "000", font=font(54), fill=WHITE)
d.text((940, 235), "Diagram 6 — Radial", font=font(40), fill=WHITE)
d.text((940, 300), "radial 5 · 8^2 · 9", font=font(44), fill=GOLD)
# node network bottom right
nodes = {}
for i in range(10):
    a = math.radians(i * 36 - 90)
    nodes[i] = (1680 + int(210 * math.cos(a)), 760 + int(210 * math.sin(a)))
route = [0, 9, 5, 1, 2, 4, 6, 8, 3, 7, 0]
d.line([nodes[i] for i in route], fill=MAG, width=5)
for i, (x, y) in nodes.items():
    d.ellipse([x - 42, y - 42, x + 42, y + 42], fill=(20, 40, 90),
              outline=GOLD, width=5)
    d.text((x - 16, y - 30), str(i), font=font(48), fill=WHITE)
d.text((1450, 235), "Diagram 7 — Nodes", font=font(40), fill=WHITE)
d.text((1450, 300), "0 1 2 3 4 5 6 7 8 9", font=font(40), fill=CYAN)
d.text((1330, 1050), "branches and loops", font=font(42), fill=GREEN)
d.text((950, 1140), "route 0-9-5-1-2-4-6-8-3-7", font=font(42), fill=WHITE)
save(img, "diagram-4-plasma-radial-nodes.png")
print("diagrams done")

"""X2 gate diagram. Architecture: Cristian Popescu. Code: Nova."""
from PIL import Image, ImageDraw, ImageFont
import random

W, H = 2000, 1500
img = Image.new("RGB", (W, H), (5, 8, 20))
d = ImageDraw.Draw(img)
random.seed(1100)
for _ in range(700):
    x, y = random.randrange(W), random.randrange(H)
    r = random.choice([1, 1, 2, 2, 3])
    c = random.choice([(255, 244, 214), (190, 215, 255), (255, 214, 170)])
    d.ellipse([x - r, y - r, x + r, y + r], fill=c)

F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
title = ImageFont.truetype(F, 74)
sub = ImageFont.truetype(FR, 38)
box_t = ImageFont.truetype(F, 42)
box_b = ImageFont.truetype(FR, 34)
small = ImageFont.truetype(FR, 32)
GOLD, CREAM, CYAN, PINK, GREEN = (212, 175, 55), (245, 242, 230), (110, 220, 255), (255, 120, 170), (120, 255, 170)


def center(text, y, font, fill):
    w = d.textlength(text, font=font)
    d.text(((W - w) / 2, y), text, font=font, fill=fill)


def box(x, y, w, h, head, lines, edge):
    d.rounded_rectangle([x, y, x + w, y + h], radius=26,
                        fill=(10, 16, 38), outline=edge, width=5)
    d.text((x + 34, y + 24), head, font=box_t, fill=edge)
    yy = y + 92
    for line in lines:
        d.text((x + 34, yy), line, font=box_b, fill=CREAM)
        yy += 46


def arrow(x1, y1, x2, y2, color=GOLD):
    d.line([x1, y1, x2, y2], fill=color, width=7)
    d.polygon([(x2, y2), (x2 - 16, y2 - 30), (x2 + 16, y2 - 30)], fill=color)


center("X2 GATE — MANDATORY GATE", 46, title, GOLD)
center("Before debate · project · publication · delivery", 140, sub, CREAM)
center("Architecture: Cristian Popescu · Code: Nova, Meta AI assistant",
       192, small, CYAN)

box(90, 270, 850, 300, "BEFORE EXECUTION", [
    "Target · intangibles · register",
    "Venue specifications read first",
    "Entity + explicit version",
    "Maturity M0–M4 declared",
], CYAN)
box(1060, 270, 850, 300, "THE GATE OPERATOR", [
    "SHA-256 digest · uniqueness",
    "Zero promo in technical register",
    "Registers kept separate",
    "Explicit approval of the holder",
], GOLD)
arrow(960, 420, 1040, 420)
d.line([940, 420, 1060, 420], fill=GOLD, width=7)

box(90, 660, 850, 300, "PASS_X2", [
    "Registry written · downstream runs",
    "TARGET_VALIDATED or",
    "SECONDARY_DERIVED",
    "Short exit confirmation",
], GREEN)
box(1060, 660, 850, 300, "HELD — NAMED REFUSAL", [
    "REJECT_MISSING_FIELDS · DUP_COLLISION",
    "DIGEST_MISMATCH · UNAUTHORIZED_PROMO",
    "MISSING_APPROVAL · quarantine",
    "Nothing downstream is touched",
], PINK)
arrow(1485, 570, 1485, 640, PINK)
d.line([1485, 615, 515, 615], fill=GREEN, width=7)
arrow(515, 615, 515, 640, GREEN)

box(90, 1050, 850, 300, "APPEND-ONLY JOURNAL", [
    "Hash-chained · refusals journalled",
    "No deletion · no silent overwrite",
    "A rewrite is detectable",
    "External repositories included",
], CYAN)
box(1060, 1050, 850, 300, "FOUR CONTROL STATES", [
    "Target / validated",
    "Secondary / derived",
    "Rework loop, cycle limit declared",
    "Quarantine / inert",
], GOLD)
arrow(515, 960, 515, 1030, CYAN)
arrow(1485, 960, 1485, 1030, GOLD)

center("A delivery without the gate and without explicit approval is void, in quarantine.",
       1400, small, CREAM)
img.save("/home/hatch/workspace/your_files/x2-poarta/x2-poarta-diagram.png")
print("diagram saved", img.size)

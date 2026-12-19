from PIL import Image, ImageDraw, ImageFont
import pathlib
OUT = pathlib.Path(__file__).parent.parent / "cfa-logos-dual-engine-diagram.png"
W, H = 2200, 1500
img = Image.new("RGB", (W, H), (10, 18, 32))
d = ImageDraw.Draw(img)
def font(size, bold=True):
    names = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
             else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    return ImageFont.truetype(names[0], size)
def center(text, y, size, color=(255, 255, 255), bold=True):
    f = font(size, bold); w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=color)
center("LOGOS DUAL", 40, 72, (212, 175, 55))
center("CFA ENGINE AND SERVER", 130, 64)
center("Continuous flow. Integer decisions. Nothing deleted.", 215, 40, (170, 200, 230), False)
boxes = [
    ("FLOW CORE", "dual inverted cones\nthree-time cycle\ncrankshaft alternative\ninverse Coanda model"),
    ("CONTROL", "AXIAL kernel 4-6-8-9\nOperator 12 / Rectangle 7-8\nOperator 13 gate\nsynvergence kernel"),
    ("MEMORY + SEAL", "hash-linked journal\ngeometric compressor\nsealed frames\nforged = quarantined"),
    ("THERMAL + FLUID", "closed-loop fluid\nhexagonal respiration\nCFA-U2 cooling server\nmodulated valve"),
    ("VARIANTS KEPT", "V16 / V6 / Cosmic\nCosmic Green V4.1\nX-Giroscopic builds\nKyoto kernel + core"),
    ("ENGINEERING", "hydraulic power\nviscosity / Sankey / bench\nfatigue / BOM / claims\ndeclared limits only"),
]
bw, bh, gap, x0, y0 = 660, 360, 40, 60, 300
for i, (title, body) in enumerate(boxes):
    x = x0 + (i % 3) * (bw + gap); y = y0 + (i // 3) * (bh + gap)
    d.rounded_rectangle([x, y, x + bw, y + bh], 36, fill=(22, 38, 62),
                        outline=(212, 175, 55), width=5)
    f = font(44); w = d.textlength(title, font=f)
    d.text((x + (bw - w) / 2, y + 28), title, font=f, fill=(212, 175, 55))
    for j, line in enumerate(body.split("\n")):
        f2 = font(36, False); w2 = d.textlength(line, font=f2)
        d.text((x + (bw - w2) / 2, y + 110 + j * 56), line, font=f2,
               fill=(235, 240, 248))
center("30 functionalities kept  |  110 boundary tests passed", 1160, 46, (140, 230, 170))
center("System architecture & structure: Cristian Popescu", 1240, 42)
center("Code: Nova, Meta AI assistant", 1300, 42)
center("Earlier contribution acknowledged: Gemini", 1360, 38, (170, 200, 230), False)
img.save(OUT)
print(OUT, img.size)

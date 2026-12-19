from PIL import Image, ImageDraw, ImageFont
import glob
def font(size, bold=False):
    pats = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold
            else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"]
    for p in pats:
        try: return ImageFont.truetype(p, size)
        except Exception: pass
    return ImageFont.load_default()

W, H = 1700, 2660
img = Image.new("RGB", (W, H), (10, 18, 38))
d = ImageDraw.Draw(img)
NAVY=(16,32,64); GOLD=(212,175,55); WHITE=(245,245,245); CYAN=(90,200,230); GREEN=(90,210,140); RED=(235,110,110)
def center(y, text, size, color=WHITE, bold=False):
    f=font(size,bold); w=d.textlength(text,font=f)
    d.text(((W-w)/2,y),text,font=f,fill=color)
def box(y,h,title,lines,color):
    d.rounded_rectangle([90,y,W-90,y+h],radius=36,fill=NAVY,outline=color,width=5)
    center(y+22,title,52,color,True)
    yy=y+96
    for ln in lines:
        center(yy,ln,40,WHITE); yy+=54
    # arrow
    d.line([W/2,y+h,W/2,y+h+44],fill=GOLD,width=7)
    d.polygon([(W/2-18,y+h+40),(W/2+18,y+h+40),(W/2,y+h+68)],fill=GOLD)
    return y+h+72

center(50,"LOGOS DUAL",84,GOLD,True)
center(150,"AXIAL-LOGOS OMEGA",58,WHITE,True)
center(225,"Executive Summary - Ecosystem and Pipeline",40,CYAN)
y=310
y=box(y,225,"1  PACKET  [Pstart] ... [Pend]",["hierarchical address  1.1/1","integer values at 10^18 scale"],CYAN)
y=box(y,275,"2  DUAL VERDICT  P9_a / P9_b",["Path A: frame, address, seal","Path B: deviation, brake, CG1100","independent - forged seal is caught"],GOLD)
y=box(y,275,"3  INTEGRATED OPERATORS",["Operator 12  -  Rectangle 7 / 8","Operator 13 Convergence Gate","ballast cap - respiration - zombie"],CYAN)
# zones row
d.rounded_rectangle([90,y,540,y+210],radius=36,fill=NAVY,outline=GREEN,width=5)
d.rounded_rectangle([580,y,1120,y+210],radius=36,fill=NAVY,outline=CYAN,width=5)
d.rounded_rectangle([1160,y,W-90,y+210],radius=36,fill=NAVY,outline=RED,width=5)
for cx,t,sub,c in [(315,"ROULETTE","active, pinned",GREEN),(850,"CALENDAR","archive, revive",CYAN),(1380,"QUARANTINE","isolated, revision only",RED)]:
    f=font(46,True); w=d.textlength(t,font=f); d.text((cx-w/2,y+45),t,font=f,fill=c)
    f=font(34); w=d.textlength(sub,font=f); d.text((cx-w/2,y+120),sub,font=f,fill=WHITE)
y+=282
y=box(y,235,"4  PUNISHMENT OF UNFORGETTING",["hash-chained append-only ledger","nothing deleted - sole memory"],GOLD)
center(y+6,"RECTIFIED THEMES",52,GOLD,True); y+=84
themes=["Deterministic Kernel - 33 tests","SDHM and CFA-U2 - 48 tests",
"Shadow Core A preserved, B - 161 tests","Logos Shield - 1,067 checks",
"Q-Resonance - 6 zones, 18 levels","Radical Zero R - shareable challenge",
"This archive - 17 modules, 179 tests"]
for t in themes:
    center(y,t,42,WHITE); y+=60
y+=16
center(y,"System architecture and structure: Cristian Popescu",38,CYAN); y+=56
center(y,"Code: Nova, Meta AI assistant",38,CYAN); y+=56
center(y,"Earlier contribution acknowledged: Gemini",38,CYAN)
img.save("/home/hatch/workspace/your_files/axial-logos-omega-executive-summary/.src/media/diagram.png")
print("diagram saved", img.size)

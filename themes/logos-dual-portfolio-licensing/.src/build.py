#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont
import os
BASE=os.path.expanduser("~/workspace/your_files/logos-dual-portfolio-licensing")
MEDIA=os.path.join(BASE,".src/media"); os.makedirs(MEDIA,exist_ok=True)
def font(sz,bold=False):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p,sz)
W,H=1600,1150
img=Image.new("RGB",(W,H),(10,18,32)); d=ImageDraw.Draw(img)
d.text((W//2,55),"LOGOS DUAL — ECOSYSTEM",font=font(52,True),fill=(255,255,255),anchor="mm")
d.text((W//2,115),"Deterministic architecture  •  Integer only  •  Fixed rule",font=font(30),fill=(160,200,255),anchor="mm")
boxes=[("DETERMINISTIC","KERNEL","33 boundary tests"),("SDHM &\nCFA-U2","Memory + thermal","48 tests"),
("SHADOW CORE","Variants A / B","161 tests (B)"),("LOGOS SHIELD","Impact / ballast","1,067 checks"),
("Q-RESONANCE","Simulator","6 zones x 18 levels"),("RADICAL ZERO R","Deterministic game","Shareable challenge")]
cols=[(30,90,160),(20,120,110),(110,60,160),(170,90,20),(20,140,70),(160,40,80)]
for i,(t,s,n) in enumerate(boxes):
    x=70+(i%3)*500; y=180+(i//3)*360
    d.rounded_rectangle([x,y,x+440,y+300],radius=28,fill=cols[i],outline=(255,255,255),width=4)
    ty=y+75
    for line in t.split("\n"):
        d.text((x+220,ty),line,font=font(40,True),fill=(255,255,255),anchor="mm"); ty+=50
    d.text((x+220,y+195),s,font=font(30),fill=(255,240,200),anchor="mm")
    d.text((x+220,y+245),n,font=font(30,True),fill=(255,255,255),anchor="mm")
d.text((W//2,1030),"System architecture & structure: Cristian Popescu",font=font(32,True),fill=(255,255,255),anchor="mm")
d.text((W//2,1085),"Code: Nova, Meta AI assistant",font=font(30),fill=(180,210,255),anchor="mm")
img.save(os.path.join(MEDIA,"diagram.png"))
print("diagram ok")

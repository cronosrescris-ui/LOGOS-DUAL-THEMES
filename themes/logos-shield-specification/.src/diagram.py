from PIL import Image, ImageDraw, ImageFont
import os
W,H=1600,3200
img=Image.new("RGB",(W,H),(10,18,32)); d=ImageDraw.Draw(img)
def font(s,bold=False):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p,s)
def center(y,text,size,color=(255,255,255),bold=False):
    f=font(size,bold); w=d.textlength(text,font=f); d.text(((W-w)/2,y),text,font=f,fill=color)
def box(y,title,lines,color):
    d.rounded_rectangle([110,y,W-110,y+210],radius=28,fill=(18,34,58),outline=color,width=6)
    center(y+18,title,52,color,True)
    for i,l in enumerate(lines): center(y+92+i*52,l,42)
def arrow(y):
    d.line([W/2,y,W/2,y+56],fill=(255,209,102),width=8)
    d.polygon([(W/2-20,y+52),(W/2+20,y+52),(W/2,y+86)],fill=(255,209,102))
center(40,"LOGOS SHIELD",76,(255,209,102),True)
center(130,"Impact Converter - not a firewall",46)
center(195,"Deterministic - integer only - no wall clock",40,(170,200,230))
y=275
steps=[
("EXTERNAL FRAME","[Pstart] payload | coherence | seal [Pend]","markers + envelope enforced",(120,200,255)),
("AUTHENTICATED BOUNDARY","identity signature + time window","unsigned packet dies at the door",(255,209,102)),
("X2 GUIDANCE GATE","target - intangibles - register","held zones untouched, exit confirmed",(140,255,190)),
("PULSE 4 - INGEST","Square O7 fixes the impact point","identical repeats coalesced",(255,209,102)),
("PULSE 6 - DISPERSE","Triangle O11 disperses laterally","pressure spread, not queued",(140,255,190)),
("PULSE 8 - ANCHOR","Circle O8 integrates the rhythm","O33 mirrors the impact",(255,170,220)),
("PULSE 9 - SEAL","O333 dual verdict: Path A = Path B","forged seal -> quarantine",(255,150,150)),
("BALLAST + LEDGER","capped ballast, halving gains, zero at cap","append-only hash chain, nothing deleted",(200,180,255)),
("EXECUTION GATE","verdict separated from execution keys","signed verdict executes once",(120,200,255)),
]
for i,(title,l1,l2,c) in enumerate(steps):
    box(y,title,[l1,l2],c); y+=210
    if i<len(steps)-1: arrow(y); y+=86
center(y+30,"Sovereignty Lock computed from state",44,(255,209,102),True)
center(y+95,"System architecture & structure: Cristian Popescu",40)
center(y+150,"Code: Nova, Meta AI assistant",40)
center(y+205,"Earlier contribution acknowledged: Gemini",40)
out=os.path.join(os.path.dirname(__file__),"media","logos-shield-diagram.png")
img.save(out); print(out,img.size)

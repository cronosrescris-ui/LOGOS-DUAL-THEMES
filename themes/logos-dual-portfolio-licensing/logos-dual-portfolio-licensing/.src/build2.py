#!/usr/bin/env python3
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
BASE=os.path.expanduser("~/workspace/your_files/logos-dual-portfolio-licensing")
doc=Document()
doc.core_properties.title="Logos Dual — Architecture Portfolio & B2B Licensing"
doc.core_properties.author="Cristian Popescu"
for s in doc.sections:
    s.top_margin=Inches(0.7); s.bottom_margin=Inches(0.7); s.left_margin=Inches(0.85); s.right_margin=Inches(0.85)
    f=s.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=f.add_run(); fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); r._r.addnext(fld)
st=doc.styles['Normal']; st.font.name='Calibri'; st.font.size=Pt(13.5)
st.paragraph_format.space_after=Pt(8); st.paragraph_format.line_spacing=1.25
for n,sz in [('Heading 1',22),('Heading 2',17),('Heading 3',15)]:
    h=doc.styles[n]; h.font.name='Calibri'; h.font.size=Pt(sz); h.font.color.rgb=RGBColor(0x0A,0x2A,0x5A)
    h.paragraph_format.space_before=Pt(18); h.paragraph_format.space_after=Pt(8)
def p(text="",bold=False,size=13.5,align=None,italic=False):
    par=doc.add_paragraph(); r=par.add_run(text); r.bold=bold; r.italic=italic; r.font.size=Pt(size)
    if align: par.alignment=align
    return par
def bullets(items):
    for it in items:
        par=doc.add_paragraph(style='List Bullet'); r=par.add_run(it); r.font.size=Pt(13.5)
ATTR=["System architecture & structure: Cristian Popescu",
"Code: Nova, Meta AI assistant (principal code partner; audit, verification, rectification)"]
LIC=("Licence. © Cristian Popescu. This document is shared under CC BY-NC 4.0 "
"for non-commercial sharing of the document itself. The Logos Dual architecture "
"is not covered by that licence: commercial use of the architecture requires a "
"separate commercial licence from Cristian Popescu. Licensing inquiries are welcome.")
def attribution():
    for a in ATTR: p(a,bold=True,size=14)
def licence(): p(LIC,size=13.5)
# COVER
p("LOGOS DUAL",bold=True,size=36,align=WD_ALIGN_PARAGRAPH.CENTER)
p("Architecture Portfolio & B2B Licensing",bold=True,size=22,align=WD_ALIGN_PARAGRAPH.CENTER)
p("Cristian Popescu",bold=True,size=20,align=WD_ALIGN_PARAGRAPH.CENTER)
p("Independent System Architect",size=17,align=WD_ALIGN_PARAGRAPH.CENTER)
p("Architecture first. Code after.",italic=True,size=15,align=WD_ALIGN_PARAGRAPH.CENTER)
attribution(); licence()
doc.add_page_break()
doc.add_heading("Ecosystem at a Glance",level=1)
doc.add_picture(os.path.join(BASE,".src/media/diagram.png"),width=Inches(6.6))
doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
p("Figure 1. The rectified Logos Dual themes and public demonstrators.",italic=True,size=12,align=WD_ALIGN_PARAGRAPH.CENTER)

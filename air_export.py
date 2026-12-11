"""Academic recreation of the IATA column layout; not an official form."""
from io import BytesIO
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path
from math import ceil

SOURCE='https://www.iata.org/en/programs/cargo/dangerous-goods/shippers-declaration/'
RED=RGBColor.from_string('CB2229')
# The stripe is a small pre-generated PNG packaged with this application.
STRIPE=Path(__file__).parent/'templates'/'red_stripe.png'

def pformat(p, text, size=9, bold=False, red=False):
    p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(0)
    p.paragraph_format.line_spacing=1.0
    r=p.add_run(str(text));r.bold=bold;r.font.name='Arial';r.font.size=Pt(size)
    if red:r.font.color.rgb=RED
    return p

def cell(c,label,value='',size=9):
    c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP
    p=c.paragraphs[0];p.clear();pformat(p,label,8,True)
    if value:pformat(c.add_paragraph(),value,size)

def table(parent,widths,n):
    t=parent.add_table(rows=n,cols=len(widths))
    t.style='Table Grid';t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,w in enumerate(widths):
        t.columns[i].width=Inches(w)
        for r in t.rows:r.cells[i].width=Inches(w)
    for r in t.rows:
        trPr=r._tr.get_or_add_trPr();trPr.append(OxmlElement('w:cantSplit'))
    return t

def minheight(row,h):row.height=Inches(h);row.height_rule=WD_ROW_HEIGHT_RULE.AT_LEAST

def compact(p):
    p.paragraph_format.space_after=Pt(0);p.paragraph_format.space_before=Pt(0);p.paragraph_format.line_spacing=Pt(1)
    if not p.runs:p.add_run(' ')
    for r in p.runs:r.font.size=Pt(1)

def stripe(cell_):
    tcPr=cell_._tc.get_or_add_tcPr();mar=OxmlElement('w:tcMar')
    for side in ('left','right','top','bottom'):
        edge=OxmlElement('w:'+side);edge.set(qn('w:w'),'0');edge.set(qn('w:type'),'dxa');mar.append(edge)
    tcPr.append(mar)
    p=cell_.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(0)
    p.add_run().add_picture(str(STRIPE),width=Inches(.18),height=Inches(8.45))

def generate(record):
    d=record['data'];doc=Document();sec=doc.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11);sec.top_margin=Inches(.35);sec.bottom_margin=Inches(.35);sec.left_margin=Inches(.28);sec.right_margin=Inches(.28)
    normal=doc.styles['Normal'];normal.font.name='Arial';normal.font.size=Pt(9);normal.paragraph_format.space_after=Pt(2)
    items=d['items'];chunks=[items[i:i+3] for i in range(0,len(items),3)] or [[]]
    for page,chunk in enumerate(chunks,1):
        if page>1:doc.add_page_break()
        outer=table(doc,[.23,7.35,.23],1);outer.style='Normal Table'
        a,b,c=outer.rows[0].cells;stripe(a);stripe(c)
        p=b.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER;pformat(p,'SHIPPER’S DECLARATION FOR DANGEROUS GOODS',13,True)
        p=b.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;pformat(p,'ACADEMIC DRAFT · NOT FOR TRANSPORT · UNSIGNED',9,True,True)
        top=table(b,[3.55,3.55],2)
        cell(top.cell(0,0),'Shipper',d['shipper']);cell(top.cell(0,1),'Air Waybill No.',d['awb']+'\nPage '+str(page)+' of '+str(len(chunks))+' Pages\nShipper’s Reference No.: '+(d.get('shipper_ref') or ''))
        cell(top.cell(1,0),'Consignee',d['consignee']);cell(top.cell(1,1),'DOCUMENT STATUS','Academic demonstration only. No certification, acceptance or signature.');minheight(top.rows[0],.80);minheight(top.rows[1],.73)
        compact(b.paragraphs[-1]);transport=table(b,[3.55,3.55],2)
        cell(transport.cell(0,0),'TRANSPORT DETAILS','Aircraft limitation: '+('CARGO AIRCRAFT ONLY' if d['aircraft']=='CAO' else 'PASSENGER AND CARGO AIRCRAFT'))
        cell(transport.cell(0,1),'WARNING','Not valid for carriage. Professional review required.')
        cell(transport.cell(1,0),'Airport of Departure / Destination',d['origin']+' / '+d['destination']);cell(transport.cell(1,1),'Shipment type','NON-RADIOACTIVE (demo scope)')
        compact(b.paragraphs[-1]);pformat(b.add_paragraph(),'NATURE AND QUANTITY OF DANGEROUS GOODS',10,True)
        widths=[.61,1.65,.88,.68,1.52,.66,1.10];t=table(b,widths,4)
        headers=['UN or ID No.','Proper Shipping Name','Class or Division (subsidiary hazard)','Packing Group','Quantity and Type of Packing','Packing Inst.','Authorization']
        for i,h in enumerate(headers):cell(t.cell(0,i),h)
        for row_no,row in enumerate(t.rows[1:]):
            minheight(row,1.0)
            if row_no>=len(chunk):continue
            x=chunk[row_no];name=x['name']+(' ('+x['technical_name']+')' if x.get('technical_name') else '')
            values=[x['un'],name,x['hazard']+(' ('+x['subsidiary']+')' if x['subsidiary'] else ''),'' if x['group']=='N/A' else x['group'],f"{x['packages']} x {x['packaging']} x {x['quantity']} {x['unit']}",x['instruction'],x['authorization']]
            for i,v in enumerate(values):pformat(row.cells[i].paragraphs[0],v,8)
        compact(b.paragraphs[-1]);bottom=table(b,[3.55,3.55],2)
        cell(bottom.cell(0,0).merge(bottom.cell(0,1)),'Additional Handling Information',d.get('notes',''));minheight(bottom.rows[0],.65)
        cell(bottom.cell(1,0),'DRAFT DECLARATION','Prepared by: '+d['prepared_by']+'\nDGD-FLOW academic recreation. No declaration of compliance is made.')
        cell(bottom.cell(1,1),'Name of Signatory / Date / Signature','Pending professional review.\n\nSignature: ____________________');minheight(bottom.rows[1],.8)
        compact(b.paragraphs[-1])
        p=b.add_paragraph();pformat(p,'DGD-FLOW · DGD-'+str(record['id']).zfill(4)+' · Column layout reference: IATA · Educational recreation, not official.',7,False,True)
    buf=BytesIO();doc.save(buf);return buf.getvalue()

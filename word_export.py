from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
import io
TEMPLATE=Path(__file__).parent/'templates'/'multimodal.docx'
def generate(record):
 d=record['data'];doc=Document(TEMPLATE);vals=dict(d);vals['shipper_company']=d['shipper'].split('\n')[0];vals['notes']='ACADEMIC DRAFT - NOT FOR TRANSPORT. '+d.get('notes',''); lines=[]
 for x in d['items']:
  desc=' '.join(z for z in [x['un'],x['name'],('('+x['technical_name']+')') if x.get('technical_name') else '',x['hazard'],('('+x['subsidiary']+')') if x.get('subsidiary') else '',x['group'] if x['group']!='N/A' else '', 'MARINE POLLUTANT' if x.get('marine_pollutant')=='yes' else ''] if z)
  lines.append([x.get('marks') or '—',f"{x['packages']} x {x['packaging']}\n{desc}",x.get('gross_mass') or '—',x.get('net_mass') or '—',x.get('cube') or '—'])
 table=doc.tables[0].cell(10,0).tables[0]
 for i,line in enumerate(lines):
  row=table.rows[0] if i==0 else table.add_row()
  for j,value in enumerate(line):
   row.cells[j].text=value
   for p in row.cells[j].paragraphs:
    p.paragraph_format.space_after=Pt(5);p.paragraph_format.space_before=Pt(0)
    for r in p.runs:r.font.size=Pt(8)
 # For one-page sample only: lengths constrained by validation; no silent truncation.
 seen=set()
 for table in doc.tables:
  for row in table.rows:
   for cell in row.cells:
    if cell._tc in seen:continue
    seen.add(cell._tc)
    for p in cell.paragraphs:
     text=p.text
     if '{{' in text:
      for k,v in vals.items():
       if isinstance(v,str):text=text.replace('{{'+k+'}}',v)
      import re
      text=re.sub(r'\{\{\w+\}\}','',text);p.text=text
      for r in p.runs:r.font.size=Pt(8)
 buf=io.BytesIO();doc.save(buf);return buf.getvalue()

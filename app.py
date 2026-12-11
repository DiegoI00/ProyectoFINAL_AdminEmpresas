"""DGD-FLOW: local academic MVP; not a regulatory validation service."""
import argparse, io, json, os, re, sqlite3, math
from contextlib import contextmanager, closing
from http.cookies import SimpleCookie
from auth import Auth, AuthError
from copilot import chat as copilot_chat
from rules import CATALOG, VERSION, NOTICE, demo_rules
from pdf_export import word_bytes as generate_word, generate as generate_pdf
from datetime import datetime, timezone
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
BASE = Path(__file__).resolve().parent
FIELDS = {'shipper':'Expedidor','consignee':'Destinatario','awb':'AWB','origin':'Aeropuerto de salida','destination':'Aeropuerto de destino','aircraft':'Tipo de aeronave','prepared_by':'Preparado por'}
ITEMS = {'un':'UN/ID','name':'Nombre de expedición','hazard':'Clase/división','packages':'Número de bultos','packaging':'Tipo de embalaje','quantity':'Cantidad por bulto','unit':'Unidad','instruction':'Instrucción de embalaje'}
WARNING = NOTICE
EXTRA=['mode','shipper_ref','forwarder_ref','vessel','final_destination','container','seal','container_type','tare','gross_total','place_date']
ITEM_EXTRA=['battery_condition','test_summary','technical_ref','technical_name','marine_pollutant','marks','gross_mass','net_mass','cube']
DEMO = {'shipper':'Exportadora Demo MX\nDirección ficticia, Ciudad de México','consignee':'Importadora Demo US\nDirección ficticia, Estados Unidos','awb':'999-00000000','origin':'MEX','destination':'MIA','aircraft':'CAO','prepared_by':'Operador demo','notes':'Datos ficticios para exposición. No utilizar para transporte.','items':[{'un':'UN 0000','name':'DEMO MATERIAL (FICTITIOUS)','hazard':'3','subsidiary':'','group':'II','packages':'2','packaging':'Demo packaging','quantity':'1.5','unit':'kg','instruction':'000','authorization':''}]}
def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def clean(payload):
    if not isinstance(payload,dict): raise ValueError('Se esperaba un objeto JSON')
    def txt(x): return str(x if x is not None else '').strip()[:500]
    out={k:txt(payload.get(k,'')) for k in [*FIELDS,'notes',*EXTRA]}
    out['mode']=out['mode'] or 'air'
    raw=payload.get('items',[])
    if not isinstance(raw,list) or len(raw)>20 or any(not isinstance(i,dict) for i in raw): raise ValueError('Se admiten hasta 20 líneas de mercancía')
    out['items']=[{k:txt(i.get(k,'')) for k in [*ITEMS,'subsidiary','group','authorization',*ITEM_EXTRA]} for i in raw]
    return out
class Validator:
    def validate(self, data):
        errors=[]
        def add(field,message): errors.append({'field':field,'message':message})
        mode=data.get('mode','air')
        if mode not in ('air','sea'):add('mode','Modalidad inválida.')
        for k,v in FIELDS.items():
            if mode=='sea' and k=='aircraft':continue
            if not data.get(k): add(k,f'{({"awb":"Documento de transporte","origin":"Puerto de carga","destination":"Puerto de descarga"}.get(k,v) if mode=="sea" else v)}: campo obligatorio.')
        if mode=='air' and data.get('awb') and not re.fullmatch(r'\d{3}-\d{8}',data['awb']): add('awb','AWB: use el formato 000-00000000.')
        for k in ('origin','destination'):
            if mode=='air' and data.get(k) and not re.fullmatch('[A-Z]{3}',data[k]): add(k,f'{FIELDS[k]}: use tres letras mayúsculas.')
        if data.get('origin') and data['origin']==data.get('destination'): add('destination','Salida y destino deben ser diferentes en esta demo.')
        if mode=='air' and data.get('aircraft') and data['aircraft'] not in ('PAX','CAO'): add('aircraft','Seleccione un tipo de aeronave.')
        if not data.get('items'): add('items','Agregue al menos una línea de mercancía.')
        for n,item in enumerate(data.get('items',[])):
            def err(k,m): add(f'items.{n}.{k}',f'Línea {n+1}: {m}')
            for k,v in ITEMS.items():
                if mode=='sea' and k in ('instruction','unit','quantity'):continue
                if not item.get(k): err(k,f'{v} obligatorio.')
            if item.get('un') and not re.fullmatch(r'(UN|ID) \d{4}',item['un']): err('un','UN/ID debe tener cuatro dígitos (ej. UN 0000).')
            for k in ('hazard','subsidiary'):
                if item.get(k) and not re.fullmatch(r'[1-9](\.\d)?',item[k]): err(k,'Formato de clase/división inválido.')
            if item.get('group') not in ('','I','II','III','N/A'): err('group','Grupo de embalaje inválido.')
            if item.get('packages') and not re.fullmatch(r'[1-9]\d{0,5}',item['packages']): err('packages','El número de bultos debe ser entero positivo.')
            if item.get('quantity'):
                try:
                    q=float(item['quantity'])
                    if not math.isfinite(q) or q<=0: raise ValueError('Cantidad inválida')
                except ValueError: err('quantity','La cantidad debe ser numérica y positiva.')
            if item.get('unit') and item['unit'] not in ('kg','L','kg G'): err('unit','Seleccione una unidad disponible.')
            if mode=='sea':
                for k in ('gross_mass','net_mass','cube'):
                    val=item.get(k,'')
                    if k=='cube' and not val:continue
                    try:
                        num=float(val)
                        if not math.isfinite(num) or num<=0:raise ValueError()
                    except ValueError:err(k,'Capture un valor numérico positivo.')
                try:
                    if float(item['gross_mass'])<float(item['net_mass']):err('gross_mass','La masa bruta no puede ser menor que la neta.')
                except (ValueError,KeyError):pass
        if mode=='sea':
            for k in ('tare','gross_total'):
                if data.get(k):
                    try:
                        q=float(data[k]);assert math.isfinite(q) and q>0
                    except (ValueError,AssertionError):add(k,'Masa debe ser positiva y finita.')
            if len(data.get('items',[]))>3:add('items','La plantilla de una página admite hasta tres líneas en esta demo.')
            for k,limit in {'shipper':160,'consignee':100,'notes':160,'awb':35,'origin':45,'destination':45,'vessel':45,'shipper_ref':35,'forwarder_ref':35,'prepared_by':45,'final_destination':45,'container':35,'seal':25,'container_type':25,'tare':12,'gross_total':12,'place_date':40}.items():
                if len(data.get(k,''))>limit:add(k,f'La plantilla admite hasta {limit} caracteres en este campo.')
            for n,x in enumerate(data.get('items',[])):
                if sum(len(x.get(k,'')) for k in ('name','technical_name','packaging','marks','authorization','gross_mass','net_mass','cube','packages','un','hazard','subsidiary','group'))>200:add(f'items.{n}.name','Descripción demasiado larga para la plantilla de una página.')
        if mode=='air':
            for n,x in enumerate(data.get('items',[])):
                if x.get('hazard')=='7' or x.get('subsidiary')=='7':add(f'items.{n}.hazard','Clase 7 fuera del alcance de la plantilla aérea no radiactiva.')
            for k,limit in {'shipper':160,'consignee':160,'notes':180,'shipper_ref':35,'prepared_by':45}.items():
                if len(data.get(k,''))>limit or data.get(k,'').count('\n')>4:add(k,f'La plantilla aérea admite hasta {limit} caracteres y cinco líneas en este campo.')
            for n,x in enumerate(data.get('items',[])):
                for k,limit in {'name':85,'technical_name':45,'packaging':40,'authorization':45,'quantity':12,'instruction':12}.items():
                    if len(x.get(k,''))>limit or '\n' in x.get(k,''):add(f'items.{n}.{k}',f'La plantilla aérea admite hasta {limit} caracteres sin saltos de línea.')
        errors.extend(demo_rules(data)[0])
        return errors
def clean_name(value):
    if not isinstance(value,str):raise ValueError('El nombre debe ser texto.')
    value=value.strip()
    if not 1<=len(value)<=100 or any(ord(ch)<32 for ch in value):raise ValueError('El nombre debe tener entre 1 y 100 caracteres, sin saltos de línea.')
    return value
class Repository:
    def __init__(self,path): self.path=path; self.init()
    @contextmanager
    def connect(self):
        # sqlite3's context manager manages transactions, not the connection lifetime.
        with closing(sqlite3.connect(self.path)) as c:
            c.row_factory = sqlite3.Row
            c.execute('PRAGMA foreign_keys=ON')
            with c:
                yield c
    def init(self):
        with self.connect() as c:
            c.executescript((BASE/'schema.sql').read_text())
            if 'owner_id' not in [r[1] for r in c.execute('PRAGMA table_info(declarations)')]:c.execute('ALTER TABLE declarations ADD COLUMN owner_id INTEGER REFERENCES users(id)')
            for table in ('declarations','revisions'):
                if 'name' not in [r[1] for r in c.execute(f'PRAGMA table_info({table})')]:
                    c.execute(f"ALTER TABLE {table} ADD COLUMN name TEXT NOT NULL DEFAULT ''")
    def rename(self,ident,name,owner=None,version=None):
        name=clean_name(name)
        with self.connect() as c:
            if version is None:
                count=c.execute('UPDATE declarations SET name=? WHERE id=? AND owner_id IS ?',(name,ident,owner)).rowcount
            else:
                count=c.execute('UPDATE revisions SET name=? WHERE declaration_id=? AND version=? AND EXISTS (SELECT 1 FROM declarations WHERE id=? AND owner_id IS ?)',(name,ident,version,ident,owner)).rowcount
            if not count:raise KeyError('Declaración o versión no encontrada')
        return self.get(ident,owner)
    def list(self,owner=None):
        with self.connect() as c:
            rows=c.execute('SELECT d.*, (SELECT MAX(version) FROM revisions WHERE declaration_id=d.id) AS version FROM declarations d WHERE owner_id IS ? ORDER BY updated_at DESC,id DESC',(owner,)).fetchall()
            return [self.decode(r) for r in rows]
    def decode(self,row):
        d=dict(row); d['data']=json.loads(d['data']); return d
    def get(self,ident,owner=None):
        with self.connect() as c:
            r=c.execute('SELECT * FROM declarations WHERE id=? AND owner_id IS ?',(ident,owner)).fetchone()
            if r is None: raise KeyError('Declaración no encontrada')
            d=self.decode(r); d['revisions']=[{**self.decode(x),'errors':json.loads(x['errors'])} for x in c.execute('SELECT * FROM revisions WHERE declaration_id=? ORDER BY version DESC',(ident,))]; return d
    def save(self,data,errors,ident=None,owner=None):
        stamp=now(); status='incomplete' if errors else 'ready'; content=json.dumps(data,ensure_ascii=False)
        with self.connect() as c:
            c.execute('BEGIN IMMEDIATE')
            if ident is None: ident=c.execute('INSERT INTO declarations(data,status,created_at,updated_at,owner_id) VALUES(?,?,?,?,?)',(content,status,stamp,stamp,owner)).lastrowid
            elif not c.execute('UPDATE declarations SET data=?,status=?,updated_at=? WHERE id=? AND owner_id IS ?',(content,status,stamp,ident,owner)).rowcount: raise KeyError('Declaración no encontrada')
            v=c.execute('SELECT COALESCE(MAX(version),0)+1 FROM revisions WHERE declaration_id=?',(ident,)).fetchone()[0]
            c.execute('INSERT INTO revisions(declaration_id,version,data,errors,created_at) VALUES(?,?,?,?,?)',(ident,v,content,json.dumps(errors,ensure_ascii=False),stamp))
        return self.get(ident,owner)
class PDFService:
    def generate(self,record):return generate_pdf(record)
class Handler(BaseHTTPRequestHandler):
    def send(self,status,body,ctype='application/json; charset=utf-8',filename=None,cookie=None):
        self.send_response(status); self.send_header('Content-Type',ctype); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff')
        if cookie:self.send_header('Set-Cookie',cookie)
        if filename: self.send_header('Content-Disposition',f'attachment; filename="{filename}"')
        self.end_headers(); self.wfile.write(body)
    def reply(self,status,obj,cookie=None): self.send(status,json.dumps(obj,ensure_ascii=False).encode(),cookie=cookie)
    def token(self):
        try:return SimpleCookie(self.headers.get('Cookie',''))['dgd_session'].value
        except (KeyError,ValueError):return ''
    def user(self):return Auth(self.server.repo).user(self.token())
    def handle_error(self,e): self.reply(404 if isinstance(e,KeyError) else 400,{'error':str(e)})
    def do_GET(self):
        try:
            path=self.path.split('?')[0]; repo=self.server.repo
            if path.startswith('/api/'):
                user=self.user()
                if not user:return self.reply(401,{'error':'Inicie sesión.'})
                owner=user['id']
            if path=='/api/me':return self.reply(200,user)
            if path=='/api/catalog':return self.reply(200,CATALOG)
            if path=='/api/declarations': return self.reply(200,repo.list(owner))
            if path=='/api/demo': return self.reply(200,DEMO)
            m=re.fullmatch(r'/api/declarations/(\d+)(/pdf|/docx)?',path)
            if m:
                record=repo.get(int(m[1]),owner);
                if m[2]:
                    if Validator().validate(record['data']): return self.reply(409,{'error':'Corrija los datos antes de exportar.'})
                    if m[2]=='/docx':
                        return self.send(200,generate_word(record),'application/vnd.openxmlformats-officedocument.wordprocessingml.document',f'DGD-{record["id"]:04d}-{record["data"].get("mode","air").upper()}-BORRADOR.docx')
                    return self.send(200,PDFService().generate(record),'application/pdf',f'DGD-{record["id"]:04d}-{record["data"].get("mode","air").upper()}-BORRADOR.pdf')
                return self.reply(200,record)
            files={'/':('index.html','text/html'),'/style.css':('style.css','text/css'),'/app.js':('app.js','text/javascript'),'/copilot.js':('copilot.js','text/javascript'),'/copilot.css':('copilot.css','text/css')}
            if path in files:
                f,t=files[path]; return self.send(200,(BASE/'static'/f).read_bytes(),t+'; charset=utf-8')
            self.reply(404,{'error':'Ruta no encontrada'})
        except (ValueError,KeyError) as e: self.handle_error(e)
    def do_POST(self):
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=200000: raise ValueError('Tamaño de petición inválido')
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':raise ValueError('Se requiere JSON.')
            origin=self.headers.get('Origin')
            if origin and origin != 'http://'+self.headers.get('Host',''):return self.reply(403,{'error':'Origen no permitido.'})
            raw=json.loads(self.rfile.read(size))
            if not isinstance(raw,dict):raise ValueError('Se esperaba objeto JSON.')
            if self.path in ('/api/login','/api/register'):
                auth=Auth(self.server.repo);name=str(raw.get('username',''));pw=str(raw.get('password',''))
                if len(pw)>128:raise ValueError('Contraseña demasiado larga.')
                if not name.strip() or not pw:raise ValueError('Introduce tu usuario y contraseña.')
                if self.path=='/api/register':
                    if 'confirm_password' in raw and raw['confirm_password']!=pw:raise ValueError('Las contraseñas no coinciden.')
                    auth.register(name,pw)
                token=auth.login_checked(name,pw)
                return self.reply(200,{'ok':True},f'dgd_session={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age=28800')
            user=self.user()
            if not user:return self.reply(401,{'error':'Inicie sesión.'})
            if self.path=='/api/logout':
                Auth(self.server.repo).logout(self.token());return self.reply(200,{'ok':True},'dgd_session=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0')
            if self.path=='/api/copilot':
                review=None
                if raw.get('share') is True:
                    snapshot=clean(raw.get('snapshot'))
                    review={'available':True,'mode':snapshot['mode'],'errors':Validator().validate(snapshot),'warnings':demo_rules(snapshot)[1],'rules_version':VERSION,'notice':WARNING}
                return self.reply(200,copilot_chat(raw.get('question'),raw.get('history'),review))
            rename=re.fullmatch(r'/api/declarations/(\d+)(?:/revisions/(\d+))?/name',self.path)
            if rename:
                return self.reply(200,self.server.repo.rename(int(rename[1]),raw.get('name'),user['id'],int(rename[2]) if rename[2] else None))
            data=clean(raw); errors=Validator().validate(data)
            if self.path=='/api/validate': return self.reply(200,{'errors':errors,'warning':WARNING,'warnings':demo_rules(data)[1],'rules_version':VERSION})
            m=re.fullmatch(r'/api/declarations(?:/(\d+))?',self.path)
            if m: return self.reply(200,self.server.repo.save(data,errors,int(m[1]) if m[1] else None,user['id']))
            self.reply(404,{'error':'Ruta no encontrada'})
        except AuthError as e: self.reply(e.status,{'error':str(e),'code':e.code})
        except (ValueError,KeyError) as e: self.handle_error(e)
def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8000); parser.add_argument('--db',default=str(BASE/'data.sqlite3')); args=parser.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler); server.repo=Repository(args.db)
    print(f'DGD-FLOW: http://127.0.0.1:{args.port}',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
if __name__=='__main__': main()

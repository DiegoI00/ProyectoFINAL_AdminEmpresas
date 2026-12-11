"""Limited, explainable academic rules. No classification or transport approval."""
import re, math
VERSION='2026-demo.2'
CATALOG={
 'UN 3480':('Lithium ion batteries','9','N/A','battery'),
 'UN 3481':('Lithium ion batteries contained in equipment','9','N/A','battery'),
 'UN 3090':('Lithium metal batteries','9','N/A','battery'),
 'UN 3091':('Lithium metal batteries contained in equipment','9','N/A','battery'),
 'UN 3164':('Articles, pressurized, pneumatic or hydraulic','2.2','N/A','shock'),
 'UN 1090':('Acetone','3','II','chemical'),
 'UN 1170':('Ethanol','3','','chemical'),
 'UN 1789':('Hydrochloric acid','8','','chemical'),
 'UN 1993':('Flammable liquid, n.o.s.','3','','chemical'),
 'UN 3082':('Environmentally hazardous substance, liquid, n.o.s.','9','III','chemical'),
 'UN 3077':('Environmentally hazardous substance, solid, n.o.s.','9','III','chemical'),
}
SOURCE='IATA Battery Guidance 2026; BAM DGG-Info; IMDG 42-24 (revisión externa pendiente)'
NOTICE='Alcance del control: revisión de captura y referencias disponibles. Revisión profesional pendiente antes de utilizar el documento.'
def demo_rules(data):
 errors=[]; warnings=[]
 def emit(dst,n,k,code,msg):
  field='aircraft' if code=='BAT-03' else f'items.{n}.{k}'
  dst.append({'field':field,'item_index':n,'code':code,'message':f'Línea {n+1} · {code}: {msg}'})
 for n,x in enumerate(data.get('items',[])):
  def e(k,c,m): emit(errors,n,k,c,m)
  def w(k,c,m): emit(warnings,n,k,c,m)
  un=x.get('un'); entry=CATALOG.get(un); mode=data.get('mode','air')
  if un=='UN 0000': w('un','DEMO-00','Registro ficticio, sin significado regulatorio.');continue
  if not entry:
   w('un','SCOPE-01','Número fuera del catálogo; no se efectuó control específico.');continue
  name,cl,pg,family=entry
  # Compare only the names of the reference cases; alternative legitimate configurations are outside this check.
  normalize=lambda v: re.sub(r'[^a-z0-9]+',' ',v.lower()).strip()
  accepted=[name]
  if un=='UN 3481':accepted.append('Lithium ion batteries packed with equipment')
  if un=='UN 3091':accepted.append('Lithium metal batteries packed with equipment')
  if un=='UN 3164':accepted.append('Articles pressurized pneumatic or hydraulic containing non flammable gas')
  if x.get('name') and normalize(x['name']) not in [normalize(v) for v in accepted]:w('name','DG-03','Nombre diferente de las referencias del catálogo; comprobar denominación exacta en fuente autorizada.')
  if x.get('hazard')!=cl:e('hazard','DG-01',f'La clase capturada no coincide con la referencia del catálogo ({cl}).')
  if pg=='N/A' and x.get('group') not in ('','N/A'):e('group','DG-02','Esta entrada del catálogo no tiene grupo de embalaje asignado.')
  elif pg and pg!='N/A' and x.get('group')!=pg:e('group','DG-02',f'Grupo de embalaje inconsistente con la entrada de referencia ({pg}).')
  elif family=='chemical' and not pg and x.get('group') not in ('I','II','III'):e('group','CHEM-01','Capture el grupo de embalaje según la clasificación verificada.')
  if family=='battery':
   if x.get('battery_condition')!='normal':e('battery_condition','BAT-01','Condición dañada, defectuosa o desconocida: fuera del alcance del flujo de captura; escalar a especialista.')
   if x.get('test_summary')!='yes':e('test_summary','BAT-02','Falta confirmar la disponibilidad de evidencia UN 38.3. Las excepciones requieren revisión especializada.')
   if mode=='air' and un in ('UN 3480','UN 3090') and data.get('aircraft')=='PAX':e('aircraft','BAT-03','Baterías expedidas solas: la modalidad de aeronave de pasajeros no está admitida para esta entrada en el flujo disponible. Verifica la configuración de transporte.')
   if mode=='air':
    allowed={'UN 3480':{'965'},'UN 3090':{'968'},'UN 3481':{'966','967'},'UN 3091':{'969','970'}}[un]
    match=re.match(r'^(?:PI\s*)?(\d{3})(?:\s|$)',x.get('instruction','').upper())
    if match and match[1] not in allowed:e('instruction','BAT-05','La instrucción capturada no pertenece a las referencias ordinarias de esta entrada; caso fuera de alcance.')
    elif not match:e('instruction','BAT-05','Capture una referencia de instrucción de tres dígitos para este caso ordinario.')
    w('instruction','BAT-04','Revisar sección e instrucción aplicable, configuración, estado de carga y límites con la guía vigente.')
  elif family=='shock':
   if not x.get('technical_ref'):e('technical_ref','SHOCK-01','Falta referencia a ficha técnica del artículo presurizado.')
   w('un','SHOCK-02','No se concede exención automática; revisar características de diseño y disposición especial aplicable al modo.')
  else:
   if not x.get('technical_ref'):e('technical_ref','CHEM-02','Falta referencia a SDS o clasificación técnica revisada.')
   if un in ('UN 1993','UN 3077','UN 3082') and not x.get('technical_name'):e('technical_name','CHEM-03','Para esta entrada N.O.S. capture el nombre técnico verificado.')
   if mode=='sea' and x.get('marine_pollutant') not in ('yes','no'):e('marine_pollutant','SEA-01','Indique si el producto es contaminante del mar según la clasificación revisada.')
  if mode=='sea' and un in ('UN 3077','UN 3082') and x.get('marine_pollutant')!='yes':e('marine_pollutant','SEA-02','Inconsistencia: entrada ambiental del catálogo sin declaración de contaminante del mar; revisar antes de continuar.')
 return errors,warnings

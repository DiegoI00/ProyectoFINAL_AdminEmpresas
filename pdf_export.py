"""Render the exact generated Word document to PDF locally, without cloud uploads."""
import os, shutil, subprocess, tempfile
from pathlib import Path
from word_export import generate as sea_word
from air_export import generate as air_word

def word_bytes(record):
    return sea_word(record) if record['data'].get('mode')=='sea' else air_word(record)

def office_path():
    for name in ('soffice','libreoffice'):
        path=shutil.which(name)
        if path:return path
    if os.name=='nt':
        for key in ('PROGRAMFILES','PROGRAMFILES(X86)'):
            if os.environ.get(key):
                p=Path(os.environ[key])/'LibreOffice'/'program'/'soffice.exe'
                if p.is_file():return str(p)
    return None

def generate(record):
    with tempfile.TemporaryDirectory(prefix='dgdflow-') as tmp:
        root=Path(tmp);src=root/'declaration.docx';pdf=root/'declaration.pdf';src.write_bytes(word_bytes(record))
        office=office_path();errors=[]
        if office:
            try:
                subprocess.run([office,'-env:UserInstallation='+ (root/'profile').as_uri(),'--headless','--convert-to','pdf','--outdir',str(root),str(src)],capture_output=True,timeout=45,check=True)
            except (OSError,subprocess.SubprocessError) as exc:errors.append(str(exc))
        if not pdf.is_file() and os.name=='nt':
            # Local Word automation, no user input passed into the command text.
            ps=shutil.which('powershell.exe') or shutil.which('powershell')
            if ps:
                script="""$ErrorActionPreference='Stop'; $w=$null; $d=$null; try { $w=New-Object -ComObject Word.Application; $w.Visible=$false; $w.DisplayAlerts=0; $d=$w.Documents.Open($env:DGD_DOCX,$false,$true); $d.ExportAsFixedFormat($env:DGD_PDF,17) } finally { if($d){$d.Close(0)}; if($w){$w.Quit()} }"""
                try:subprocess.run([ps,'-NoProfile','-NonInteractive','-Command',script],env={**os.environ,'DGD_DOCX':str(src),'DGD_PDF':str(pdf)},capture_output=True,timeout=45,check=True)
                except (OSError,subprocess.SubprocessError) as exc:errors.append(str(exc))
        if not pdf.is_file():raise ValueError('No se pudo convertir a PDF. Instala LibreOffice o Microsoft Word de escritorio. Puedes descargar Word sin ese requisito.')
        result=pdf.read_bytes()
        if not result.startswith(b'%PDF'):raise ValueError('No se obtuvo un PDF válido.')
        return result

"""Local startup and diagnostics. Never deletes data or downloads models automatically."""
import argparse
import importlib.metadata as metadata
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
from urllib.request import Request, build_opener, ProxyHandler
from urllib.error import HTTPError, URLError
import webbrowser

ROOT = Path(__file__).resolve().parent
OLLAMA = 'http://127.0.0.1:11434'
N8N = 'http://127.0.0.1:5678'
WEBHOOK = N8N + '/webhook/dgd-copilot'
MODELS = ('qwen3:8b', 'nomic-embed-text:latest')
APP = 'http://127.0.0.1:8000'


def request_json(url, payload=None, timeout=3):
    req = Request(url, data=None if payload is None else json.dumps(payload).encode(),
                  headers={'Content-Type': 'application/json'})
    try:
        with build_opener(ProxyHandler({})).open(req, timeout=timeout) as response:
            return response.status, json.loads(response.read(2_000_000))
    except HTTPError as exc:
        exc.close()
        return exc.code, None
    except (OSError, ValueError, URLError):
        return None, None


def ollama_models():
    status, body = request_json(OLLAMA + '/api/tags')
    if status != 200 or not isinstance(body, dict) or not isinstance(body.get('models'), list):
        return None
    return {m.get('name', m.get('model', '')) for m in body['models'] if isinstance(m, dict)}


def missing_models(models):
    return [m for m in MODELS if m not in models and not (m.endswith(':latest') and m[:-7] in models)]


def n8n_ready():
    status, body = request_json(N8N + '/healthz')
    return status == 200 and isinstance(body, dict) and body.get('status') == 'ok'


def port_open(port):
    try:
        with socket.create_connection(('127.0.0.1', port), timeout=0.5):
            return True
    except OSError:
        return False


def dependency_issues():
    issues = []
    if sys.version_info[:2] != (3, 13):
        issues.append('Se requiere Python 3.13.x. Revisa el entorno .venv antes de instalar o iniciar.')
    for line in (ROOT / 'requirements.txt').read_text(encoding='utf-8').splitlines():
        if not line or line.startswith('#'):
            continue
        name, version = line.split('==')
        try:
            actual = metadata.version(name)
            if actual != version:
                issues.append(f'{name}: {actual}, esperado {version}')
        except metadata.PackageNotFoundError:
            issues.append(f'Falta {name}=={version}')
    return issues


def probe_webhook():
    # Intentionally fictitious, no account or shipment data. Real inference.
    status, body = request_json(WEBHOOK, {'model': MODELS[0], 'messages': [{'role': 'user', 'content': 'Responde OK.'}],
                                         'stream': False, 'think': False, 'options': {'num_predict': 8}}, timeout=75)
    return status == 200 and isinstance(body, dict) and isinstance(body.get('message'), dict)


def diagnose(probe=False):
    issues = dependency_issues()
    print('Python:', sys.version.split()[0], '|', sys.executable)
    print('Dependencias:', '; '.join(issues) if issues else 'OK (versiones fijadas)')
    try:
        from pdf_export import office_path
        office = office_path()
    except ImportError:
        office = None
    print('LibreOffice:', office or 'No detectado. Word de escritorio puede servir en Windows (no comprobado).')
    print('Ollama CLI:', shutil.which('ollama') or 'No detectado')
    models = ollama_models()
    print('Ollama API:', 'No disponible' if models is None else 'OK')
    print('Modelos:', ', '.join(missing_models(models or set())) + ' (faltantes)' if missing_models(models or set()) else 'OK')
    print('Node/npx:', shutil.which('npx.cmd') or shutil.which('npx') or 'No detectado')
    ready = n8n_ready()
    print('n8n:', 'OK' if ready else 'No disponible')
    if probe:
        print('Webhook real:', 'OK' if ready and models is not None and not missing_models(models) and probe_webhook() else 'No confirmado; verifica workflow publicado y modelos.')
    else:
        print('Webhook: no probado (usa --probe-webhook para inferencia real).')
    print('Puerto app 8000:', 'ocupado' if port_open(8000) else 'libre')
    return bool(issues)


def wait_for(check, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if check():
            return True
        time.sleep(1)
    return False


def spawn_service(command, env=None):
    kwargs = {'cwd': ROOT, 'env': env}
    if os.name == 'nt':
        kwargs['creationflags'] = subprocess.CREATE_NEW_CONSOLE
    else:
        kwargs['start_new_session'] = True
    return subprocess.Popen(command, **kwargs)


def prepare_ai():
    if ollama_models() is None:
        exe = shutil.which('ollama')
        if exe and not port_open(11434):
            print('Iniciando Ollama...', flush=True)
            try:
                spawn_service([exe, 'serve'], {**os.environ, 'OLLAMA_HOST': '127.0.0.1:11434'})
                wait_for(lambda: ollama_models() is not None, 20)
            except OSError as exc:
                print('No se pudo iniciar Ollama:', exc)
    models = ollama_models()
    if models is None or missing_models(models):
        print('IA incompleta: revisa Ollama y ejecuta preparar_modelos.bat si faltan modelos. El sistema sigue disponible.')
    if not n8n_ready() and not port_open(5678):
        npx = shutil.which('npx.cmd' if os.name == 'nt' else 'npx')
        if npx:
            print('Iniciando n8n 2.50.9. El primer arranque puede descargar paquetes.', flush=True)
            env = {**os.environ, 'N8N_LISTEN_ADDRESS':'127.0.0.1', 'N8N_HOST':'localhost', 'N8N_PORT':'5678',
                   'N8N_SECURE_COOKIE':'false', 'N8N_DIAGNOSTICS_ENABLED':'false',
                   'EXECUTIONS_DATA_SAVE_ON_SUCCESS':'none', 'EXECUTIONS_DATA_SAVE_ON_ERROR':'none'}
            try:
                cmd = ['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(ROOT / 'iniciar_n8n.ps1')] if os.name == 'nt' else [npx, '--yes', 'n8n@2.50.9']
                spawn_service(cmd, env)
                wait_for(n8n_ready, 90)
            except OSError as exc:
                print('No se pudo iniciar n8n:', exc)
    if n8n_ready():
        print('n8n disponible. El workflow debe estar importado y publicado una vez.')
        if models is not None and not missing_models(models):
            print('Comprobando webhook con una consulta ficticia...', flush=True)
            if probe_webhook():
                return True
        print('Webhook no confirmado. Se usara Ollama directo si esta disponible. Revisa http://localhost:5678.')
    else:
        print('n8n no disponible. Se usara el modo alternativo.')
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--basic', action='store_true')
    mode.add_argument('--diagnose', action='store_true')
    parser.add_argument('--probe-webhook', action='store_true')
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    if args.diagnose:
        return int(diagnose(args.probe_webhook))
    issues = dependency_issues()
    if issues:
        print('Ejecuta instalar.bat o python -m pip install -r requirements.txt:', '; '.join(issues))
        return 1
    if port_open(8000):
        print('Puerto 8000 ocupado. Cierra el servidor anterior antes de iniciar.')
        return 1
    env = os.environ.copy()
    for key in ('DGD_N8N_WEBHOOK','DGD_CHAT_MODEL','DGD_EMBED_MODEL','DGD_OLLAMA_URL'):
        env.pop(key, None)
    if args.basic:
        # The existing app falls back when Ollama cannot be reached; explicitly disable IA via new flag.
        env['DGD_LOCAL_ONLY'] = '1'
    else:
        env.pop('DGD_LOCAL_ONLY', None)
        if prepare_ai():
            env['DGD_N8N_WEBHOOK'] = WEBHOOK
    print('Iniciando DGD-FLOW en ' + APP, flush=True)
    # Use the current terminal; Ctrl+C stops the application, not separately started services.
    proc = subprocess.Popen([sys.executable, str(ROOT / 'app.py')], cwd=ROOT, env=env)
    try:
        if wait_for(lambda: port_open(8000) or proc.poll() is not None, 10) and proc.poll() is None and port_open(8000):
            if not args.no_browser:
                webbrowser.open(APP)
        return proc.wait()
    except KeyboardInterrupt:
        try:
            return proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.terminate()
            return proc.wait()


if __name__ == '__main__':
    raise SystemExit(main())

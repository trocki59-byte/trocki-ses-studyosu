"""Local HTTP interface and a single, bounded background job."""
import math
from pathlib import Path
import re
import threading
import uuid

from flask import Flask, jsonify, request, send_file

from .story import STYLES, plan

ROOT = Path(__file__).resolve().parent.parent


class Jobs:
    def __init__(self):
        self.lock = threading.RLock()
        self.job = None
        self.cancel = threading.Event()

    def snapshot(self):
        with self.lock:
            return dict(self.job) if self.job else None

    def update(self, percent, message):
        with self.lock:
            self.job.update(progress=round(percent), message=message)

    def start(self, kind, work):
        with self.lock:
            if self.job and self.job['status'] in ('running', 'queued'):
                return None
            job_id = uuid.uuid4().hex
            self.cancel = threading.Event()
            self.job = dict(id=job_id, kind=kind, status='queued', progress=0, message='Sıraya alındı')

            def run():
                with self.lock:
                    self.job['status'] = 'running'
                try:
                    result = work(job_id, self.update, self.cancel)
                    with self.lock:
                        self.job.update(result or {})
                        self.job.update(status='done', progress=100, message='Hazır')
                except InterruptedError:
                    with self.lock:
                        self.job.update(status='cancelled', message='Seslendirme durduruldu')
                except Exception as exc:
                    with self.lock:
                        self.job.update(status='error', message=f'İşlem tamamlanamadı: {exc}')

            threading.Thread(target=run, daemon=True).start()
            return job_id


def create_app(data_dir=None, engines=None):
    app = Flask(__name__, static_folder=str(ROOT / 'static'), static_url_path='/static')
    app.config['MAX_CONTENT_LENGTH'] = 160_000
    data_dir = Path(data_dir or ROOT / 'data')
    output_dir = data_dir / 'outputs'
    output_dir.mkdir(parents=True, exist_ok=True)
    if engines is None:
        from .engines import Engines
        engines = Engines(data_dir)
    jobs = Jobs()

    def error(message, status=400):
        return jsonify(error=message), status

    @app.before_request
    def local_mutations():
        if request.method == 'POST':
            origin = request.headers.get('Origin')
            if origin and origin.rstrip('/') != request.host_url.rstrip('/'):
                return error('Bu isteğe yalnızca uygulama sayfasından izin verilir.', 403)
            if not request.is_json:
                return error('JSON biçiminde bir istek gönderin.')

    @app.after_request
    def headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Content-Security-Policy'] = "default-src 'self'; style-src 'self'; script-src 'self'; media-src 'self' blob:; img-src 'self' data:; frame-ancestors 'none'"
        if request.path.startswith('/api/'):
            response.headers['Cache-Control'] = 'no-store'
        return response

    @app.errorhandler(413)
    def too_large(_):
        return error('Metin çok uzun. En fazla 30.000 karakter kullanın.', 413)

    @app.get('/')
    def index():
        return app.send_static_file('index.html')

    @app.get('/api/state')
    def state():
        return jsonify(engines=engines.status(), job=jobs.snapshot(),
                       voices={key: engines.voices(key) for key in ('piper', 'xtts')})

    @app.post('/api/setup')
    def setup():
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or body.get('engine') not in ('piper', 'xtts'):
            return error('Geçerli bir ses motoru seçin.')
        engine = body['engine']
        if body.get('accept_license') is not True:
            return error('İndirmeden önce modelin kişisel kullanım lisansını kabul edin.')
        if not engines.status()[engine]['installed']:
            return error('Önce XTTS-KUR.cmd dosyasını çalıştırıp uygulamayı yeniden başlatın.')

        def work(_, progress, cancel):
            engines.setup(engine, progress)

        job_id = jobs.start('setup', work)
        if job_id is None:
            return error('Bir işlem devam ediyor. Tamamlanmasını bekleyin.', 409)
        return jsonify(id=job_id), 202

    @app.post('/api/generate')
    def generate():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return error('Geçerli bir istek gönderin.')
        text = body.get('text')
        if not isinstance(text, str) or not text.strip() or len(text) > 30_000:
            return error('1–30.000 karakter arasında bir hikâye yazın.')
        engine = body.get('engine', 'piper')
        style = body.get('style', 'natural')
        if engine not in ('piper', 'xtts') or not isinstance(style, str) or style not in STYLES:
            return error('Geçerli bir ses motoru ve anlatım tarzı seçin.')
        speed, pause = body.get('speed', 1.0), body.get('pause', 0.4)
        for value, low, high in ((speed, 0.7, 1.3), (pause, 0, 1.5)):
            if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
                return error('Hız 0,7–1,3; duraklama 0–1,5 aralığında olmalı.')
        adaptive = body.get('adaptive', True)
        if type(adaptive) is not bool:
            return error('Otomatik tempo ayarı geçerli değil.')
        voice = body.get('voice', 'default')
        if not isinstance(voice, str) or voice not in {v['id'] for v in engines.voices(engine)}:
            return error('Geçerli bir anlatıcı seçin.')
        if not engines.status()[engine]['ready']:
            return error('Önce seçili ses modelini indirin.')
        options = dict(engine=engine, style=style, voice=voice)
        segments = plan(text, style, speed, pause, adaptive)

        def work(job_id, progress, cancel):
            partial = output_dir / f'{job_id}.part'
            destination = output_dir / f'{job_id}.wav'
            try:
                engines.render(options, segments, partial, progress, cancel)
                if cancel.is_set():
                    raise InterruptedError()
                partial.replace(destination)
            finally:
                partial.unlink(missing_ok=True)
            return dict(audio_url=f'/audio/{job_id}.wav', segments=len(segments))

        job_id = jobs.start('generate', work)
        if job_id is None:
            return error('Bir işlem devam ediyor. Tamamlanmasını bekleyin.', 409)
        return jsonify(id=job_id, segments=len(segments)), 202

    @app.post('/api/cancel')
    def cancel():
        with jobs.lock:
            if jobs.job and jobs.job['kind'] == 'generate':
                jobs.cancel.set()
        return jsonify(ok=True)

    @app.get('/audio/<name>')
    def audio(name):
        if not re.fullmatch(r'[0-9a-f]{32}\.wav', name):
            return error('Ses dosyası bulunamadı.', 404)
        path = output_dir / name
        if not path.is_file():
            return error('Ses dosyası bulunamadı.', 404)
        return send_file(path, mimetype='audio/wav', as_attachment=request.args.get('download') == '1',
                         download_name='Trocki-Ses-Studyosu-hikaye.wav', conditional=True)

    return app

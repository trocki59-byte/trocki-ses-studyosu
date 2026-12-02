"""Lazy CPU engines. No text or audio is sent to a remote service."""
import gc
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import urllib.request

from .audio import write_wav

VOICE = 'tr_TR-dfki-medium'
REVISION = '670c4b326e8dfbdbbe6c14a9c5f56d4bb93dcd05'
BASE_URL = f'https://huggingface.co/rhasspy/piper-voices/resolve/{REVISION}/tr/tr_TR/dfki/medium/'
FILES = {
    f'{VOICE}.onnx': '2844717f524ab965d3fe86e60562cbb601d3e456836efcc2196cc3a14112a8fb',
    f'{VOICE}.onnx.json': '13ebd7810f1b61b5027583cf3131a0a233b6ea81c38f2200ebc4ff41c3cca039',
}
XTTS_MODEL = 'tts_models/multilingual/multi-dataset/xtts_v2'


def checksum(path: Path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def download(url: str, destination: Path, expected_hash: str, progress):
    if destination.is_file() and checksum(destination) == expected_hash:
        return
    temporary = destination.with_suffix(destination.suffix + '.part')
    try:
        request = urllib.request.Request(url, headers={'User-Agent': 'Trocki-Ses-Studyosu/1.0'})
        with urllib.request.urlopen(request, timeout=60) as response, temporary.open('wb') as out:
            total = int(response.headers.get('Content-Length', 0))
            received = 0
            while block := response.read(1024 * 1024):
                out.write(block)
                received += len(block)
                progress(min(90, received * 90 / total) if total else 10,
                         f'Ses modeli indiriliyor: {received / 1_000_000:.1f} MB')
        if checksum(temporary) != expected_hash:
            raise RuntimeError('Model dosyası doğrulanamadı. İndirmeyi yeniden deneyin.')
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


class Engines:
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.model_dir = data_dir / 'models'
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self.piper = None
        self.xtts = None
        self.xtts_marker = self.model_dir / 'xtts-ready.json'
        self.piper_valid = all((self.model_dir / name).is_file() and
                               checksum(self.model_dir / name) == sha for name, sha in FILES.items())
        # Set before the optional TTS import. Model downloads stay in the project.
        os.environ['TTS_HOME'] = str((data_dir / 'coqui').resolve())
        os.environ['HF_HOME'] = str((data_dir / 'huggingface').resolve())
        os.environ['NUMBA_CACHE_DIR'] = str((data_dir / 'numba').resolve())

    def status(self):
        return {
            'piper': {'installed': importlib.util.find_spec('piper') is not None, 'ready': self.piper_valid},
            'xtts': {'installed': importlib.util.find_spec('TTS') is not None,
                     'ready': self.xtts_marker.is_file() and importlib.util.find_spec('TTS') is not None},
        }

    def voices(self, engine):
        if engine == 'piper':
            return [{'id': 'default', 'name': 'Türkçe · DFKI'}]
        try:
            speakers = json.loads(self.xtts_marker.read_text(encoding='utf-8'))['speakers']
            return [{'id': speaker, 'name': speaker} for speaker in speakers]
        except (OSError, ValueError, KeyError):
            return [{'id': 'default', 'name': 'Model indirilince anlatıcılar listelenir'}]

    def _unload(self, keep):
        if keep != 'piper':
            self.piper = None
        if keep != 'xtts':
            self.xtts = None
        gc.collect()

    def _load_xtts(self, allow_download=False):
        if self.xtts is None:
            self._unload('xtts')
            import torch
            # Keep Windows responsive during CPU inference.
            torch.set_num_threads(max(1, min(4, (os.cpu_count() or 2) - 1)))
            from TTS.api import TTS
            if allow_download:
                self.xtts = TTS(XTTS_MODEL, progress_bar=False).to('cpu')
            else:
                # Loading by model name checks the Hub even when downloaded.
                # Use the cached snapshot directly so narration truly works offline.
                from huggingface_hub import snapshot_download
                cached = Path(snapshot_download('tts-hub/XTTS-v2', local_files_only=True))
                self.xtts = TTS(model_path=str(cached), config_path=str(cached / 'config.json'),
                                progress_bar=False).to('cpu')
        return self.xtts

    def setup(self, engine, progress):
        if engine == 'piper':
            progress(0, 'Türkçe ses modeli hazırlanıyor…')
            for filename, sha in FILES.items():
                download(BASE_URL + filename, self.model_dir / filename, sha, progress)
            from piper import PiperVoice
            self._unload('piper')
            self.piper = PiperVoice.load(str(self.model_dir / f'{VOICE}.onnx'))
            self.piper_valid = True
        else:
            if not self.status()['xtts']['installed']:
                raise RuntimeError('Önce XTTS-KUR.cmd dosyasını çalıştırın.')
            # setup is reachable only after explicit model-license acceptance.
            os.environ['COQUI_TOS_AGREED'] = '1'
            progress(5, 'XTTS indiriliyor/yükleniyor. Birkaç GB; ilk açılış uzun sürebilir. Ayrıntılar terminalde.')
            model = self._load_xtts(allow_download=True)
            speakers = model.speakers
            if not speakers:
                raise RuntimeError('XTTS anlatıcı listesi alınamadı.')
            temporary = self.xtts_marker.with_suffix('.part')
            temporary.write_text(json.dumps({'speakers': speakers}), encoding='utf-8')
            temporary.replace(self.xtts_marker)
        progress(100, 'Ses modeli hazır')

    def render(self, options, segments, destination, progress, cancel):
        engine = options['engine']
        progress(1, 'Ses motoru yükleniyor…')
        self._unload(engine)
        if engine == 'piper':
            from piper import PiperVoice, SynthesisConfig
            if self.piper is None:
                self.piper = PiperVoice.load(str(self.model_dir / f'{VOICE}.onnx'))
            model = self.piper
            sample_rate = model.config.sample_rate
        else:
            if not self.xtts_marker.is_file():
                raise RuntimeError('Önce XTTS modelini indirin ve lisansını kabul edin.')
            os.environ['COQUI_TOS_AGREED'] = '1'
            model = self._load_xtts()
            sample_rate = model.synthesizer.output_sample_rate

        def chunks():
            for index, segment in enumerate(segments):
                if cancel.is_set():
                    raise InterruptedError()
                progress(index * 99 / len(segments), f'Bölüm {index + 1} / {len(segments)} seslendiriliyor…')
                if engine == 'piper':
                    config = SynthesisConfig(length_scale=1 / segment.speed)
                    pcm = b''.join(chunk.audio_int16_bytes for chunk in model.synthesize(segment.text, syn_config=config))
                else:
                    import numpy as np
                    audio = model.tts(text=segment.text, speaker=options['voice'], language='tr',
                                      split_sentences=False, speed=segment.speed,
                                      temperature=0.7 if options['style'] == 'fairy' else 0.6)
                    pcm = (np.clip(audio, -1, 1) * 32767).astype('<i2').tobytes()
                yield pcm, segment.pause

        write_wav(str(destination), chunks(), sample_rate)

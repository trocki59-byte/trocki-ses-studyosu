import importlib.util
import io
from pathlib import Path
import tempfile
import threading
import time
import unittest
import wave


class TestEngine:
    def __init__(self):
        self.ready = False
        self.gate = threading.Event()
        self.gate.set()
        self.fail = False

    def status(self):
        return {'piper': {'installed': True, 'ready': self.ready}, 'xtts': {'installed': False, 'ready': False}}

    def voices(self, engine):
        return [{'id': 'default', 'name': 'Test voice'}]

    def setup(self, engine, progress):
        self.ready = True

    def render(self, options, segments, destination, progress, cancel):
        self.gate.wait(3)
        if self.fail:
            raise RuntimeError('Ses motoru test hatası')
        if cancel.is_set():
            raise InterruptedError()
        with wave.open(str(destination), 'wb') as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(22050)
            out.writeframes(b'\0\0' * 2205)
        progress(100, 'Hazır')


class AppTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('narrator.web'), 'web service missing')
        from narrator.web import create_app
        self.temp = tempfile.TemporaryDirectory()
        self.engine = TestEngine()
        self.app = create_app(Path(self.temp.name), self.engine)
        self.client = self.app.test_client()

    def tearDown(self):
        if hasattr(self, 'temp'):
            self.temp.cleanup()

    def wait_done(self):
        for _ in range(300):
            state = self.client.get('/api/state').json
            if state['job'] and state['job']['status'] not in ('queued', 'running'):
                return state['job']
            time.sleep(0.01)
        self.fail('background job timed out')

    def setup_model(self):
        response = self.client.post('/api/setup', json={'engine': 'piper', 'accept_license': True})
        self.assertEqual(response.status_code, 202)
        self.assertEqual(self.wait_done()['status'], 'done')

    def payload(self, **changes):
        return dict({'text': 'Bir varmış, bir yokmuş.', 'engine': 'piper', 'style': 'fairy',
                     'speed': 1, 'pause': 0.3, 'adaptive': True, 'voice': 'default'}, **changes)

    def test_requires_explicit_license_acceptance(self):
        r = self.client.post('/api/setup', json={'engine': 'piper'})
        self.assertEqual(r.status_code, 400)
        self.assertFalse(self.engine.ready)

    def test_invalid_input_does_not_start_job(self):
        self.engine.ready = True
        for change in [{'text': '  '}, {'text': 'x' * 30001}, {'speed': float('nan')},
                       {'style': 'unknown'}, {'speed': True}, {'adaptive': 'yes'},
                       {'pause': -1}, {'voice': '../../secret'}, {'engine': 'online'}]:
            with self.subTest(change=change):
                r = self.client.post('/api/generate', json=self.payload(**change))
                self.assertEqual(r.status_code, 400)
        self.assertIsNone(self.client.get('/api/state').json['job'])

    def test_model_not_ready(self):
        self.assertEqual(self.client.post('/api/generate', json=self.payload()).status_code, 400)

    def test_generate_real_wav_endpoint(self):
        self.setup_model()
        r = self.client.post('/api/generate', json=self.payload())
        self.assertEqual(r.status_code, 202)
        job = self.wait_done()
        self.assertEqual(job['status'], 'done')
        response = self.client.get(job['audio_url'])
        self.assertEqual(response.status_code, 200)
        with wave.open(io.BytesIO(response.data)) as audio:
            self.assertEqual(audio.getframerate(), 22050)
            self.assertGreater(audio.getnframes(), 0)
        response.close()
        self.assertEqual(self.client.get('/audio/../../secret.wav').status_code, 404)
        self.assertEqual(self.client.get('/audio/' + '0' * 32 + '.wav').status_code, 404)

    def test_busy_does_not_allow_second_job(self):
        self.engine.ready = True
        self.engine.gate.clear()
        self.assertEqual(self.client.post('/api/generate', json=self.payload()).status_code, 202)
        self.assertEqual(self.client.post('/api/generate', json=self.payload()).status_code, 409)
        self.engine.gate.set()
        self.assertEqual(self.wait_done()['status'], 'done')

    def test_failure_recovery(self):
        self.engine.ready = True
        self.engine.fail = True
        self.client.post('/api/generate', json=self.payload())
        job = self.wait_done()
        self.assertEqual(job['status'], 'error')
        self.assertIn('test hatası', job['message'])
        self.assertEqual(list(Path(self.temp.name).rglob('*.wav')), [])
        self.engine.fail = False
        self.client.post('/api/generate', json=self.payload())
        self.assertEqual(self.wait_done()['status'], 'done')

    def test_cancel_does_not_publish_partial_audio(self):
        self.engine.ready = True
        self.engine.gate.clear()
        self.client.post('/api/generate', json=self.payload())
        self.assertEqual(self.client.post('/api/cancel', json={}).status_code, 200)
        self.engine.gate.set()
        self.assertEqual(self.wait_done()['status'], 'cancelled')
        self.assertEqual(list(Path(self.temp.name).rglob('*.wav')), [])

    def test_rejects_cross_origin_mutations(self):
        r = self.client.post('/api/setup', json={'engine': 'piper', 'accept_license': True},
                             headers={'Origin': 'https://unrelated.example'})
        self.assertEqual(r.status_code, 403)


if __name__ == '__main__':
    unittest.main()

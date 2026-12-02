"""Real local-engine check; --download explicitly accepts the chosen model's noncommercial license."""
import argparse
import io
import json
from pathlib import Path
import sys
import time
import wave

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from narrator.web import create_app


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--engine', choices=['piper', 'xtts'], default='piper')
    parser.add_argument('--download', action='store_true', help='Accept model license for this personal/CI test')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    app = create_app(root / 'data')
    client = app.test_client()

    def wait():
        deadline = time.monotonic() + (1800 if args.engine == 'xtts' else 240)
        while time.monotonic() < deadline:
            job = client.get('/api/state').json['job']
            if job['status'] in ('done', 'error', 'cancelled'):
                if job['status'] != 'done':
                    raise RuntimeError(job['message'])
                return job
            time.sleep(0.2)
        raise TimeoutError('Model integration check timed out')

    if not client.get('/api/state').json['engines'][args.engine]['ready']:
        if not args.download:
            raise SystemExit('First download the model in the UI, or pass --download for this test.')
        r = client.post('/api/setup', json={'engine': args.engine, 'accept_license': True})
        assert r.status_code == 202, r.json
        wait()
    text = 'Bir varmış, bir yokmuş… Küçük bir çocuk yıldızlara bakmış.\n\n“Koş!” diye seslenmiş arkadaşı. Yeni bir hikâye başlıyormuş.'
    if args.engine == 'xtts':
        text = 'Bir varmış, bir yokmuş. Uzak bir ormanda küçük bir çocuk yaşarmış.'
    voice = client.get('/api/state').json['voices'][args.engine][0]['id']
    started = time.monotonic()
    r = client.post('/api/generate', json={'text': text, 'engine': args.engine, 'voice': voice,
                                         'style': 'fairy', 'speed': 1, 'pause': 0.3, 'adaptive': True})
    assert r.status_code == 202, r.json
    job = wait()
    response = client.get(job['audio_url'])
    assert response.status_code == 200
    data = response.data
    response.close()
    with wave.open(io.BytesIO(data)) as wav:
        assert wav.getframerate() == (24000 if args.engine == 'xtts' else 22050)
        assert wav.getnchannels() == 1
        assert wav.getsampwidth() == 2
        duration = wav.getnframes() / wav.getframerate()
        frames = wav.readframes(wav.getnframes())
        assert duration > 2
        assert len(set(frames)) > 10, 'Audio must contain real speech, not silence'
    sample = root / 'data' / ('ornek-xtts.wav' if args.engine == 'xtts' else 'ornek-masal.wav')
    sample.write_bytes(data)
    print(json.dumps({'ok': True, 'engine': args.engine, 'duration_seconds': round(duration, 2), 'bytes': len(data),
                      'generation_seconds': round(time.monotonic() - started, 2), 'sample': str(sample)}, indent=2))


if __name__ == '__main__':
    main()

import importlib.util
from pathlib import Path
import tempfile
import unittest


class EngineTests(unittest.TestCase):
    def test_incomplete_model_is_not_ready(self):
        self.assertIsNotNone(importlib.util.find_spec('narrator.engines'), 'engine adapter missing')
        from narrator.engines import Engines
        with tempfile.TemporaryDirectory() as d:
            engine = Engines(Path(d))
            self.assertFalse(engine.status()['piper']['ready'])
            model = Path(d) / 'models' / 'tr_TR-dfki-medium.onnx'
            model.parent.mkdir(parents=True, exist_ok=True)
            model.write_bytes(b'broken model')
            self.assertFalse(engine.status()['piper']['ready'])
            self.assertFalse(engine.status()['xtts']['ready'])
            self.assertEqual(engine.voices('piper')[0]['id'], 'default')


if __name__ == '__main__':
    unittest.main()

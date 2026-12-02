import importlib.util
import io
import unittest
import wave


class StoryTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('narrator.story'), 'story planner missing')
        from narrator import story
        self.story = story

    def test_preserves_words_and_caps_long_sentences(self):
        text = 'Bir varmış, bir yokmuş… “Kim var orada?” diye sordu.\n\n' + 'orman ' * 150
        parts = self.story.plan(text, 'fairy', 1.0, 0.4, True)
        self.assertTrue(all(len(p.text) <= 220 for p in parts))
        self.assertEqual(' '.join(' '.join(p.text for p in parts).split()), ' '.join(text.split()))

    def test_exclamation_is_faster_than_fairy_baseline(self):
        a = self.story.plan('Sessiz bir geceydi. Koş!', 'fairy', 1.0, 0.4, True)
        self.assertGreater(a[1].speed, a[0].speed)
        b = self.story.plan('Sessiz bir geceydi. Koş!', 'fairy', 1.0, 0.4, False)
        self.assertEqual(b[0].speed, b[1].speed)

    def test_paragraph_has_longer_pause(self):
        a = self.story.plan('Bir gün.\n\nYeni bir gün.', 'documentary', 1.0, 0.3, True)
        self.assertGreater(a[0].pause, 0.3)

    def test_long_unbroken_word(self):
        a = self.story.plan('a' * 600, 'natural', 1, 0, False)
        self.assertEqual(''.join(p.text for p in a), 'a' * 600)
        self.assertTrue(all(len(p.text) <= 220 for p in a))


class AudioTests(unittest.TestCase):
    def test_pcm_concatenation_adds_silence(self):
        self.assertIsNotNone(importlib.util.find_spec('narrator.audio'), 'audio writer missing')
        from narrator.audio import write_wav
        result = io.BytesIO()
        write_wav(result, [(b'\x01\x00' * 100, 0.1), (b'\x01\x00' * 100, 0)], 1000)
        result.seek(0)
        with wave.open(result) as wav:
            self.assertEqual(wav.getnframes(), 300)
            self.assertEqual(wav.getsampwidth(), 2)
            self.assertEqual(wav.getnchannels(), 1)


if __name__ == '__main__':
    unittest.main()

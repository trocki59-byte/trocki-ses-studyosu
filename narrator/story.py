"""Conservative punctuation-based pacing; never rewrites story text."""
from dataclasses import dataclass
import re
import textwrap

STYLES = {'natural': (1.0, 1.0), 'fairy': (0.93, 1.3), 'documentary': (0.95, 1.15)}


@dataclass(frozen=True)
class Segment:
    text: str
    speed: float
    pause: float


def plan(text: str, style: str, speed: float, pause: float, adaptive: bool) -> list[Segment]:
    base, spacing = STYLES[style]
    result = []
    paragraphs = re.split(r'\n\s*\n', text.strip())
    for paragraph in paragraphs:
        sentences = re.split(r'(?<=[.!?…])(?=[\s”»\"])', paragraph)
        # Keep closing quotes with the preceding sentence.
        cleaned = []
        for sentence in sentences:
            if sentence and sentence[0] in '”»"' and cleaned:
                cleaned[-1] += sentence[0]
                sentence = sentence[1:]
            if sentence.strip():
                cleaned.append(' '.join(sentence.split()))
        start = len(result)
        for sentence in cleaned:
            factor = 1.07 if adaptive and '!' in sentence else 1.0
            if adaptive and ('…' in sentence or sentence.endswith('...')):
                factor *= 0.95
            chunks = textwrap.wrap(sentence, width=220, break_long_words=True, break_on_hyphens=False)
            for index, chunk in enumerate(chunks):
                delay = pause * spacing if index == len(chunks) - 1 else 0.06
                result.append(Segment(chunk, min(1.3, max(0.7, speed * base * factor)), delay))
        if adaptive and len(result) > start:
            last = result[-1]
            result[-1] = Segment(last.text, last.speed, last.pause * 1.6)
    if result:
        last = result[-1]
        result[-1] = Segment(last.text, last.speed, 0)
    return result

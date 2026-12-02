"""Stream PCM to a WAV, avoiding holding a complete story in RAM."""
import wave


def write_wav(destination, chunks, sample_rate: int):
    with wave.open(destination, 'wb') as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(sample_rate)
        for pcm, pause in chunks:
            out.writeframes(pcm)
            out.writeframes(b'\0\0' * round(sample_rate * pause))

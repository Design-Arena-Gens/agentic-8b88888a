import math
import os
import wave
from typing import Callable

SAMPLE_RATE = 44100
BASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'static', 'audio')


def ensure_directory() -> None:
    os.makedirs(BASE_DIR, exist_ok=True)


def write_wave(filename: str, duration: float, generator: Callable[[int], float]) -> None:
    total_samples = int(duration * SAMPLE_RATE)
    filepath = os.path.join(BASE_DIR, filename)
    with wave.open(filepath, 'wb') as wav_file:
        wav_file.setnchannels(2)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)

        frames = bytearray()
        for i in range(total_samples):
            sample_val = max(-1.0, min(1.0, generator(i)))
            sample_int = int(sample_val * 32767)
            frames.extend(sample_int.to_bytes(2, 'little', signed=True))
            frames.extend(sample_int.to_bytes(2, 'little', signed=True))

        wav_file.writeframes(frames)


def background_music_generator(sample_index: int) -> float:
    t = sample_index / SAMPLE_RATE
    # Soft chords with gentle arpeggios
    chord1 = math.sin(2 * math.pi * 220 * t)
    chord2 = math.sin(2 * math.pi * 277 * t + math.sin(t) * 0.5)
    chord3 = math.sin(2 * math.pi * 330 * t + math.sin(t * 0.5) * 0.9)
    arpeggio = math.sin(2 * math.pi * (110 + 20 * math.sin(t * 0.7)) * t * 2)
    envelope = 0.25 + 0.05 * math.sin(t * 0.8)
    return (chord1 + chord2 + chord3 + arpeggio) / 4 * envelope


def sparkle_effect_generator(sample_index: int) -> float:
    t = sample_index / SAMPLE_RATE
    base_freq = 800 + 1200 * (1 - t / 1.8)
    vibrato = math.sin(2 * math.pi * 7 * t) * 60
    signal = math.sin(2 * math.pi * (base_freq + vibrato) * t)
    envelope = max(0.0, 1 - t / 1.8)
    return signal * envelope * 0.5


def success_effect_generator(sample_index: int) -> float:
    t = sample_index / SAMPLE_RATE
    frequencies = [523.25, 659.25, 783.99]
    tone = sum(math.sin(2 * math.pi * freq * t) for freq in frequencies) / len(frequencies)
    envelope = 0.7 * math.exp(-3 * t)
    return tone * envelope


def main() -> None:
    ensure_directory()
    write_wave('background.wav', duration=55.0, generator=background_music_generator)
    write_wave('sparkle.wav', duration=1.8, generator=sparkle_effect_generator)
    write_wave('success.wav', duration=2.4, generator=success_effect_generator)


if __name__ == '__main__':
    main()

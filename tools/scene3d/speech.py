"""Offline 24 kHz PCM timing. The checked-in envelope contains no voice samples."""

import wave

import numpy as np
from contract import require
from gestures import ease

RATE = 24000


def envelope(path, count, fps):
    size = RATE // fps
    with wave.open(str(path), "rb") as w:
        require(
            w.getnchannels() == 1
            and w.getsampwidth() == 2
            and w.getframerate() == RATE,
            "expected mono 24 kHz PCM16",
        )
        length = w.getnframes()
        require(0 < length <= count * size, "clip outside turn")
        raw = w.readframes(length)
        require(len(raw) == length * 2, "truncated audio")
    samples = np.zeros(count * size, dtype="<i2")
    samples[:length] = np.frombuffer(raw, dtype="<i2")
    rms = np.sqrt(np.mean(samples.astype(float).reshape(count, size) ** 2, axis=1))
    require(rms.max() > 0, "empty recording")
    energy = np.clip((rms / rms.max() - 0.025) * 1.6, 0, 1)
    return samples, np.round(energy**0.5, 3).tolist()


def dialogue(plan, voices=None, output=None):
    size = RATE // plan["fps"]
    track = np.zeros(plan["greetingEnd"] * size, dtype="<i2")
    levels = {actor: {} for actor in plan["actors"]}
    for turn in plan["turns"]:
        speaker = turn["speaker"]
        start = turn["start"]
        count = turn["end"] - start + 1
        if voices:
            samples, turn["energy"] = envelope(
                voices / (speaker + ".wav"), count, plan["fps"]
            )
            track[(start - 1) * size : turn["end"] * size] = samples
        energy = turn["energy"]
        require(
            len(energy) == count and all(0 <= a <= 1 for a in energy),
            "invalid envelope",
        )
        for word, a, b in turn["syllables"]:
            for f in range(a, b + 1):
                amp = energy[f - start]
                # Vietnamese ô is rounded. The glide in ao/au narrows the mouth.
                close = (
                    ease(f, a + 0.45 * (b - a), b)
                    if word.endswith(("ao", "ào", "áu"))
                    else 0
                )
                width = 0.47 if word == "cô" else 1 - 0.57 * close
                height = 0.72 if word == "cô" else 1 - 0.53 * close
                levels[speaker][f] = (amp * width, amp * height)
    if voices and output:
        with wave.open(str(output), "wb") as w:
            w.setparams((1, 2, RATE, 0, "NONE", ""))
            w.writeframes(track.tobytes())
    return levels

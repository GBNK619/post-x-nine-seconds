#!/usr/bin/env python3
"""Synthesize the video's audio: a soft tick each countdown second, a low
drone underneath, and a lock thud + chord at t=10. 18 s, 48 kHz, 16-bit mono."""
import math
import wave

SR = 48000
DUR = 18.0
N = int(SR * DUR)

def tick(t):
    # short 1250 Hz blip decaying fast, once per second for t < 10
    if t >= 10:
        return 0.0
    phase = t % 1.0
    return 0.35 * math.sin(2 * math.pi * 1250 * t) * math.exp(-28 * phase)

def drone(t):
    return 0.05 * math.sin(2 * math.pi * 55 * t) + 0.03 * math.sin(2 * math.pi * 110 * t)

def lock(t):
    # thud + chord for 1.2 s after the lock at t=10
    if t < 10 or t > 11.2:
        return 0.0
    u = t - 10
    env = math.exp(-3.0 * u)
    return env * (0.5 * math.sin(2 * math.pi * 90 * t)
                  + 0.25 * math.sin(2 * math.pi * 220 * t)
                  + 0.18 * math.sin(2 * math.pi * 330 * t))

def fade(t):
    # fade out over the last 0.5 s
    if t > DUR - 0.5:
        return max(0.0, (DUR - t) / 0.5)
    return 1.0

samples = bytearray()
for i in range(N):
    t = i / SR
    v = (tick(t) + drone(t) + lock(t)) * fade(t)
    v = max(-1.0, min(1.0, v))
    samples += int(v * 32767).to_bytes(2, "little", signed=True)

with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(bytes(samples))
print("audio.wav written", N, "samples")

#!/usr/bin/env python3
"""Generates three tiny looped soundscapes for the home film, as Opus in Ogg.

one per place: Port Moresby (cicadas and wind), Lae (rain on roofing),
Daru (tide and birds). Each is synthesised here, is not a field recording, and
is under 150 KB. Sound is off by default and plays only after the visitor
presses the Sound control.
Run: python3 tools/make_sounds.py   (needs the av package)
"""
import math, os, random, struct, tempfile, wave
import av

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'src', 'assets', 'audio')
os.makedirs(OUT, exist_ok=True)
RATE = 24000
SECONDS = 14
N = RATE * SECONDS


def noise(seed):
    r = random.Random(seed)
    return [r.uniform(-1, 1) for _ in range(N)]


def lowpass(sig, a):
    out, y = [], 0.0
    for s in sig:
        y += a * (s - y)
        out.append(y)
    return out


def make_pom():
    r = noise(11)
    wind = lowpass(r, 0.02)
    out = []
    for i in range(N):
        t = i / RATE
        gust = 0.55 + 0.35 * math.sin(t * 0.45) + 0.2 * math.sin(t * 0.17)
        cic = 0.0
        if math.sin(t * 0.9) > -0.2:
            cic = 0.10 * math.sin(2 * math.pi * 4200 * t) * (0.6 + 0.4 * math.sin(t * 37))
            cic += 0.05 * math.sin(2 * math.pi * 5100 * t + 1.3) * (0.6 + 0.4 * math.sin(t * 41))
        out.append(wind[i] * 1.8 * gust + cic)
    return out


def make_lae():
    r = noise(23)
    rain = lowpass(r, 0.35)
    body = lowpass(r, 0.008)
    out = []
    for i in range(N):
        t = i / RATE
        swell = 0.75 + 0.25 * math.sin(t * 0.5)
        drop = 0.0
        if (i * 7919) % RATE < 30:
            drop = 0.5 * math.sin(2 * math.pi * 900 * t)
        out.append(rain[i] * 0.8 * swell + body[i] * 2.2 + drop)
    return out


def make_daru():
    r = noise(37)
    tide = lowpass(r, 0.012)
    out = []
    for i in range(N):
        t = i / RATE
        swell = 0.5 + 0.5 * math.sin(2 * math.pi * t / 7.0 - 1.2)
        v = tide[i] * 2.2 * (0.35 + 0.65 * swell)
        # two short gull-like calls per loop
        for start, f0, dur in ((2.2, 1700, 0.45), (8.6, 1950, 0.35)):
            dt = t - start
            if 0 <= dt < dur:
                env = math.sin(math.pi * dt / dur) ** 1.5
                f = f0 - 380 * dt / dur
                v += 0.10 * env * math.sin(2 * math.pi * f * dt + 2 * math.sin(2 * math.pi * 26 * dt))
        out.append(v)
    return out


def encode(sig, name):
    # fade the loop edges so the repeat is soft
    fade = RATE // 2
    for i in range(fade):
        g = i / fade
        sig[i] *= g
        sig[N - 1 - i] *= g
    pcm = b''.join(struct.pack('<h', max(-32767, min(32767, int(s * 9000)))) for s in sig)
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tf:
        tmp = tf.name
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(pcm)
    dst = os.path.join(OUT, name + '.ogg')
    inp = av.open(tmp)
    out = av.open(dst, 'w')
    st = out.add_stream('libopus', rate=RATE)
    st.bit_rate = 32000
    for fr in inp.decode(audio=0):
        fr.pts = None
        for pkt in st.encode(fr):
            out.mux(pkt)
    for pkt in st.encode(None):
        out.mux(pkt)
    out.close(); inp.close(); os.unlink(tmp)
    return os.path.getsize(dst)


for nm, fn in (('pom', make_pom), ('lae', make_lae), ('daru', make_daru)):
    sz = encode(fn(), nm)
    print(f'audio {nm}: {sz} bytes')

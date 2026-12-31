"""Writes the sounds as NewtonScript constants (unsigned 8-bit samples).   python3 tools/make_sounds.py > src/sounds.ns"""
import math, random
RATE = 11013.215; w = 2 * math.pi / RATE; rnd = random.Random(7)
def const(name, v):
    v = bytes(max(0, min(255, int(128 + x))) for x in v); v += b'\x80' * (-len(v) % 4); h = v.hex().upper()
    return ("DefConst('%s, {\n    sndFrameType: 'simpleSound,\n    samples: MakeBinaryFromHex(\n%s, 'samples),\n"
            "    samplingRate: 11013.215,\n    dataType: 1,\n    compressionType: 0\n});\n\n") % (name, '\n'.join('    "%s"' % h[i:i + 96] for i in range(0, len(h), 96)))
def tone(notes, n, amp=90):
    return [amp * min(1, i / 40) * (1 - i / n) ** 1.5 * (math.sin(i * w * f) + .3 * math.sin(i * w * f * 2.76) * (1 - i / n) ** 4) / 1.2 for f in notes for i in range(n)]
def thud(n, f, amp): return [amp * (1 - i / n) ** 2 * math.sin(i * w * f * (1 - .3 * i / n)) for i in range(n)]
def hiss(n, amp):
    out, y = [], 0
    for i in range(n): y += .5 * (rnd.uniform(-1, 1) - y); out.append(amp * math.sin(math.pi * i / n) * y)
    return out
print('// Sounds, made by tools/make_sounds.py\n')
def slide(n, f, g, amp):
    out, a = [], 0
    for i in range(n): a += w * (f + (g - f) * i / n); out.append(amp * math.sin(math.pi * i / n) ** .5 * (math.sin(a) + .4 * math.sin(2.01 * a)) / 1.4)
    return out
mix = lambda *l: [sum(x) for x in zip(*l)]
print(const('kRmStepSnd', thud(480, 300, 70)), end='')
print(const('kRmDieSnd', sum((thud(n, f, a) for n, f, a in ((420, 900, 80), (520, 780, 90), (640, 840, 70), (900, 700, 100))), [])), end='')
print(const('kRmCoinSnd', tone((1174.7, 1568), 1100, 70)), end='')
print(const('kRmPaySnd', tone((523.25, 392), 1200, 70)), end='')
print(const('kRmBuildSnd', thud(700, 420, 100) + thud(1100, 380, 110)), end='')
print(const('kRmCardSnd', hiss(1100, 150)), end='')
print(const('kRmDragonSnd', mix(slide(5200, 230, 70, 60), hiss(5200, 110))), end='')
print(const('kRmWinSnd', tone((440, 554.37, 659.26, 880, 1108.7), 1300)), end='')

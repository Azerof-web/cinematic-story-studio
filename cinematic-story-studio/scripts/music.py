"""Original score synthesized locally; structure follows the beats in align.json."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 44100
CHORDS = {"HOOK+PREMISE": [146.8, 174.6, 220.0], "CHARACTER": [146.8, 174.6, 207.7], "INCIDENT": [116.5, 146.8, 174.6],
          "DEVELOPMENT": [138.6, 164.8, 207.7], "ESCALATION": [146.8, 185.0, 220.0], "CLOSE": [146.8, 220.0, 293.7]}

def main(cfg):
    need_file(bpath(cfg, "align.json"), "run align.py first")
    a = json.load(open(bpath(cfg, "align.json"), encoding="utf-8"))
    chords = dict(CHORDS, **(cfg.get("chords") or {}))
    narr = a["duration"]; D = narr + END_SECONDS; N = int(SR * D)
    t = np.arange(N) / SR; rng = np.random.default_rng(7)
    filt = lambda x, f, kind: sosfilt(butter(2, f, kind, fs=SR, output="sos"), x)
    def add(buf, at, sig):
        i = max(0, int(at * SR)); j = min(N, i + len(sig))
        if j > i:
            buf[i:j] += sig[:j - i]
    starts = [0.0] + [b["start"] for b in a["beats"][1:]]
    edges = starts + [narr, D]
    names = [b["name"] for b in a["beats"]] + ["CLOSE"]
    drone = (0.5 * np.sin(2*np.pi*36.7*t) + 0.3 * np.sin(2*np.pi*55*t + 0.4) + 0.15 * np.sin(2*np.pi*73.4*t)) * (0.8 + 0.2*np.sin(2*np.pi*0.07*t))
    pad = np.zeros(N)
    for name, t0, t1 in zip(names, edges, edges[1:]):
        n = int((t1 - t0) * SR)
        if n < 10:
            continue
        r = min(int(2 * SR), n // 2); env = np.ones(n); env[:r] = np.linspace(0, 1, r); env[-r:] = np.linspace(1, 0, r)
        tt = t0 + np.arange(n) / SR
        add(pad, t0, sum(0.06 * np.sin(2*np.pi*(f + dt)*tt + rng.uniform(0, 6.28)) for f in chords[name] for dt in (-0.6, 0, 0.6)) * env)
    wind = filt(rng.standard_normal(N), [200, 1200], "band") * (0.5 + 0.5*np.sin(2*np.pi*0.05*t + 1)) * 0.05
    fx = np.zeros(N)
    for k, at in enumerate(starts + [narr]):
        amp = 1.0 if at == narr else 0.9 if k == 0 else 0.7
        tt = np.arange(int(2.2 * SR)) / SR
        add(fx, at, (np.sin(2*np.pi*(36 + 70*np.exp(-tt*6))*tt) * np.exp(-tt*2.2) * 0.9
                     + filt(rng.standard_normal(len(tt)), 900, "low") * np.exp(-tt*5) * 0.5) * amp)
    beat = {b["name"]: b for b in a["beats"]}
    for key in ("ESCALATION", "CLOSE"):
        if key in beat:
            end = beat[key]["start"]; r0 = max(0, end - 4); n = int((end - r0) * SR)
            if n > 100:
                sw = np.linspace(0, 1, n)
                add(fx, r0, filt(rng.standard_normal(n), [400, 3500], "band") * sw**2.2 * 0.22 + np.sin(2*np.pi*np.cumsum(110 + 330*sw)/SR) * sw**2 * 0.08)
    if "ESCALATION" in beat:
        at = beat["ESCALATION"]["start"]
        tt = np.arange(int(0.3 * SR)) / SR
        while at < beat["ESCALATION"]["end"]:
            for off, amp in ((0, 1.0), (0.22, 0.6)):
                add(fx, at + off, np.sin(2*np.pi*55*tt) * np.exp(-tt*18) * amp * 0.35)
            at += 1.0
    m = filt(drone*0.5 + pad*1.1 + wind + fx, 9000, "low")
    fo = int(1.5 * SR); m[-fo:] *= np.linspace(1, 0, fo)
    m = m / (np.max(np.abs(m)) + 1e-9) * 0.8
    wavfile.write(bpath(cfg, "music.wav"), SR, (np.stack([m, np.roll(m, 441) * 0.97], axis=1) * 32767).astype(np.int16))
    print(f"score {D:.2f} s written")

if __name__ == "__main__":
    main(load(sys.argv[1]))

"""Does a speech recogniser that expects Turkish (or Azerbaijani, for the voices kokoro and mms) write the English word down? python eval/understood.py models_folder voice [voice ...]"""
import json, random, sys, pathlib, collections; H = pathlib.Path(__file__).parent; sys.path.insert(0, str(H))
from concurrent.futures import ProcessPoolExecutor
import numpy as np; from listen import *; 
if __name__ == "__main__":
    M, voices = sys.argv[1], sys.argv[2:]; az = voices[0] in ("kokoro", "mms"); where = "voices_az" if az else "voices"; F = FRAMES_AZ if az else FRAMES; j = json.load(open(H.parent / ("site/words.az.json" if az else "site/words.json"), encoding="utf8")); S = dict((l.split(" ", 1) + [l])[:2] for k in ("both", "weak", "strong") for l in j[k].split("\n"))
    sets = {n: open(H / f"words/{n}.txt", encoding="utf8").read().split() for n in ("brands", "common", "rarer")}; sets = {n: [w for w in ws if w in S] for n, ws in sets.items()}
    P = [(name, w, s) for name, ws in sets.items() for w in ws for s in (w, S[w])]
    T = [F[(sum(map(ord, w)) + 3) % len(F)].format(s) for _, w, s in P]; order = sorted(range(len(P)), key=lambda i: (i % 2, i)); T = [T[i] for i in order]; P2 = [P[i] for i in order]
    for voice in voices:
        L = {m: Listener(f"{M}/{where}", None if az else voice, m) for m in ("asr",)}
        with ProcessPoolExecutor(6) as ex: au = [a for b in ex.map(say, [(f"{M}/{where}/{voice}.onnx", T[i:i + 30]) for i in range(0, len(T), 30)]) for a in b]
        for m, l in L.items():
            for t, a in zip(T, au): l.cache[t] = a.astype(np.float32) / 32768
            ok, err = l.words([(w, s) for _, w, s in P2], l.hear(T, "az" if az else "tr")); R = collections.defaultdict(list)
            for i, o, e in zip(order, ok, err): R[P[i][0], i % 2].append((o, e))
            for n in sets: a, b = np.mean(R[n, 0], 0), np.mean(R[n, 1], 0); print(f"voice {voice:18} listener {m:6} {n:36} n={len(sets[n])}  as written {a[0]:.0%}  respelled {b[0]:.0%}   letters wrong {a[1]:.0%} -> {b[1]:.0%}", flush=True)

"""Does a speech recogniser that expects Turkish write the English word down? python eval/understood.py models_folder voice [voice ...]"""
import json, random, sys, pathlib, collections; H = pathlib.Path(__file__).parent; sys.path.insert(0, str(H))
from concurrent.futures import ProcessPoolExecutor
import numpy as np; from listen import *; 
if __name__ == "__main__":
    M, voices = sys.argv[1], sys.argv[2:]; j = json.load(open(pathlib.Path(__file__).parent.parent / "site/words.json", encoding="utf8")); S = dict((l.split(" ", 1) + [l])[:2] for l in j["strong"].split("\n"))
    sets = {n: open(H / f"words/{n}.txt", encoding="utf8").read().split() for n in ("brands", "common", "rarer")}
    P = [(name, w, s) for name, ws in sets.items() for w in ws for s in (w, S[w])]
    T = [FRAMES[(sum(map(ord, w)) + 3) % len(FRAMES)].format(s) for _, w, s in P]; order = sorted(range(len(P)), key=lambda i: (i % 2, i)); T = [T[i] for i in order]; P2 = [P[i] for i in order]
    for voice in voices:
        L = {m: Listener(M + "/voices", voice, m) for m in ("asr",)}
        with ProcessPoolExecutor(8) as ex: au = [a for b in ex.map(say, [(f"{M}/voices/{voice}.onnx", T[i:i + 30]) for i in range(0, len(T), 30)]) for a in b]
        for m, l in L.items():
            for t, a in zip(T, au): l.cache[t] = a.astype(np.float32) / 32768
            ok, err = l.words([(w, s) for _, w, s in P2], l.hear(T)); R = collections.defaultdict(list)
            for i, o, e in zip(order, ok, err): R[P[i][0], i % 2].append((o, e))
            for n in sets: a, b = np.mean(R[n, 0], 0), np.mean(R[n, 1], 0); print(f"voice {voice:18} listener {m:6} {n:36} n={len(sets[n])}  as written {a[0]:.0%}  respelled {b[0]:.0%}   letters wrong {a[1]:.0%} -> {b[1]:.0%}", flush=True)

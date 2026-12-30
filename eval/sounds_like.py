"""No speech recogniser: is the voice's word closer in sound to an English voice saying that word than to the same voice saying 199 other words?
python eval/sounds_like.py models_folder voice   (kokoro and mms are the Azerbaijani voices)"""
import json, sys, pathlib; H = pathlib.Path(__file__).parent; sys.path.insert(0, str(H))
from concurrent.futures import ProcessPoolExecutor
import numpy as np, scipy.signal as sg; from scipy.fftpack import dct
B = 700 * (10 ** (np.linspace(0, 2840, 30) / 2595) - 1); FQ = np.fft.rfftfreq(512, 1 / 16000); M = np.array([np.maximum(0, np.minimum((FQ - B[i]) / (B[i + 1] - B[i]), (B[i + 2] - FQ) / (B[i + 2] - B[i + 1]))) for i in range(28)])
def feat(a):
    a = a.astype(float) / 32768; e = np.convolve(np.abs(a), np.ones(160) / 160, "same"); k = np.nonzero(e > e.max() * .04)[0]; a = a[k[0]:k[-1]]
    if len(a) < 1600: a = np.pad(a, 800)
    Z = np.abs(sg.stft(a, 16000, nperseg=400, noverlap=240, nfft=512)[2]) ** 2; c = dct(np.log(M @ Z + 1e-8), axis=0, norm="ortho")[1:13].T; c = (c - c.mean(0)) / (c.std(0) + 1e-6); return np.concatenate([c, np.gradient(c, axis=0) * 2], 1)[::2]
def dtw(A, B):
    D = np.sqrt(np.maximum(0, (A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None] - 2 * A @ B.T)); n, m = D.shape; C = np.full((n + 1, m + 1), 1e9); C[0, 0] = 0
    for s in range(2, n + m + 1):                                         # one anti-diagonal at a time
        i = np.arange(max(1, s - m), min(n, s - 1) + 1); j = s - i; C[i, j] = np.minimum(np.minimum(C[i - 1, j], C[i, j - 1]) + D[i - 1, j - 1], C[i - 1, j - 1] + 2 * D[i - 1, j - 1] * .8)
    return C[n, m] / (n + m)
def ranks(a): X, E = a; return [[int((np.array([dtw(x, e) for e in E]) < dtw(x, E[i])).sum()) for x in xs] for i, xs in X]
if __name__ == "__main__":
    from listen import say
    folder, voice = sys.argv[1:3]; az = voice in ("kokoro", "mms"); where = "voices_az" if az else "voices"; j = json.load(open(H.parent / ("site/words.az.json" if az else "site/words.json"), encoding="utf8")); S = dict((l.split(" ", 1) + [l])[:2] for k in ("both", "weak", "strong") for l in j[k].split("\n"))
    sets = {n: open(H / f"words/{n}.txt", encoding="utf8").read().split() for n in (sys.argv[3:] or ("brands", "common", "rarer"))}; sets = {n: [w for w in ws if w in S] for n, ws in sets.items()}
    with ProcessPoolExecutor(6) as ex:
        ch = lambda T, v: [a for b in ex.map(say, [(f"{folder}/voices/{v}.onnx", T[i:i + 20]) for i in range(0, len(T), 20)]) for a in b]
        for n, ws in sets.items():
            E = [feat(a) for a in ex.submit(say, (f"{folder}/voices/en_US-lessac-medium.onnx", ws)).result()]
            with ProcessPoolExecutor(6) as e2: T = [a for b in e2.map(say, [(f"{folder}/{where}/{voice}.onnx", (ws + [S[w] for w in ws])[i:i + 35]) for i in range(0, 2 * len(ws), 35)]) for a in b]
            X = [(i, (feat(T[i]), feat(T[i + len(ws)]))) for i in range(len(ws))]; r = np.array([y for b in ex.map(ranks, [(X[i:i + 10], E) for i in range(0, len(X), 10)]) for y in b])
            print(f"{voice}: {n:24} n={len(ws)}  closest is the right word: as written {np.mean(r[:, 0] == 0):.0%}, respelled {np.mean(r[:, 1] == 0):.0%};  in the first five: {np.mean(r[:, 0] < 5):.0%} -> {np.mean(r[:, 1] < 5):.0%}", flush=True)

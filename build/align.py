"""Which letters of an English word make which sounds: learned from the CMU pronouncing dictionary."""
import collections, math, pickle, re, sys

def load(words):
    freq = {}
    for line in open(f"{words}/en50k.txt", encoding="utf8"):
        w, n = line.split(); freq[w] = int(n)
    out = {}
    for line in open(f"{words}/cmudict.txt", encoding="utf8"):
        w, *p = line.split("#")[0].split()
        if re.fullmatch("[a-z]{2,}", w) and w in freq: out[w] = tuple(p)
    return out, freq

def best(word, phones, score):
    """Most likely split: every letter makes no, one or two sounds."""
    n, m = len(word), len(phones); T = [{} for _ in range(n + 1)]; T[0][0] = (0.0, None)
    for i, c in enumerate(word):
        for j, (s, _) in T[i].items():
            for k in range(3):
                if j + k > m: break
                v = s + score(c, phones[j:j + k])
                if j + k not in T[i + 1] or v > T[i + 1][j + k][0]: T[i + 1][j + k] = (v, j)
    if m not in T[n]: return None
    cut, j = [], m
    for i in range(n, 0, -1): k = T[i][j][1]; cut.append(phones[k:j]); j = k
    return cut[::-1]

def learn(lex, rounds=5):
    bare = {w: tuple(re.sub(r"\d", "", x) for x in p) for w, p in lex.items()}
    count = collections.Counter(); base = collections.Counter()
    for w, p in bare.items():
        for i, c in enumerate(w):
            j = round(i * len(p) / len(w))
            for q in range(max(0, j - 1), min(len(p), j + 2)): count[c, p[q:q + 1]] += 1; base[c] += 1
    for r in range(rounds):
        def score(c, x):
            if len(x) == 2: v = count[c, x] + .02 if r > 1 else .02
            elif not x: v = count[c, x] + base[c] * .04 + .1
            else: v = count[c, x] + .1
            return math.log(v / (base[c] + 10))
        cuts = {w: best(w, p, score) for w, p in bare.items()}; count.clear(); base.clear()
        for w, c in cuts.items():
            for a, x in zip(w, c or ()): count[a, x] += 1; base[a] += 1
    out = {}
    for w, c in cuts.items():
        if c is None: continue
        j, full = 0, []
        for x in c: full.append(lex[w][j:j + len(x)]); j += len(x)
        out[w] = full
    return out

if __name__ == "__main__":
    lex, freq = load(sys.argv[1]); a = learn(lex); pickle.dump((a, freq), open(sys.argv[2], "wb"))
    print(len(lex), "words,", len(a), "aligned")
    for w in "meeting deadline feedback knight microsoft phone through update machine stephen laptop online queue box cashback".split():
        if w in a: print(w, " ".join(c + ":" + "+".join(x) for c, x in zip(w, a[w])))

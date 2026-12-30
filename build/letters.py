"""Guesses the sound of a word in no list: a letter given its neighbours."""
import collections, re
from respell import respell, TR

def table(use, A, o=TR):
    T = collections.defaultdict(collections.Counter)
    for w in use:
        x = "  " + w + "  "
        for i, c in enumerate(respell(w, A[w], o)):
            for a, b in ((0, 0), (0, 1), (1, 0), (1, 1), (1, 2), (2, 1), (2, 2)): T[x[i + 2 - a:i + 3 + b] + "|" + str(a)][c] += 1
    G = {}
    for k in sorted(T, key=len):
        c, n = T[k].most_common(1)[0]; s, a = k.split("|"); a = int(a); b = len(s) - a - 1
        up = next((G[u] for u in ([s[1:] + f"|{a - 1}"] if a and a >= b else []) + ([s[:-1] + f"|{a}"] if b else []) + ([s[1:] + f"|{a - 1}"] if a else []) if u in G), None)
        if n < 4 and len(s) > 1: continue
        if c != up or len(s) == 1: G[k] = c
    return G
def guess(w, G):
    x = "  " + w + "  "; o = ""
    for i in range(len(w)):
        for a, b in ((2, 2), (2, 1), (1, 2), (1, 1), (1, 0), (0, 1), (0, 0)):
            c = G.get(x[i + 2 - a:i + 3 + b] + "|" + str(a))
            if c is not None: o += c; break
    return re.sub(r"([^aeəıioöuü])\1", r"\1", o)

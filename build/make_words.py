"""Builds site/words.json: which words are English and how a Turkish voice should be given them."""
import collections, json, pickle, re, sys, pathlib
from respell import respell
repo = pathlib.Path(__file__).parent.parent; _, align, det, tr_ = sys.argv
A, f = pickle.load(open(align, "rb")); Z, D = pickle.load(open(det, "rb")); tr, S, _ = pickle.load(open(tr_, "rb"))
lines = lambda n: [l.split("#")[0].split() for l in open(repo / "build" / n, encoding="utf8") if l.split("#")[0].strip()]
no = {w for l in lines("not_english.txt") for w in l}; brands = {l[0]: "".join(l[1:]) for l in lines("brands.txt")}; checked = {w for l in lines("turkish_words.txt") for w in l} if (repo / "build/turkish_words.txt").exists() else set()   # from check_turkish.py
caps = {l[0]: l[1] for l in lines("caps.txt")}
loans = set("brownie checkup cheesecake firewall flashback food freelance freelancer hacker hashtag light macintosh milkshake noodle notebook outlook peeling playback reel reels scooter squat sticker waffle workshop online offline show rock jazz web mail email design designer trend trendy brand fan feedback shop chat game team leader manager business update link blogger vlogger spoiler influencer spam server hosting router laptop desktop mouse joystick gamer stream streamer twitter meeting deadline workshop boss cool nice love baby happy party weekend black white blue green red gold silver king queen star world home page phone call center street club house fast fresh smart cloud data code coach coaching throne story marketing stories".split())
Z = Z - loans; E = sum(f.values()); per = lambda w: tr.get(w, 0) / S * 1e6
def kind(w):
    lm, r = D[w]
    if w in no: return None
    if w in Z: return "both" if f[w] / E * 1e6 > 40 else None
    if len(w) < 3: return "weak" if f[w] / E * 1e6 > 300 and r > .3 else None
    if len(w) == 3: return "strong" if r > .8 or w in loans else ("weak" if f[w] / E * 1e6 > 40 else None)
    if w in loans: return "strong"
    if r < -1.2: return "strong" if per(w) > 1.5 else None          # names seen often in Turkish text were read one by one
    if lm < -.1 and r < .5 and .15 < per(w) < 1.5: return None        # looks Turkish, too rare to have been checked
    return "strong"
out = {"strong": {}, "weak": {}, "both": {}}
for w in A:
    k = None if w in checked else kind(w)
    if k: out[k][w] = "".join(respell(w, A[w]))
out["strong"].update(brands)
for w in list(out["both"]):
    if w in brands: del out["both"][w]

# letter by letter guess for words that are in no list: the sound of a letter given its neighbours
def table(use):
    T = collections.defaultdict(collections.Counter)
    for w in use:
        x = "  " + w + "  "
        for i, c in enumerate(respell(w, A[w])):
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
    return re.sub(r"([^aeıioöuü])\1", r"\1", o)
if __name__ == "__main__":
    sys.path.append(str(repo / "eval")); from listen import dist
    V = sorted(w for w in A if len(w) > 3); hold = V[::10]; g = table([w for w in V if w not in set(hold)]); e = [dist("".join(respell(w, A[w])), guess(w, g)) / len(w) for w in hold]
    print("guessing unlisted words: %d rules, %.1f%% of letters wrong, %.0f%% of words exactly like the dictionary" % (len(g), 100 * sum(e) / len(e), 100 * sum(x == 0 for x in e) / len(e)))
    # Turkish words that look like an English word with a Turkish ending
    suf = re.compile(open(repo / "site/endings.txt", encoding="utf8").read().strip()); stop = []
    for w, n in tr.items():
        if n < 4 or w in out["strong"] or not re.fullmatch("[a-zçğıöşü]{5,}", w): continue
        for i in range(len(w) - 1, 3, -1):
            if w[:i] in out["strong"] and suf.fullmatch(w[i:]): stop.append((n, w, w[:i])); break
    stop.sort(reverse=True)
    keep = loans | set(brands) | set("klingon droid autobot burger bowling hulk muffin simpson spartan zombie rapper".split()); skip = checked | {w for n, w, s in stop if s not in keep} | {w for w in Z if w.endswith("s") and w[:-1] in out["strong"] and w not in out["strong"]}
    common = [w for w in out["both"] if per(w) > 150]          # everyday Turkish words: ben, son, can
    pack = lambda d: "\n".join(w if w == s else w + " " + s for w, s in sorted(d.items()))
    G = table(V); json.dump(dict(strong=pack(out["strong"]), weak=pack(out["weak"]), both=pack(out["both"]), caps=pack(caps), common=" ".join(sorted(common)), turkish=" ".join(sorted(skip)), endings=suf.pattern, rules="\n".join(k + "=" + v for k, v in G.items())), open(repo / "site/words.json", "w", encoding="utf8", newline="\n"), ensure_ascii=False)
    print({k: len(v) for k, v in out.items()}, (repo / "site/words.json").stat().st_size // 1024, "KB")

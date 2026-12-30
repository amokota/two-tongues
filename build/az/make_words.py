"""Builds site/words.az.json. python build/az/make_words.py align.pkl folder_with_dict.parquet_and_freq.parquet"""
import collections, json, math, pickle, re, sys, pathlib, pyarrow.parquet as pq
H = pathlib.Path(__file__).parent; sys.path[:0] = [str(H.parent), str(H.parent.parent / "eval")]; from respell import respell, AZ; from letters import table
EVERYDAY = set("on can it at an as do ad son ay al".split())
low = lambda w: w.replace("İ", "i").replace("I", "ı").lower(); lines = lambda n: [l.split("#")[0].split() for l in open(H / n, encoding="utf8") if l.split("#")[0].strip()]; flat = lambda n: {w for l in lines(n) for w in l} if (H / n).exists() else set()
def lists(folder):
    "words of the spelling dictionary, and how often each word stands in Azerbaijani text"
    d = {low(w) for w in pq.read_table(f"{folder}/dict.parquet").column(0).to_pylist()}; t = pq.read_table(f"{folder}/freq.parquet"); f = collections.Counter()
    for w, n in zip(*[c.to_pylist() for c in t.columns]): f[low(w)] += n
    return d | {p for w in d for p in w.split() if len(p) > 2}, f
if __name__ == "__main__":
    A, en = pickle.load(open(sys.argv[1], "rb")); Z, f = lists(sys.argv[2]); E, N = sum(en.values()), sum(f.values()); per = lambda w: f[w] / N * 1e6; epm = lambda w: en[w] / E * 1e6; r = lambda w: math.log10((en[w] + 1) / E / ((f[w] + 1) / N))
    no = {w for l in open(H.parent / "not_english.txt", encoding="utf8") if l[0] != "#" for w in l.split()} | flat("not_english.txt") | flat("azerbaijani_words.txt"); no_stem = {"her", "the", "lap"}; yes, brands, caps = flat("english.txt"), {l[0]: l[1] for l in lines("brands.txt")}, {l[0]: l[1] for l in lines("caps.txt")}; end = (H / "endings.txt").read_text(encoding="utf8").strip()
    def kind(w):
        if w in yes: return "strong"
        if w in Z: return "both" if epm(w) > 40 else None                                  # the dictionary spells borrowed words as they are said
        if w in no: return None
        if len(w) < 3: return "weak" if epm(w) > 300 and r(w) > .3 else None
        if len(w) == 3: return "strong" if r(w) > .8 else "weak" if epm(w) > 40 else None
        return None if f[w] and r(w) < .75 else "strong"                                                                              # names and places seen often in Azerbaijani: Vladimir, Istanbul
    out = dict(strong={}, weak={}, both={})
    for w in A:
        if k := kind(w): out[k][w] = "".join(respell(w, A[w], AZ))
    out["strong"].update(brands); out["both"] = {w: s for w, s in out["both"].items() if w not in brands}
    pack = lambda d: "\n".join(w if w == s else w + " " + s for w, s in sorted(d.items())); suf = re.compile(end)
    skip = flat("azerbaijani_words.txt") | {w for w in Z if w.endswith("s") and w[:-1] in out["strong"] and w not in out["strong"]}
    # dictionary words that, with an ending, look like an English word with an ending: sol + dakı, sold + akı
    S = set(out["strong"]) - set(brands); starts = {s[:i] for s in S for i in range(max(3, len(s) - 3), len(s))}; near = {z for z in Z if re.fullmatch("[a-zıöüçşğə]{3,}", z) and z not in S and z not in no_stem and (z in starts or any(z[:i] in S for i in range(max(4, len(z) - 3), len(z))))}
    p = H.parent.parent / "site/words.az.json"; json.dump(dict(lang="az", strong=pack(out["strong"]), weak=pack(out["weak"]), both=pack(out["both"]), caps=pack(caps), common=" ".join(sorted(w for w in out["both"] if per(w) > 150 or w in EVERYDAY)), turkish=" ".join(sorted(skip - set(out["strong"]))), endings=end, stems=" ".join(sorted((near | flat("stems.txt")) - no_stem - set(brands))), rules="\n".join(k + "=" + v for k, v in table(sorted(w for w in A if len(w) > 3), A, AZ).items())), open(p, "w", encoding="utf8", newline="\n"), ensure_ascii=False)
    print({k: len(v) for k, v in out.items()}, len(skip), "left alone", p.stat().st_size // 1024, "KB")

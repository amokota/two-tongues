"""Runs the finished engine over Azerbaijani words; what it would change goes into azerbaijani_words.txt, unless it is really English.
python build/az/check.py folder_with_dict.parquet_and_freq.parquet"""
import json, re, sys, pathlib
H = pathlib.Path(__file__).parent; sys.path[:0] = [str(H), str(H.parent.parent / "eval")]; from make_words import lists, flat; from find import run
Z, f = lists(sys.argv[1]); p = H / "azerbaijani_words.txt"; old = flat("azerbaijani_words.txt"); keep = flat("english.txt") | flat("english_with_endings.txt") | {l.split(" ")[0] for l in open(H / "brands.txt", encoding="utf8")}
strong = {l.split(" ")[0] for l in json.load(open(H.parent.parent / "site/words.az.json", encoding="utf8"))["strong"].split("\n")}
V = [w for w in sorted(Z | {w for w in f if f[w] > 600}) if re.fullmatch("[a-zçğıöşüə]{3,}", w)]
R = run([w + " ." for w in V], "az"); hit = {w: r["words"][0]["to"] for w, r in zip(V, R) if r["words"]}
d = {w for w in hit if w in Z and w not in strong}; forms = {w for w in hit if w not in Z and w not in strong and not any(w.startswith(k) for k in keep if len(k) > 4)}
if "--show" in sys.argv:
    for n, s in (("dictionary", d), ("forms", forms)): print(f"\n== {n} {len(s)}:", " ".join(sorted(s, key=lambda w: -f[w])[:int(sys.argv[-1])]))
else:
    # the same words with endings: metod + um
    H4 = dict(zip("aıouəieöü", "ııuuiiiüü")); add = lambda w, e, v: w + e.replace("I", H4[v]).replace("A", "a" if v in "aıou" else "ə")
    T = [(w, add(w, e, [c for c in w if c in H4][-1])) for w in V if w in Z and w not in strong and re.search("[aıouəieöü]", w) for e in ("lAr", "Im", "dA", "In")]
    # verb forms (san + dım) and nouns that lose a vowel (burun, burn + umuza)
    last = lambda s: [c for c in s if c in H4][-1]; verbs = {w[:-3] for w in Z if re.fullmatch("[a-zçğıöşüə]+(maq|mək)", w) and re.search("[aıouəieöü]", w[:-3])}
    F = {add(v, e, last(v)) for v in verbs for e in ("dI", "dIm", "dIn", "dIq", "dInIz", "dIlAr", "mIş", "mIşAm", "Ir", "IrAm", "Ar", "ArAm", "sA", "sAm", "sAn", "AsAn", "AsInIz", "Im", "In", "Aq", "mAdI", "mAz", "An", "AcAq")}
    N = {(w[:-2] + w[-1], w) for w in Z if re.fullmatch(".*[aıouəieöü][bcçdfgğhxjkqlmnprsştvyz][ıiuü][bcçdfgğhxjkqlmnprsştvyz]", w)}; F2 = {add(s, e, last(w)): s for s, w in N for e in ("I", "A", "In", "Im", "ImIzA", "IndA")}
    V2 = sorted((F | set(F2)) - set(V)); hv = [w for w, r in zip(V2, run([w + " ." for w in V2], "az")) if r["words"] and w not in strong]; drop = {F2[w] for w in hv if w in F2}; vb = {w for w in hv if w not in F2}; print(len(V2), "verb and noun forms tried,", len(vb), "would have been changed")          # drop holds mostly non-words; burn(umuza) is the real one
    q = H / "stems.txt"; st = flat("stems.txt") | {"burn"} & drop | {w for (w, t), r in zip(T, run([t + " ." for _, t in T], "az")) if r["words"]}; q.write_text("\n".join(sorted(st)) + "\n", encoding="utf8", newline="\n"); print(len(st), "stems")
    p.write_text("\n".join(sorted(old | d | forms | vb)) + "\n", encoding="utf8", newline="\n"); print(len(V), "words tried,", len(d), "and", len(forms), "would have been changed")

"""Does it find the English words, and leave the Turkish ones alone? Files mark English words with {braces}."""
import json, re, subprocess, sys, pathlib
repo = pathlib.Path(__file__).parent.parent
def run(texts, lang="tr"): return json.loads(subprocess.run(["node", str(repo / "say.mjs"), "--json"] + ["--az"] * (lang == "az"), input=json.dumps(texts), capture_output=True, text=True, encoding="utf8", check=True).stdout)
def score(lines, show=True, lang="tr"):
    clean, gold = [], []
    for l in lines:
        t, spans, p = "", [], 0
        for m in re.finditer(r"\{(.+?)\}", l):
            t += l[p:m.start()]; s = len(t); t += m[1]; p = m.end()
            for w in re.finditer(r"[^\s]+", m[1]): spans.append((s + w.start(), s + w.end()))
        clean.append(t + l[p:]); gold.append(spans)
    tp = fn = fp = same = 0; bad = []
    for t, g, r in zip(clean, gold, run(clean, lang)):
        got = [(w["at"], w["end"]) for w in r["words"]]
        for a, b in g:
            if any(x < b and y > a for x, y in got): tp += 1
            else: fn += 1; bad.append(("missed", t[a:b], t[:60]))
        for w in r["words"]:
            if not any(w["at"] < b and w["end"] > a for a, b in g): fp += 1; bad.append(("wrong", w["from"] + " -> " + w["to"], t[:60]))
    n = sum(len(t.split()) for t in clean) - tp - fn
    if show: [print(*b) for b in bad]
    print(f"found {tp} of {tp + fn} English words; {fp} of {n} other words changed by mistake"); return tp, fn, fp, n
if __name__ == "__main__": score([l.rstrip("\n") for l in open(sys.argv[1], encoding="utf8") if l.strip()], lang="az" if "_az" in sys.argv[1] else "tr")

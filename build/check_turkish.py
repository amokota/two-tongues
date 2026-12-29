"""Runs the finished engine over Turkish words, bare and with endings; what it would change goes into turkish_words.txt.
python build/check_turkish.py det.pkl tr.pkl"""
import json, pickle, re, sys, pathlib
repo = pathlib.Path(__file__).parent.parent; sys.path.append(str(repo / "eval")); from find import run
KEEP = set("star data mail burger nice light waffle fan hacker latte android milkshake scooter laptop center mortgage link food fast mouse brownie story chat selfie cheesecake macintosh softball spoiler pitbull trend fitness noodle bungee server hashtag bitcoin smoothie cupcake catering billboard notebook flashback reel podcast cosplay emoji playback firewall sticker fastfood blogger self peeling squat workshop anchorman gamer bestseller checkup tweetle tweetlemek outlook freelancer marketing freelance startup trekking ghosting retweetle phishing blockchain ghostla linkle mobbing web site hacklemek reels".split())
Z = {w for w in pickle.load(open(sys.argv[1], "rb"))[0] if len(w) > 2 and w not in KEEP}; tr = pickle.load(open(sys.argv[2], "rb"))[0]; f = repo / "build/turkish_words.txt"; old = set(f.read_text(encoding="utf8").split()) if f.exists() else set()
new = {w for w, r in zip(sorted(Z), run([w + " ." for w in sorted(Z)])) if r["words"]}
j = json.load(open(repo / "site/words.json", encoding="utf8")); end = re.compile(j["endings"]); strong = {l.split(" ")[0] for l in j["strong"].split("\n")}
V = [w for w, n in tr.items() if n > 5 and len(w) > 4 and w not in strong and w not in Z and re.fullmatch("[a-zçğıöşü]+", w)]
forms = {w for w, r in zip(V, run([w + " ." for w in V])) if r["words"] and any(w[:i] in Z and w[:i] not in strong and end.fullmatch(w[i:]) for i in range(3, len(w)))}
f.write_text("\n".join(sorted(old | new | forms)) + "\n", encoding="utf8"); print(len(Z), "words and", len(V), "forms:", len(new), "and", len(forms), "would have been changed", " ".join(sorted(forms, key=lambda w: -tr[w])[:80]))

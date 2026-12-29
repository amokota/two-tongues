"""python -m pytest: runs the browser code in Node."""
import json, subprocess, sys, pathlib, pytest
ROOT = pathlib.Path(__file__).parents[1]; sys.path.insert(0, str(ROOT / "eval")); from find import run, score
def one(t): return run([t])[0]["text"]
def opts(t, code): r = subprocess.run(["node", "--input-type=module", "-e", f'import {{ load, prepare }} from "{(ROOT / "site/core.js").as_uri()}"; import {{ readFileSync }} from "node:fs"; const D = load(JSON.parse(readFileSync({json.dumps(str(ROOT / "site/words.json"))}, "utf8"))); process.stdout.write(prepare({json.dumps(t)}, D, {code}).text)'], capture_output=True, text=True, encoding="utf8", check=True); return r.stdout
@pytest.mark.parametrize("text", ["Ben sana on kere söyledim, son otobüs geldi.", "Can ile Aslan parkta top oynadı.", "Trende listeye baktı.", "Polis kale önünde bekliyor.", "İSTANBUL'DA IŞIKLAR SÖNDÜ.", "", "   ", "1 2 3 ... !?", "Ağır ağır çıkacaksın bu merdivenlerden."])
def test_turkish_is_left_alone(text): assert one(text) == text
def test_words_that_exist_in_both_languages_need_an_english_neighbour(): assert one("Kara kale of dedi.") == "Kara kale of dedi." and one("Game of Thrones") != "Game of Thrones" and " of " not in one("Game of Thrones")
def test_endings_stay(): assert one("Yeni laptopumu aldım.").endswith("umu aldım.") and one("Netflix'te izledim.") == "Netfliks'te izledim." and one("WhatsApp'tan yaz.") == "Vatsap'tan yaz."
def test_everything_else_is_untouched():
    t = "Bak:  (meeting)\n\n\t“Netflix” – %50, a@b.com, https://google.com/mail?x=1 www.youtube.com 😀 ok"; r = run([t])[0]; out, p = "", 0
    for w in r["words"]: out += t[p:w["at"]] + w["to"]; p = w["end"]
    assert out + t[p:] == r["text"] and "a@b.com, https://google.com/mail?x=1 www.youtube.com 😀" in r["text"] and {w["from"] for w in r["words"]} >= {"meeting", "Netflix"}
def test_positions():
    t = "Bugün meeting var, Facebook'a yaz."; r = run([t])[0]
    for w in r["words"]: assert t[w["at"]:w["end"]] == w["from"] and r["text"][w["start"]:w["start"] + len(w["to"])] == w["to"]
def test_capital_stays_capital(): assert one("Facebook açıldı.")[0].isupper()
def test_letters_said_one_by_one(): assert one("CEO geldi, USB nerede?") == "Siiyo geldi, Yuesbi nerede?"
def test_two_words_written_together(): assert one("snowboarding") != "snowboarding"
def test_user_choices(): assert opts("Bugün meeting var.", 'new Object({ keep: new Set(["meeting"]) })') == "Bugün meeting var." and opts("Bugün meeting var.", 'new Object({ own: new Map([["meeting", "miting"]]) })') == "Bugün miting var."
def test_only_turkish_letters_come_out():
    j = json.load(open(ROOT / "site/words.json", encoding="utf8")); bad = [l for k in ("strong", "weak", "both") for l in j[k].split("\n") if " " in l and set(l.split(" ")[1]) - set("abcçdefgğhıijklmnoöprsştuüvyz")]; assert not bad, bad[:5]
def test_sentences(capsys):
    for f in (ROOT / "eval/sentences").glob("*.txt"): tp, fn, fp, n = score([l for l in open(f, encoding="utf8").read().split("\n") if l.strip()], show=False); assert tp / (tp + fn) > .94 and fp == 0
def test_long_text_is_fast():
    import time; t = "Yarın meeting var, laptopunu getir. " * 3000; a = time.time(); run([t]); assert time.time() - a < 5

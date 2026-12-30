"""The same engine with the Azerbaijani word list."""
import json, pytest
from test_core import ROOT, run, score
def one(t): return run([t], "az")[0]["text"]
@pytest.mark.parametrize("text", ["Mən sənə on dəfə dedim, son avtobus gəldi.", "Onun atı və iti var, amma pişiyi yoxdur.", "Bu gün hava çox gözəldir, gəl parka gedək.", "Noutbuk aldım, onlayn dərsə girdim.", "Qaradağ-dan yaz.", "BAKIDA İŞIQLAR SÖNDÜ.", "", "1 2 3 ... !?"])
def test_azerbaijani_is_left_alone(text): assert one(text) == text
def test_the_a_in_laptop_has_its_own_letter(): assert one("Yeni laptop aldım.") == "Yeni ləptop aldım."
def test_hard_g_is_q(): assert "q" in one("Bu blog yaxşıdır.") and "g" not in one("Google açıldı.").split()[0].lower()
def test_endings_with_a_hyphen_an_apostrophe_or_nothing():
    for e in ("-də", "'də", "’də"): assert one(f"Netflix{e} izlədim.") == f"Netfliks{e} izlədim."
    assert one("Laptopumu aldım.") == "Ləptopumu aldım."
def test_words_in_both_languages_need_an_english_neighbour(): assert one("Bir at gəldi.") == "Bir at gəldi." and " of " not in one("Game of Thrones izlədim.")
def test_endings_that_look_like_an_english_word(): assert one("Soldakı ev, burnumuza, metodumuz.") == "Soldakı ev, burnumuza, metodumuz."
def test_only_azerbaijani_letters_come_out():
    j = json.load(open(ROOT / "site/words.az.json", encoding="utf8")); bad = [l for k in ("strong", "weak", "both", "caps") for l in j[k].split("\n") if " " in l and set(l.split(" ")[1]) - set("abcçdeəfgğhxıijkqlmnoöprsştuüvyz")]; assert not bad, bad[:5]
def test_sentences():
    for f in (ROOT / "eval/sentences_az").glob("*.txt"): tp, fn, fp, n = score([l for l in open(f, encoding="utf8").read().split("\n") if l.strip()], show=False, lang="az"); assert tp / (tp + fn) > .9 and fp == 0
def test_names_of_people_and_places(): t = "Mirza, Emil, Raul, Ramin, Sona, Elman və Turan Bakıda, Bravoda, Qubada idi."; assert one(t) == t
def test_an_unlisted_name_keeps_its_ending(): assert one("Qwixxlar burada, Woltda da var.").split()[0].endswith("lar") and "Voltda" in one("Woltda da var.")

# Two Tongues

**A Turkish or Azerbaijani voice that can say "Game of Thrones".**

Turkish text-to-speech reads English words with Turkish letters, so *feedback* comes out as "feh-ed-back" and *deadline* as "deh-ad-lee-neh". Two Tongues finds the English words in a Turkish text and respells them (*fiidbek*, *dedlayn*). Give the result to any Turkish voice: nothing in the voice has to change. The same program does it for Azerbaijani (*fidbək*, *dedlayn*).

![The page with Azerbaijani chosen: your text on the left, the text for the voice on the right](docs/screenshot.jpg)

    in:   Game of Thrones dizisini Netflix'te izledim, laptopumun touchpad'i bozuk.
    out:  Geym av Trovnz dizisini Netfliks'te izledim, leptopumun taçped'i bozuk.

    in:   Game of Thrones serialını Netflix-də izlədim, laptopumun touchpad-i işləmir.
    out:  Qeym av Trounz serialını Netfliks-də izlədim, ləptopumun taçpəd-i işləmir.

Türkçe kısa özet: Türkçe seslendirme programları İngilizce kelimeleri yanlış okur. Bu araç İngilizce kelimeleri bulur ve Türkçe sesin doğru okuyacağı biçimde yazar.

Azərbaycanca qısa: səsləndirmə proqramları ingilis sözlərini səhv oxuyur. Bu alət ingilis sözlərini tapır və Azərbaycan səsinin düzgün oxuyacağı şəkildə yazır.

## Why

Turkish office talk, product names, series and game titles are full of English. Voices that switch language exist, but they are the large paid ones; small, cheap and offline Turkish voices do not. Respelling costs nothing and works with all of them.

## Run it

The page needs no server program, no key and no install. Browsers only load its files over http, so start any small web server:

    python -m http.server 8000 --directory site

Open http://localhost:8000. Your text stays in the browser. From the command line or your own code (Node 18 or newer):

    node say.mjs "Yarınki meeting için feedback bekliyorum."
    node say.mjs --az "Sabahkı meeting üçün feedback gözləyirəm."

```js
import { load, prepare } from "./site/core.js";
const { text, words } = prepare("Bugün meeting var.", load(wordsJson));   // words: what was changed, and where; words.az.json for Azerbaijani
```

## How it works

1. **Is it English?** 36,651 words from the CMU Pronouncing Dictionary that Turkish does not use. A Turkish ending may follow: *laptopumuzdan* is *laptop* + *umuzdan*. 36,689 Turkish dictionary words and 446,448 forms from subtitles were run through the finished program; whatever it would have changed by mistake is on a stop list.
2. **Words that exist in both languages** (*of*, *on*, *son*, *can*, *her*) count as English only next to a sure English word, so *Game of Thrones* changes and *Bu kadar of çekme* does not.
3. **Respelling.** The dictionary gives sounds. Each sound is tied to the letters that make it, so a silent letter disappears and Turkish letters replace the rest: *ee* becomes *ii*, *sh* becomes *ş*, the weak vowel in *about* becomes *ı*.
4. **Words in no dictionary** are put together from known ones (*touch* + *pad*) or, if they contain letters Turkish never writes, guessed letter by letter. The page marks guesses with a dotted line.

## What is different in Azerbaijani

- It has a letter for the *a* in *laptop* (**ə**: *ləptop*), and its hard g is **q** (*Google*, *Quqıl*).
- Endings are also tied on with a hyphen: *Netflix-də*, *link-ini*.
- Borrowed words are often written as they sound (*noutbuk*, *onlayn*, *marketinq*). They are in the spelling dictionary and stay as they are.
- 126,817 dictionary words and common forms, and 272,367 verb and noun forms made from the dictionary, were run through the finished program. That is how it learnt to leave *soldu* (faded, not *sold* + *u*) and *burnumuza* (to our nose, not *burn* + *umuza*) alone.

## How accurate: Turkish

**Finding the words.** I wrote two sets of sentences for the test. On first contact it found 127 of 135 English words and changed 2 of 554 Turkish words by mistake. The mistakes were then fixed, so today's score on the same sentences (132 of 135, none by mistake) is no longer a blind test.

**Does it sound more English?** 500 words that played no part in choosing the rules, read by a Turkish voice and compared by sound alone with an English voice saying all the words of the group. "Closest" means the right word was the nearest of all.

| Voice "Cem" | closest: as written | closest: respelled | in first five: as written | in first five: respelled |
|---|---|---|---|---|
| 100 brands and tech words (spelled by hand) | 8% | **23%** | 29% | 42% |
| 200 common English words | 3% | **14%** | 9% | 28% |
| 200 rarer English words | 6% | **21%** | 22% | 41% |

**Does a listener write the word down?** A speech recogniser that expects Turkish heard the same words inside Turkish sentences (another voice, tr-xlow):

| | as written | respelled |
|---|---|---|
| brands and tech words | 48% | **81%** |
| common English words | 17% | **33%** |
| rarer English words | 16% | **21%** |

A much smaller recogniser, tried once with an earlier version, gained only on brands (21% to 39%) and nothing on rarer words (14% to 12%); it hardly knew the words to begin with.

So the gain is large for the words people really mix into Turkish and small for words a Turkish listener does not expect. Full output: [reports/final.txt](reports/final.txt).

**Something that did not work.** I also let the recogniser choose among up to nine spellings for each of 5,000 words. Its own score rose from 53% to 66%, but the sound comparison showed the chosen spellings were no better than the plain rule. The step had only learnt the habits of one listener, so I removed it.

## How accurate: Azerbaijani

**Finding the words.** Three sets of sentences, written before the program had seen them. On first contact:

| | English words found | other words changed by mistake |
|---|---|---|
| set 1 | 42 of 47 | 0 of 159 |
| set 2 | 39 of 44 | 0 of 137 |
| set 3, written after fixing sets 1 and 2 | 33 of 36 | 0 of 131 |

I wrote the sentences myself, so they are tidier than real messages. Most misses are words Azerbaijani also uses, such as *bank*, *server* and *link*.

**Does it sound more English?** The same measurement and the same 500 words as for Turkish, less a few that Azerbaijani leaves alone, with two open voices.

| voice | words | closest: as written | closest: respelled | in first five: as written | in first five: respelled |
|---|---|---|---|---|---|
| Kokoro | 100 brands and tech words (spelled by hand) | 15% | **28%** | 40% | 49% |
| Kokoro | 194 common English words | 7% | **21%** | 22% | 44% |
| Kokoro | 193 rarer English words | 12% | **26%** | 27% | 48% |
| MMS | 100 brands and tech words (spelled by hand) | 8% | **20%** | 27% | 46% |
| MMS | 194 common English words | 2% | **6%** | 10% | 19% |
| MMS | 193 rarer English words | 5% | **10%** | 16% | 28% |

**Does a listener write the word down?** The recogniser was told to expect Azerbaijani.

| voice | words | as written | respelled | letters wrong |
|---|---|---|---|---|
| Kokoro | brands and tech words | 47% | **72%** | 17% to 11% |
| Kokoro | common English words | 17% | **25%** | 29% to 34% |
| Kokoro | rarer English words | 19% | **27%** | 25% to 31% |
| MMS | brands and tech words | 23% | **51%** | 32% to 24% |
| MMS | common English words | 10% | 8% | 31% to 45% |
| MMS | rarer English words | 13% | 6% | 29% to 46% |

With Kokoro, the better voice, every group gained. With MMS only brands and tech words gained; **for common and rarer words respelling made it worse** (10% to 8%, 13% to 6%). "Letters wrong" is how far the nearest text the recogniser wrote is from the English word. It rose for those two groups with both voices. A likely reason, not tested: when the recogniser does not know the word, it writes the sounds with Azerbaijani letters, which no longer look like the English spelling. The sound comparison above, which does not depend on spelling, improved in all six rows.

So use it for brands, titles and tech words, where the gain is clear; for other English words, listen first.

Full output: [reports/azerbaijani.txt](reports/azerbaijani.txt).

## What is not tested yet

- No people have rated it, in either language. Both measurements are made by programs, and no native speaker has checked the Azerbaijani brand spellings yet.
- Three open Turkish and two open Azerbaijani voices were tried. Commercial voices, which sometimes know English words already, were not.

## Limits

- The accent stays: neither language has *th* or *w*.
- English words that Turkish or Azerbaijani dictionaries list with their English spelling (*sprint*) are left alone.
- A surname or place that is also an English word can be changed. Press the word on the page to leave it alone.
- For Turkish and Azerbaijani (Latin letters) only. You choose the language yourself.
- *mitinq* is how Azerbaijani writes both *meeting* and *rally*, so the listener has to tell them apart from the sentence.

## Repeat the numbers

    pip install -r requirements.txt
    python -m pytest
    python eval/find.py eval/sentences/test1.txt
    python eval/sounds_like.py models tr2
    python eval/understood.py models tr3
    python eval/find.py eval/sentences_az/test1.txt
    python eval/sounds_like.py models kokoro
    python eval/understood.py models kokoro mms

`models/voices` holds the Piper voices ([Cem](https://huggingface.co/turkishai/piper-tr-turkish-tts-high) as `tr2`, [xlow](https://huggingface.co/dcx514ai/piper-tr-turkish-tts-xlow) as `tr3`, en_US-lessac-medium), `models/asr` a faster-whisper large-v3-turbo. `models/voices_az` holds the Azerbaijani voices: [Kokoro](https://huggingface.co/orucexe/kokoro-tts-azerbaijani) as `kokoro.onnx`, `kokoro.json` and `aoede.bin`, and [MMS](https://huggingface.co/willwade/mms-tts-multilingual-models-onnx) (azj, Latin) as `mms.onnx` and `mms.txt`. `build/` holds the scripts and word lists that made `site/words.json`, `build/az/` those for `site/words.az.json`.

## Credits

[CMU Pronouncing Dictionary](https://github.com/cmusphinx/cmudict) · Turkish word list: [Zemberek](https://github.com/ahmetaa/zemberek-nlp) (Apache 2.0) · word counts: [FrequencyWords](https://github.com/hermitdave/FrequencyWords) (CC BY-SA 4.0) · Azerbaijani [spelling dictionary](https://huggingface.co/datasets/LocalDoc/azerbaijani_spelling_dictionary_2021) and [word counts](https://huggingface.co/datasets/LocalDoc/azerbaijani_words_frequency): LocalDoc (MIT) · recordings on the page: voice "Cem" (MIT) and the Azerbaijani Kokoro voice by orucexe (Apache 2.0) · MMS voice by Meta (CC BY-NC 4.0), used only for measuring and not included.

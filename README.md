# Two Tongues

**A Turkish voice that can say "Game of Thrones".**

Turkish text-to-speech reads English words with Turkish letters, so *feedback* comes out as "feh-ed-back" and *deadline* as "deh-ad-lee-neh". Two Tongues finds the English words in a Turkish text and respells them (*fiidbek*, *dedlayn*). Give the result to any Turkish voice: nothing in the voice has to change.

![The page: Turkish text on the left, the text for the voice on the right](docs/screenshot.jpg)

    in:   Game of Thrones dizisini Netflix'te izledim, laptopumun touchpad'i bozuk.
    out:  Geym av Trovnz dizisini Netfliks'te izledim, leptopumun taçped'i bozuk.

Türkçe kısa özet: Türkçe seslendirme programları İngilizce kelimeleri yanlış okur. Bu araç İngilizce kelimeleri bulur ve Türkçe sesin doğru okuyacağı biçimde yazar.

## Why

Turkish office talk, product names, series and game titles are full of English. Voices that switch language exist, but they are the large paid ones; small, cheap and offline Turkish voices do not. Respelling costs nothing and works with all of them.

## Run it

The page needs no server program, no key and no install. Browsers only load its files over http, so start any small web server:

    python -m http.server 8000 --directory site

Open http://localhost:8000. Your text stays in the browser. From the command line or your own code (Node 18 or newer):

    node say.mjs "Yarınki meeting için feedback bekliyorum."

```js
import { load, prepare } from "./site/core.js";
const { text, words } = prepare("Bugün meeting var.", load(wordsJson));   // words: what was changed, and where
```

## How it works

1. **Is it English?** 36,651 words from the CMU Pronouncing Dictionary that Turkish does not use. A Turkish ending may follow: *laptopumuzdan* is *laptop* + *umuzdan*. 36,689 Turkish dictionary words and 446,448 forms from subtitles were run through the finished program; whatever it would have changed by mistake is on a stop list.
2. **Words that exist in both languages** (*of*, *on*, *son*, *can*, *her*) count as English only next to a sure English word, so *Game of Thrones* changes and *Bu kadar of çekme* does not.
3. **Respelling.** The dictionary gives sounds. Each sound is tied to the letters that make it, so a silent letter disappears and Turkish letters replace the rest: *ee* becomes *ii*, *sh* becomes *ş*, the weak vowel in *about* becomes *ı*.
4. **Words in no dictionary** are put together from known ones (*touch* + *pad*) or, if they contain letters Turkish never writes, guessed letter by letter. The page marks guesses with a dotted line.

## How accurate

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

## What is not tested yet

- No people have rated it. Both measurements are made by programs.
- Three open Piper voices were tried. Commercial voices, which sometimes know English words already, were not.

## Limits

- The accent stays Turkish: there is no *th* or *w* in Turkish.
- English words that Turkish dictionaries list with their English spelling (*sprint*) are left alone.
- A Turkish surname or place that is also an English word can be changed. Press the word on the page to leave it alone.
- For Turkish only.

## Repeat the numbers

    pip install -r requirements.txt
    python -m pytest
    python eval/find.py eval/sentences/test1.txt
    python eval/sounds_like.py models tr2
    python eval/understood.py models tr3

`models/voices` holds the Piper voices ([Cem](https://huggingface.co/turkishai/piper-tr-turkish-tts-high) as `tr2`, [xlow](https://huggingface.co/dcx514ai/piper-tr-turkish-tts-xlow) as `tr3`, en_US-lessac-medium), `models/asr` a faster-whisper large-v3-turbo. `build/` holds the scripts and word lists that made `site/words.json`.

## Credits

[CMU Pronouncing Dictionary](http://www.speech.cs.cmu.edu/cgi-bin/cmudict) · Turkish word list: [Zemberek](https://github.com/ahmetaa/zemberek-nlp) (Apache 2.0) · word counts: [FrequencyWords](https://github.com/hermitdave/FrequencyWords) (CC BY-SA 4.0) · recordings on the page: voice "Cem", MIT.

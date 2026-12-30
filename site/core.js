// Finds the English words in a Turkish or Azerbaijani text and writes them the way a voice of that language has to be told.
const unpack = t => new Map(t.split("\n").filter(Boolean).map(l => { const i = l.indexOf(" "); return i < 0 ? [l, l] : [l.slice(0, i), l.slice(i + 1)]; }));
const low = w => w.toLowerCase().replace(/i̇/g, "i");                     // English lower case: I -> i
const lowTr = w => w.toLocaleLowerCase("tr");                                // Azerbaijani has the same ı and İ
const LITTLE = /^(on|in|at|an|as|up|her|can)$/;                              // Man on Fire: everyday Turkish words that also join English titles
const VOWELS = "aeəıioöuü";
const PHRASAL = /^(check|log|plug|sign|built|opt|walk|drop|stand|all)$/;     // check-in, but Google-in

export function load(json) {
  const strong = unpack(json.strong), weak = unpack(json.weak), both = unpack(json.both), rules = new Map(json.rules.split("\n").map(l => { const i = l.lastIndexOf("="); return [l.slice(0, i), l.slice(i + 1)]; }));
  return { strong, weak, both, rules, caps: unpack(json.caps), common: new Set(json.common.split(" ")), turkish: new Set(json.turkish.split(" ")), stems: new Set((json.stems ?? "").split(" ")), ending: new RegExp("^" + json.endings + "$"), hyphen: json.lang === "az", pair: json.lang === "az" ? 7 : 5, foreign: json.lang === "az" ? /w|ck|ght|ee|oo[a-z]?$|tion$/ : /[qw]|ck|ght|ee|oo[a-z]?$|tion$/, prefix: json.lang === "az" ? PREFIX.map(([a, b]) => [a, AZ[a] ?? b]) : PREFIX };
}

/** Sounds of a word that is in no list, letter by letter from its neighbours. */
export function guess(word, rules) {
  const x = "  " + word + "  "; let out = "";
  for (let i = 0; i < word.length; i++)
    for (const [a, b] of [[2, 2], [2, 1], [1, 2], [1, 1], [1, 0], [0, 1], [0, 0]]) {
      const c = rules.get(x.slice(i + 2 - a, i + 3 + b) + "|" + a);
      if (c !== undefined) { out += c; break; }
    }
  return out.replace(/([^aeəıioöuü])\1/g, "$1");
}

const PREFIX = [["over", "ovır"], ["under", "andır"], ["anti", "entay"], ["multi", "malti"], ["pre", "pri"], ["mis", "mis"], ["non", "non"], ["re", "ri"], ["un", "an"]], AZ = { over: "ouvır", anti: "əntay" };
const foreignLook = (w, D) => D.foreign.test(w) && /^[a-z]+$/.test(w);       // letters the language never writes

/** English? -> {say, kind}. Kinds: strong (surely), weak (little English words), both (also a Turkish word). */
function look(raw, D) {
  if (/^[A-Z0-9]{2,4}$/.test(raw) && D.caps.has(raw)) return { say: D.caps.get(raw), kind: "strong", caps: true };
  const w = low(raw), t = lowTr(raw);
  if (D.strong.has(w)) return { say: D.strong.get(w), kind: "strong" };
  if (D.weak.has(w)) return { say: D.weak.get(w), kind: "weak" };
  if (D.both.has(w)) return { say: D.both.get(w), kind: "both" };
  if (D.turkish.has(t) || D.turkish.has(w)) return null;
  if (w.length > 4 && w.endsWith("s") && D.strong.has(w.slice(0, -1))) return { say: plural(D.strong.get(w.slice(0, -1))), kind: "strong" };
  if (native(t, D)) return null;
  for (let i = w.length - 1; i > 3; i--) if (D.strong.has(w.slice(0, i)) && D.ending.test(t.slice(i))) return { say: join(D.strong.get(w.slice(0, i)), t.slice(i)), kind: "strong", stem: w.slice(0, i) };
  return null;
}

/** sol + dakı, not sold + akı: a word of the language with an ending. Only words that could be mixed up are listed. */
const native = (t, D) => { for (let i = t.length - 1; i > 2; i--) if (D.stems.has(t.slice(0, i)) && D.ending.test(t.slice(i))) return true; return false; };

const plural = say => say + (/[sşzcç]$/.test(say) ? "ız" : /[ptkf]$/.test(say) ? "s" : "z");       // links -> links, thrones -> trovnz

/** laptop + ı: a doubled vowel between word and ending would be read long. */
const join = (say, end) => VOWELS.includes(say.at(-1)) && VOWELS.includes(end[0]) ? say + "'" + end : say + end;

/** A word in no list: two known words written together, or letter by letter. */
function unknown(raw, D) {
  // an unlisted name and an ending that cannot be taken for a part of it: Qwixx + lar
  const m = D.hyphen && lowTr(raw).match(/^([a-z]{4,}?)((?:l[aə]r)?(?:d[aə](?:n|k[ıi])?)?)$/);
  if (m?.[2] && foreignLook(m[1], D) && !native(lowTr(raw), D)) return { say: guess(m[1], D.rules) + m[2], kind: "strong", guessed: true };
  const w = low(raw); if (w.length < 5 || !/^[a-z]+$/.test(w) || native(lowTr(raw), D)) return null;
  for (let i = w.length - 3; i > 2; i--) {
    const a = w.slice(0, i), b = w.slice(i), known = x => x.length > 2 && (D.strong.get(x) ?? (x.length > 3 ? D.both.get(x) : undefined));
    if (w.length >= D.pair && known(a) && known(b)) return { say: known(a) + known(b), kind: "strong", made: true };
  }
  for (const [p, say] of D.prefix) if (w.startsWith(p) && w.length - p.length > 4 && D.strong.has(w.slice(p.length))) return { say: say + D.strong.get(w.slice(p.length)), kind: "strong", made: true };
  return foreignLook(w, D) && !D.ending.test(w.slice(-3)) ? { say: guess(w, D.rules), kind: "strong", guessed: true } : null;
}

const WORD = /https?:\/\/\S+|www\.\S+|\S+@\S+\.\S+|[\p{L}\p{M}\d]+(?:-[\p{L}\p{M}]+)*/gu;

/**
 * text -> { text, words: [{at, end, from, to, start, guessed}] }; from = to when the voice already says it well
 * `keep`: words (lower case) the user wants to leave as they are; `own`: Map of the user's own spellings.
 */
export function prepare(text, D, { keep = new Set(), own = new Map() } = {}) {
  const tok = [];
  for (const m of text.matchAll(WORD)) {
    const raw = m[0], at = m.index;
    if (/[/@]|^www/.test(raw)) { tok.push({ raw, at, skip: true }); continue; }
    const mine = own.get(low(raw)); if (mine !== undefined) { tok.push({ raw, at, hit: { say: mine, kind: "strong", own: true } }); continue; }
    if (raw.includes("-") && !D.strong.has(low(raw))) { let k = 0; for (const p of raw.split("-")) { tok.push({ raw: p, at: at + k }); k += p.length + 1; } } else tok.push({ raw, at });
  }
  for (const t of tok) if (!t.skip && !t.hit) t.hit = look(t.raw, D);
  // Azerbaijani also ties endings on with a hyphen: Google-da
  if (D.hyphen) tok.forEach((t, i) => { const a = tok[i - 1]; if (a && text[t.at - 1] === "-" && a.at + a.raw.length === t.at - 1 && D.ending.test(lowTr(t.raw)) && !PHRASAL.test(low(a.raw)) && !t.hit?.own && (a.hit || unknown(a.raw, D))) { t.hit = null; t.skip = true; t.ending = true; } });
  // after an apostrophe there is only an ending: Google'da
  for (const t of tok) { const before = text[t.at - 1]; if ((before === "'" || before === "’") && /\p{L}/u.test(text[t.at - 2] ?? "") && !(t.hit?.own)) { t.hit = null; t.skip = true; t.ending = true; } }
  const big = t => /^\p{Lu}/u.test(t.raw), sure = t => t?.hit?.kind === "strong" || t?.on, everyday = t => D.common.has(low(t.raw));
  const joined = i => i > 0 && /^[ \-]$/.test(text.slice(tok[i - 1].at + tok[i - 1].raw.length, tok[i].at));
  // neighbours decide about words that exist in both languages: Game of Thrones, but not "of, yoruldum"
  for (let i = 0; i < tok.length;) {
    let j = i; if (!tok[i].hit) { i++; continue; }
    while (j + 1 < tok.length && tok[j + 1].hit && joined(j + 1)) j++;
    const run = tok.slice(i, j + 1);
    if (run.some(sure)) {
      const title = t => big(t) && !everyday(t), first = run.findIndex(t => sure(t) || title(t)), last = run.findLastIndex(t => sure(t) || title(t)), bigSure = run.some(t => sure(t) && big(t));
      run.forEach((t, k) => { if (!sure(t)) t.on = t.hit.kind === "weak" ? k >= first - 1 && k <= last + 1 : (k > first && k < last && (!everyday(t) || big(t) || (LITTLE.test(t.raw) && big(run[k - 1]) && big(run[k + 1])))) || (title(t) && bigSure); });
    }
    i = j + 1;
  }
  tok.forEach(t => { if (!t.skip && !t.hit && !D.turkish.has(lowTr(t.raw))) t.hit = unknown(t.raw, D); });
  let out = "", p = 0; const words = [];
  for (const t of tok) {
    if (!t.hit || !(sure(t)) || keep.has(low(t.raw))) continue;
    let to = t.hit.say;
    if (/^\p{Lu}/u.test(t.raw) && !t.hit.own) to = to[0].toLocaleUpperCase("tr") + to.slice(1);
    out += text.slice(p, t.at); if (low(to) === low(t.raw)) to = t.raw; words.push({ at: t.at, end: t.at + t.raw.length, from: t.raw, to, start: out.length, guessed: !!t.hit.guessed }); out += to; p = t.at + t.raw.length;
  }
  return { text: out + text.slice(p), words };
}

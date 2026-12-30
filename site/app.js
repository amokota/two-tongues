import { load, prepare } from "./core.js";
const $ = id => document.getElementById(id), low = w => w.toLowerCase().replace(/i̇/g, "i");
const LANGS = {
  tr: { name: "Turkish", a: "A", words: "words.json", samples: "samples", key: "two-tongues", start: "Yarınki meeting için feedback'lerinizi bekliyorum.\nGame of Thrones'u Netflix'te izledim, soundtrack'i harika.\nBu laptopun touchpad'i Bluetooth kulaklıkla çakışıyor." },
  az: { name: "Azerbaijani", a: "An", words: "words.az.json", samples: "samples/az", key: "two-tongues-az", start: "Sabahkı meeting üçün feedback-lərinizi gözləyirəm.\nGame of Thrones-u Netflix-də izlədim, soundtrack-i əladır.\nBu laptopun touchpad-i Bluetooth qulaqlıqla işləmir." }
};
let lang = "tr", D, own, keep;
function recall() { let mine = {}; try { mine = JSON.parse(localStorage.getItem(LANGS[lang].key) ?? "{}"); } catch { /* storage switched off */ } own = new Map(Object.entries(mine).filter(([, v]) => v !== null)); keep = new Set(Object.entries(mine).filter(([, v]) => v === null).map(([k]) => k)); }
const remember = () => { try { localStorage.setItem(LANGS[lang].key, JSON.stringify({ ...Object.fromEntries(own), ...Object.fromEntries([...keep].map(k => [k, null])) })); } catch { /* works for this visit only */ } };
let result, open = null;

function draw() {
  const text = $("in").value; result = prepare(text, D, { own, keep }); const box = $("out"); box.textContent = ""; let p = 0;
  for (const w of result.words) {
    box.append(result.text.slice(p, w.start)); const b = document.createElement("button"); b.type = "button"; b.textContent = w.to; b.title = w.from; b.setAttribute("aria-label", `${w.to}, written ${w.from}`); b.setAttribute("aria-expanded", open === low(w.from));
    b.className = w.guessed ? "guessed" : w.from === w.to ? "same" : ""; b.onclick = () => edit(w, b); box.append(b); p = w.start + w.to.length;
  }
  box.append(result.text.slice(p)); const n = result.words.length; $("status").textContent = !text.trim() ? "" : n ? `${n} English word${n > 1 ? "s" : ""} found. Press one to change it.` : "No English words found. The text is unchanged.";
  if (keep.size) { $("status").append(` ${keep.size} left alone at your request. `); const b = document.createElement("button"); b.textContent = "Bring them back"; b.className = "btn"; b.type = "button"; b.onclick = () => { keep.clear(); remember(); draw(); }; $("status").append(b); }
}
function edit(w, b) { open = low(w.from); $("edit").hidden = false; $("edit-word").textContent = w.from; $("say").value = w.to; $("reset").hidden = !own.has(open); for (const x of $("out").children) x.setAttribute("aria-expanded", x === b); $("say").focus(); }
const done = () => { open = null; $("edit").hidden = true; remember(); draw(); };
$("edit").onsubmit = e => { e.preventDefault(); const v = $("say").value.trim(); if (v) own.set(open, v); done(); };
$("leave").onclick = () => { own.delete(open); keep.add(open); done(); }; $("reset").onclick = () => { own.delete(open); done(); };
$("in").oninput = draw;
$("copy").onclick = async () => { try { await navigator.clipboard.writeText(result.text); $("copy").textContent = "Copied"; } catch { getSelection().selectAllChildren($("out")); $("copy").textContent = "Selected, press Ctrl+C"; } setTimeout(() => $("copy").textContent = "Copy text", 1800); };

const synth = window.speechSynthesis; const voice = () => synth?.getVoices().find(v => v.lang.toLowerCase().startsWith(lang));
function voices() { const v = !!voice(); $("play-in").hidden = $("play-out").hidden = !v; $("novoice").hidden = v; }
const read = t => { synth.cancel(); const u = new SpeechSynthesisUtterance(t); u.voice = voice(); u.lang = lang; synth.speak(u); };
$("play-in").onclick = () => read($("in").value); $("play-out").onclick = () => read(result.text); synth?.addEventListener?.("voiceschanged", voices);

const NAME = { before: "As written", after: "Respelled" };
const audio = new Audio(); let playing = null;
audio.onended = audio.onpause = () => { if (playing) playing.textContent = playing.dataset.name; playing = null; };
async function samples() {
  const dir = LANGS[lang].samples, list = await (await fetch(`${dir}/samples.json`)).json(); if (dir !== LANGS[lang].samples) return; audio.pause(); $("samples").tBodies[0].textContent = "";
  for (const [i, t] of list.entries()) {
  const tr = document.createElement("tr"), td = document.createElement("td"); td.lang = lang; td.textContent = t; tr.append(td);
  for (const k of ["before", "after"]) { const c = document.createElement("td"), b = document.createElement("button"); b.className = "btn" + (k === "after" ? " primary" : ""); b.textContent = NAME[k]; b.setAttribute("aria-label", `Play ${k === "before" ? "as written" : "respelled"}: ${t}`);
    b.dataset.name = NAME[k]; b.onclick = () => { if (playing === b) return audio.pause(); audio.pause(); if (playing) playing.textContent = playing.dataset.name; audio.src = `${dir}/${i}-${k}.mp3`; audio.play().then(() => { playing = b; b.textContent = "Stop"; }); }; c.append(b); tr.append(c); }
  $("samples").tBodies[0].append(tr);
  }
}
const texts = {}; let turn = 0;
async function choose(l) {
  const me = ++turn, words = LANGS[l].D ??= load(await (await fetch(LANGS[l].words)).json()); if (me !== turn) return;
  if (D) texts[lang] = $("in").value; lang = l; D = words; recall(); open = null; $("edit").hidden = true; for (const e of document.querySelectorAll("[data-lang]")) e.textContent = (e.dataset.lang ? LANGS[l].a + " " : "") + LANGS[l].name;
  $("have").textContent = l === "az" ? "Edge has one." : "Edge and most phones have one."; for (const id of ["in", "out", "say"]) $(id).lang = l; $("in").value = texts[l] ?? LANGS[l].start; try { localStorage.setItem("two-tongues-lang", l); } catch { /* works for this visit only */ } synth?.cancel(); voices(); draw(); await samples();
}
$("lang").onchange = e => choose(e.target.value);
let first = new URLSearchParams(location.search).get("lang"); try { first ??= localStorage.getItem("two-tongues-lang"); } catch { /* storage switched off */ } if (!LANGS[first]) first = "tr";
document.querySelector(`#lang input[value=${first}]`).checked = true; await choose(first);

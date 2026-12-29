import { load, prepare } from "./core.js";
const $ = id => document.getElementById(id), D = load(await (await fetch("words.json")).json()), low = w => w.toLowerCase().replace(/i̇/g, "i");
const START = "Yarınki meeting için feedback'lerinizi bekliyorum.\nGame of Thrones'u Netflix'te izledim, soundtrack'i harika.\nBu laptopun touchpad'i Bluetooth kulaklıkla çakışıyor.";
let mine = {}; try { mine = JSON.parse(localStorage.getItem("two-tongues") ?? "{}"); } catch { /* storage switched off */ }
const own = new Map(Object.entries(mine).filter(([, v]) => v !== null)), keep = new Set(Object.entries(mine).filter(([, v]) => v === null).map(([k]) => k));
const remember = () => { try { localStorage.setItem("two-tongues", JSON.stringify({ ...Object.fromEntries(own), ...Object.fromEntries([...keep].map(k => [k, null])) })); } catch { /* works for this visit only */ } };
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

const synth = window.speechSynthesis; const turkish = () => synth?.getVoices().find(v => /^tr\b/i.test(v.lang));
function voices() { const v = !!turkish(); $("play-in").hidden = $("play-out").hidden = !v; $("novoice").hidden = v; }
const read = t => { synth.cancel(); const u = new SpeechSynthesisUtterance(t); u.voice = turkish(); u.lang = "tr-TR"; synth.speak(u); };
$("play-in").onclick = () => read($("in").value); $("play-out").onclick = () => read(result.text); synth?.addEventListener?.("voiceschanged", voices); voices();

const NAME = { before: "As written", after: "Respelled" };
const audio = new Audio(); let playing = null;
audio.onended = audio.onpause = () => { if (playing) playing.textContent = playing.dataset.name; playing = null; };
for (const [i, t] of (await (await fetch("samples/samples.json")).json()).entries()) {
  const tr = document.createElement("tr"), td = document.createElement("td"); td.lang = "tr"; td.textContent = t; tr.append(td);
  for (const k of ["before", "after"]) { const c = document.createElement("td"), b = document.createElement("button"); b.className = "btn" + (k === "after" ? " primary" : ""); b.textContent = NAME[k]; b.setAttribute("aria-label", `Play ${k === "before" ? "as written" : "respelled"}: ${t}`);
    b.dataset.name = NAME[k]; b.onclick = () => { if (playing === b) return audio.pause(); audio.pause(); if (playing) playing.textContent = playing.dataset.name; audio.src = `samples/${i}-${k}.mp3`; audio.play().then(() => { playing = b; b.textContent = "Stop"; }); }; c.append(b); tr.append(c); }
  $("samples").tBodies[0].append(tr);
}
$("in").value = START; draw();
